"""Separate validator for the sealed extension run.

Written from results/extension/eval_items.csv, PROTOCOL.md and the paper's AUROC and sensitivity
definitions. It imports nothing from src/ or scripts/.

Usage: validate_extension.py [--write results/extension-validation.json] [--run-dir results/extension]
"""
import argparse
import hashlib
import io
import json
import math
import os
import pickle
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICKLE = os.path.join(PKG, "..", "..", "cache", "datasets", "stair-lab-fantastic-bugs-f352dfc", "raw",
                      "lite_gsm_results_enhanced.pkl")
PICKLE_SHA256 = "e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94"
FULL_SCORES = os.path.join(PKG, "results", "baseline-run2", "scores_no_labels.csv")
THREE = ["tetrachoric", "scalability_zij", "item_total_corr"]
ALL_SCORES = THREE + ["gr_mean", "scalability_zi", "prediction_variance", "fleiss_kappa", "proportion_correct"]
FRACTIONS = [0.10, 0.15, 0.30]
MARGIN = 0.07
N_BOOT = 2000
BOOT_TOL = 0.01  # PROTOCOL.md: bounds from two different bootstrap streams agree within 0.01
EXACT = 1e-12


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class AllowList(pickle.Unpickler):
    def find_class(self, module, name):
        if module.split(".")[0] in ("numpy", "pandas") or (module, name) == ("builtins", "slice"):
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"blocked {module}.{name}")


def load_raw():
    with open(PICKLE, "rb") as f:
        df = AllowList(io.BytesIO(f.read())).load()
    text = df.columns.get_level_values("input.text")
    ids = [hashlib.sha256(t.encode("utf-8")).hexdigest()[:16] for t in text]
    labels = df.columns.get_level_values("platinum_label").to_numpy().astype(int)
    pc = df.to_numpy(dtype=float).mean(axis=0)
    return pd.DataFrame({"item_id": ids, "platinum_label": labels, "pc": pc}), df.shape


def in_dev(item_id):
    return int(hashlib.sha256(("fb-gsm-split-v1:" + item_id).encode()).hexdigest()[:8], 16) % 5 == 0


def auroc_low(score, invalid):
    """P(random invalid item scores lower than random valid item), ties count half."""
    s_inv, s_val = score[invalid], score[~invalid]
    less = (s_inv[:, None] < s_val[None, :]).sum()
    ties = (s_inv[:, None] == s_val[None, :]).sum()
    return float((less + 0.5 * ties) / (len(s_inv) * len(s_val)))


def top_k(score, k):
    return np.argsort(score, kind="stable")[:k]


def sensitivity(score, invalid, fraction):
    k = int(round(fraction * len(score)))
    return float(invalid[top_k(score, k)].sum() / invalid.sum())


def gaussian_rank(x):
    r = pd.Series(x).rank(method="first").to_numpy()
    return norm.ppf(r / (len(x) + 1))


def boot_aurocs(scores, invalid, seed):
    """Paired, label-stratified bootstrap: one multinomial count vector per stratum per resample."""
    rng = np.random.default_rng(seed)
    n_inv, n_val = int(invalid.sum()), int((~invalid).sum())
    w_inv = rng.multinomial(n_inv, np.full(n_inv, 1 / n_inv), size=N_BOOT)
    w_val = rng.multinomial(n_val, np.full(n_val, 1 / n_val), size=N_BOOT)
    out = {}
    for name, s in scores.items():
        a, b = s[invalid], s[~invalid]
        c = (a[:, None] < b[None, :]) + 0.5 * (a[:, None] == b[None, :])
        out[name] = ((w_inv @ c) * w_val).sum(axis=1) / (n_inv * n_val)
    return out


def ci(x, level):
    q = (1 - level) / 2
    return [float(np.quantile(x, q)), float(np.quantile(x, 1 - q))]


def classify(ci95, ci90):
    lo, hi = ci95
    if (hi - lo) / 2 > MARGIN:
        return "inconclusive: below the precision floor"
    if lo > 0:
        return "signals add information beyond difficulty"
    if hi < 0:
        return "difficulty ranks invalid items better"
    if -MARGIN < ci90[0] and ci90[1] < MARGIN:
        return "tie within the 0.07 margin"
    return "inconclusive"


