"""Sealed extension run: Gaussian Rank Mean against proportion correct on the evaluation cohort (PROTOCOL.md).

Checks the seal before anything else and refuses to overwrite an earlier output directory.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache", "datasets", "stair-lab-fantastic-bugs-f352dfc")
PICKLE_SHA256 = "e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94"
FRACTIONS = [0.10, 0.15, 0.30]
MARGIN = 0.07
N_BOOT = 2000


def mcnemar_at(a, b, invalid, fraction):
    from scipy.stats import binomtest
    k = max(int(round(fraction * len(invalid))), 1)
    hit_a = np.zeros(len(invalid), bool)
    hit_b = np.zeros(len(invalid), bool)
    hit_a[np.argsort(a, kind="mergesort")[:k]] = True
    hit_b[np.argsort(b, kind="mergesort")[:k]] = True
    only_a = int((hit_a & ~hit_b & invalid).sum())
    only_b = int((hit_b & ~hit_a & invalid).sum())
    n = only_a + only_b
    p = float(binomtest(only_a, n, 0.5).pvalue) if n else None
    return {"k": k, "only_gr_mean": only_a, "only_control": only_b, "discordant": n, "p_exact": p,
            "below_floor": n < 10}


def classify(primary, mechanism_ci):
    lo, hi = primary["ci95"]
    lo90, hi90 = primary["ci90"]
    if (hi - lo) / 2 > MARGIN:
        verdict = "inconclusive: below the precision floor"
    elif lo > 0:
        verdict = "signals add information beyond difficulty"
    elif hi < 0:
        verdict = "difficulty ranks invalid items better"
    elif -MARGIN < lo90 and hi90 < MARGIN:
        verdict = "tie within the 0.07 margin"
    else:
        verdict = "inconclusive"
    mechanism = "supported" if mechanism_ci[0] > 0.5 else ("contradicted" if mechanism_ci[1] < 0.5 else "inconclusive")
    return verdict, mechanism


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", default=PKG)
    ap.add_argument("--out", default=os.path.join(PKG, "results", "extension"))
    args = ap.parse_args()

    seal_path = os.path.join(args.package, "results", "freeze.json")
    if not os.path.exists(seal_path):
        sys.exit("seal check failed: results/freeze.json is missing")
    changed = integrity.check_seal(args.package)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    if os.path.exists(args.out):
        sys.exit(f"refusing to overwrite {args.out}")
    os.makedirs(args.out)
    progress = os.path.join(args.out, "progress.jsonl")
    started = time.time()

    from src import fbsignals as fb

    pkl = os.path.join(CACHE, "raw", "lite_gsm_results_enhanced.pkl")
    if integrity.sha256_file(pkl) != PICKLE_SHA256:
        sys.exit("input pickle sha256 differs from the registered value")
    df = fb.load_matrix(pkl)
    scores = fb.compute_scores(df)
    scores["split"] = [fb.split_of(i) for i in scores["item_id"]]
    scores["gr_resid"] = fb.difficulty_residual(scores["gr_mean"].to_numpy(), scores["proportion_correct"].to_numpy(), df.shape[0])
    integrity.append_progress(progress, {"step": "scored", "shape": list(df.shape)})

    labels = df.columns.get_level_values("platinum_label").to_numpy()
    ev = (scores["split"] == "eval").to_numpy()
    invalid = labels[ev] == 0
    s = scores[ev]
    gr, ctrl = s["gr_mean"].to_numpy(), s["proportion_correct"].to_numpy()

    primary = fb.paired_bootstrap(gr, ctrl, invalid, n_boot=N_BOOT, seed=0)
    primary["auroc_gr_mean"] = fb.auroc_low(gr, invalid)
    primary["auroc_control"] = fb.auroc_low(ctrl, invalid)

    rng = np.random.default_rng(0)
    pos, neg = np.flatnonzero(invalid), np.flatnonzero(~invalid)
    resid = s["gr_resid"].to_numpy()
    boots = []
    for _ in range(N_BOOT):
        idx = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        boots.append(fb.auroc_low(resid[idx], invalid[idx]))
    mech_ci = [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))]
    mechanism = {"auroc_residual": fb.auroc_low(resid, invalid), "ci95": mech_ci}

    methods = fb.SIGNALS + ["gr_mean", "scalability_zi"] + fb.BASELINES + ["proportion_correct"]
    k_prec = int(round(50 * ev.sum() / df.shape[1]))
    secondary = {
        "sensitivity": {m: {str(f): v for f, v in fb.sensitivity_at(s[m].to_numpy(), invalid, FRACTIONS).items()} for m in methods},
        "auroc_low": {m: fb.auroc_low(s[m].to_numpy(), invalid) for m in methods},
        f"precision_at_{k_prec}": {m: fb.precision_at(s[m].to_numpy(), invalid, k_prec) for m in methods},
        "single_signal_minus_control": {m: fb.paired_bootstrap(s[m].to_numpy(), ctrl, invalid, n_boot=N_BOOT, seed=0) for m in fb.SIGNALS},
        "mcnemar_at_15pct": mcnemar_at(gr, ctrl, invalid, 0.15),
        "rerun_seed1_primary": fb.paired_bootstrap(gr, ctrl, invalid, n_boot=N_BOOT, seed=1),
    }
    seed1 = secondary["rerun_seed1_primary"]["ci95"]
    secondary["seed_bounds_within_0.01"] = bool(max(abs(seed1[0] - primary["ci95"][0]), abs(seed1[1] - primary["ci95"][1])) <= 0.01)
    verdict, mech_verdict = classify(primary, mech_ci)
    record = {"n_eval": int(ev.sum()), "n_invalid_eval": int(invalid.sum()), "primary": primary,
              "mechanism_check": {**mechanism, "verdict": mech_verdict}, "verdict": verdict,
              "secondary": secondary, "seconds": round(time.time() - started, 2)}
    items_csv = os.path.join(args.out, "eval_items.csv")
    per_item = s[["item_id", "gr_mean", "proportion_correct", "gr_resid"] + fb.SIGNALS + fb.BASELINES + ["scalability_zi"]].copy()
    per_item["platinum_label"] = labels[ev]
    with integrity.open_new(items_csv) as f:
        per_item.to_csv(f, index=False)
    out_json = os.path.join(args.out, "extension.json")
    with integrity.open_new(out_json) as f:
        json.dump(record, f, indent=1)
    run_rec = {"ran": True, "exit_code": 0, "outputs": [os.path.relpath(p, args.package) for p in (out_json, items_csv, progress)]}
    with integrity.open_new(os.path.join(args.package, "results", "extension-run.json")) as f:
        json.dump(run_rec, f, indent=1)
    integrity.append_progress(progress, {"step": "done", "seconds": record["seconds"]})
    print(json.dumps({"verdict": verdict, "mechanism": mech_verdict, "seconds": record["seconds"]}))


if __name__ == "__main__":
    main()