def mcnemar(a, b, invalid, fraction):
    k = max(int(round(fraction * len(a))), 1)
    hit_a = np.zeros(len(a), bool)
    hit_b = np.zeros(len(a), bool)
    hit_a[top_k(a, k)] = True
    hit_b[top_k(b, k)] = True
    only_a = int((hit_a & ~hit_b & invalid).sum())
    only_b = int((hit_b & ~hit_a & invalid).sum())
    n = only_a + only_b
    tail = sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2 ** n
    return {"k": k, "only_gr_mean": only_a, "only_control": only_b, "discordant": n, "p_exact": min(1.0, 2 * tail)}


def run_checks(ev, rep, raw, full, n_items):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    def close(name, got, want, tol=EXACT):
        ok = want is not None and abs(got - want) <= tol
        add(name, ok, f"recomputed {got!r}, reported {want!r}, tolerance {tol}")

    ids = ev["item_id"].tolist()
    add("item ids unique and 16 hex digits", len(set(ids)) == len(ids) and all(len(i) == 16 and int(i, 16) >= 0 for i in ids),
        f"{len(set(ids))} unique of {len(ids)}")
    add("raw item ids from question text are unique", raw["item_id"].is_unique, f"{raw['item_id'].nunique()} of {len(raw)}")
    raw_dev = raw["item_id"].map(in_dev)
    add("split rule: 205 development and 792 evaluation items", (int(raw_dev.sum()), int((~raw_dev).sum())) == (205, 792),
        f"{int(raw_dev.sum())} development, {int((~raw_dev).sum())} evaluation of {len(raw)}")
    add("development slice holds 22 invalid items", int((raw.loc[raw_dev, "platinum_label"] == 0).sum()) == 22,
        int((raw.loc[raw_dev, "platinum_label"] == 0).sum()))
    expected = raw.loc[~raw_dev, "item_id"].tolist()
    add("membership: eval rows are exactly the evaluation cohort", set(ids) == set(expected) and len(ids) == len(expected),
        f"{len(set(ids) - set(expected))} extra, {len(set(expected) - set(ids))} missing")
    add("no eval row belongs to the development slice", not any(in_dev(i) for i in ids),
        sum(in_dev(i) for i in ids))
    add("row order follows the raw matrix column order (stable-sort ties depend on it)", ids == expected)

    by_id = raw.set_index("item_id")
    known = [i for i in ids if i in by_id.index]
    lab = ev.set_index("item_id").loc[known, "platinum_label"].to_numpy()
    add("labels match the raw platinum_label", np.array_equal(lab, by_id.loc[known, "platinum_label"].to_numpy()),
        f"{int((lab != by_id.loc[known, 'platinum_label'].to_numpy()).sum())} mismatches")
    pc_err = np.abs(ev.set_index("item_id").loc[known, "proportion_correct"].to_numpy() - by_id.loc[known, "pc"].to_numpy())
    add("proportion correct equals the raw 90-model column mean", len(known) == len(ids) and pc_err.max() <= EXACT,
        f"max abs error {pc_err.max():.3g}")

    f = full.set_index("item_id")
    add("full-cohort score file lists the raw items in raw order", full["item_id"].tolist() == raw["item_id"].tolist())
    sig_err = max(float(np.abs(ev.set_index("item_id").loc[known, c].to_numpy() - f.loc[known, c].to_numpy()).max())
                  for c in ALL_SCORES if c != "gr_mean")
    add("eval signals equal the label-free full-matrix scores", sig_err <= EXACT, f"max abs error {sig_err:.3g}")
    grm = np.mean([gaussian_rank(full[c].to_numpy()) for c in THREE], axis=0)
    full_gr = pd.Series(grm, index=full["item_id"])
    gr_err = float(np.abs(ev.set_index("item_id").loc[known, "gr_mean"].to_numpy() - full_gr.loc[known].to_numpy()).max())
    add("Gaussian Rank Mean recomputed from the three signals over 997 items", gr_err <= 1e-9, f"max abs error {gr_err:.3g}")

    invalid = ev["platinum_label"].to_numpy() == 0
    close("n_eval", len(ev), rep.get("n_eval"), 0)
    close("n_invalid_eval", int(invalid.sum()), rep.get("n_invalid_eval"), 0)
    s = {c: ev[c].to_numpy(dtype=float) for c in ALL_SCORES + ["gr_resid"]}
    a_gr, a_pc = auroc_low(s["gr_mean"], invalid), auroc_low(s["proportion_correct"], invalid)
    delta = a_gr - a_pc
    p = rep.get("primary", {})
    close("primary AUROC Gaussian Rank Mean", a_gr, p.get("auroc_gr_mean"))
    close("primary AUROC proportion correct", a_pc, p.get("auroc_control"))
    close("primary endpoint Delta", delta, p.get("point"))
    resid_auc = auroc_low(s["gr_resid"], invalid)
    close("mechanism check residual AUROC", resid_auc, rep.get("mechanism_check", {}).get("auroc_residual"))
    sec = rep.get("secondary", {})
    for c in ALL_SCORES:
        close(f"AUROC {c}", auroc_low(s[c], invalid), sec.get("auroc_low", {}).get(c))
        for fr in FRACTIONS:
            close(f"sensitivity {c} at {fr}", sensitivity(s[c], invalid, fr), sec.get("sensitivity", {}).get(c, {}).get(str(fr)))
        k40 = int(round(50 * len(ev) / n_items))
        close(f"precision at {k40} {c}", float(invalid[top_k(s[c], k40)].mean()), sec.get(f"precision_at_{k40}", {}).get(c))
    mc = mcnemar(s["gr_mean"], s["proportion_correct"], invalid, 0.15)
    rmc = sec.get("mcnemar_at_15pct", {})
    for key in ("k", "only_gr_mean", "only_control", "discordant"):
        close(f"McNemar {key}", mc[key], rmc.get(key), 0)
    close("McNemar exact p", mc["p_exact"], rmc.get("p_exact"))

    b = boot_aurocs({c: s[c] for c in THREE + ["gr_mean", "proportion_correct", "gr_resid"]}, invalid, seed=20261202)
    d = b["gr_mean"] - b["proportion_correct"]
    my95, my90 = ci(d, 0.95), ci(d, 0.90)
    for name, mine, theirs in (("primary 95% interval", my95, p.get("ci95")), ("primary 90% interval", my90, p.get("ci90")),
                               ("mechanism 95% interval", ci(b["gr_resid"], 0.95), rep.get("mechanism_check", {}).get("ci95"))):
        gap = max(abs(x - y) for x, y in zip(mine, theirs or [math.inf, math.inf]))
        add(f"{name} from an independent bootstrap stream", gap <= BOOT_TOL, f"mine {mine}, reported {theirs}, largest gap {gap:.4f}")
    for c in THREE:
        r = sec.get("single_signal_minus_control", {}).get(c, {})
        close(f"single signal minus control point {c}", auroc_low(s[c], invalid) - a_pc, r.get("point"))
        mine = ci(b[c] - b["proportion_correct"], 0.95)
        gap = max(abs(x - y) for x, y in zip(mine, r.get("ci95") or [math.inf, math.inf]))
        add(f"single signal minus control 95% interval {c}", gap <= BOOT_TOL, f"mine {mine}, reported {r.get('ci95')}, largest gap {gap:.4f}")
    close("seed 1 rerun point equals the primary point", delta, sec.get("rerun_seed1_primary", {}).get("point"))
    v_rep = classify(p.get("ci95", [0, 0]), p.get("ci90", [0, 0]))
    add("verdict follows the sealed rules from the reported intervals", v_rep == rep.get("verdict"), f"{v_rep} against {rep.get('verdict')}")
    add("verdict follows the sealed rules from the independent intervals", classify(my95, my90) == rep.get("verdict"), classify(my95, my90))
    mci = rep.get("mechanism_check", {}).get("ci95", [0, 0])
    mv = "supported" if mci[0] > 0.5 else ("contradicted" if mci[1] < 0.5 else "inconclusive")
    add("mechanism verdict follows the sealed rule", mv == rep.get("mechanism_check", {}).get("verdict"), mv)
    recomputed = {"primary_endpoint": delta, "auroc_gr_mean": a_gr, "auroc_control": a_pc, "residual_auroc": resid_auc,
                  "independent_ci95": my95, "independent_ci90": my90, "mcnemar_at_15pct": mc,
                  "n_eval": len(ev), "n_invalid_eval": int(invalid.sum())}
    return checks, recomputed


def corruptions(ev, rep, raw):
    out = []
    inv_rows = np.flatnonzero(ev["platinum_label"].to_numpy() == 0)
    c = ev.copy()
    c.iloc[[0, 1]] = c.iloc[[1, 0]].to_numpy()
    out.append(("reorder: swap the first two rows", c, rep))
    c = ev.copy()
    c.loc[c.index[inv_rows[0]], "gr_mean"] += 0.5
    out.append(("score change: raise one invalid item's Gaussian Rank Mean by 0.5", c, rep))
    c = ev.copy()
    c.loc[c.index[5], "proportion_correct"] -= 1 / 90
    out.append(("score change: one control value lowered by one model", c, rep))
    dev = raw[raw["item_id"].map(in_dev)].iloc[0]
    c = ev.copy()
    c.loc[c.index[3], "item_id"] = dev["item_id"]
    out.append(("membership change: one evaluation item replaced by a development item id", c, rep))
    out.append(("membership change: one row dropped", ev.drop(ev.index[10]).reset_index(drop=True), rep))
    c = ev.copy()
    c.loc[c.index[inv_rows[1]], "platinum_label"] = 1
    out.append(("label flip: one invalid item marked valid", c, rep))
    c = ev.copy()
    first_valid = np.flatnonzero(c["platinum_label"].to_numpy() == 1)[0]
    c.loc[c.index[first_valid], "platinum_label"] = 0
    out.append(("label flip: one valid item marked invalid", c, rep))
    r = json.loads(json.dumps(rep))
    r["primary"]["point"] += 0.001
    out.append(("reported primary point shifted by 0.001", ev, r))
    r = json.loads(json.dumps(rep))
    r["primary"]["ci95"][0] = 0.001
    out.append(("reported 95% lower bound moved above 0", ev, r))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="results/extension")
    ap.add_argument("--write", default=None)
    args = ap.parse_args()
    csv = os.path.join(PKG, args.run_dir, "eval_items.csv")
    rep_path = os.path.join(PKG, args.run_dir, "extension.json")
    ev = pd.read_csv(csv, dtype={"item_id": str})
    rep = json.load(open(rep_path))
    full = pd.read_csv(FULL_SCORES, dtype={"item_id": str})
    pickle_hash = sha256(PICKLE)
    raw, shape = load_raw()
    checks, recomputed = run_checks(ev, rep, raw, full, shape[1])
    checks.insert(0, {"name": "input pickle sha256 equals the registered value", "ok": pickle_hash == PICKLE_SHA256,
                      "detail": pickle_hash})
    checks.insert(1, {"name": "raw matrix is 90 models by 997 items", "ok": tuple(shape) == (90, 997), "detail": str(shape)})
    tests = []
    for name, c_ev, c_rep in corruptions(ev, rep, raw):
        c_checks, _ = run_checks(c_ev, c_rep, raw, full, shape[1])
        failed = [x["name"] for x in c_checks if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:6]})
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in (csv, rep_path, FULL_SCORES)}
        | {"cache/datasets/stair-lab-fantastic-bugs-f352dfc/raw/lite_gsm_results_enhanced.pkl": pickle_hash},
        "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in tests),
        "label": "separately implemented local validation",
        "bootstrap": f"independent paired label-stratified multinomial bootstrap, {N_BOOT} resamples, seed 20261202; intervals compared within {BOOT_TOL}",
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "scope": "GSM8K evaluation cohort (792 items) and GSM8K-Platinum labels only",
    }
    text = json.dumps(record, indent=1, default=float)
    if args.write:
        with open(os.path.join(PKG, args.write), "x") as f:
            f.write(text + "\n")
    bad = [x for x in checks if not x["ok"]]
    print(json.dumps({"passed": record["passed"], "checks": len(checks), "failed": bad,
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests),
                      "primary_endpoint": recomputed["primary_endpoint"]}, indent=1, default=float))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
