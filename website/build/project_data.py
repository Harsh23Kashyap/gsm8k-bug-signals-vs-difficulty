"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import csv
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ITEMS = "results/extension/eval_items.csv"
EXTENSION = "results/extension/extension.json"
BUDGET_FRACTION = 0.15
ORDERINGS = ("gr_mean", "proportion_correct", "prediction_variance", "fleiss_kappa")
SIGNALS = ("tetrachoric", "scalability_zij", "item_total_corr")
CHART_ROWS = [  # (score, claim holding its display strings, index of point, lower, upper in display_values)
    ("gr_mean", "C1", 4, 6, 7),
    ("tetrachoric", "C8", 0, 2, 3),
    ("scalability_zij", "C8", 4, 5, 6),
    ("item_total_corr", "C8", 7, 8, 6),
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    """Validation inputs under cache/ live in the shared research cache, which a batch copy leaves out."""
    path = os.path.join(PKG, rel)
    if not os.path.exists(path) and rel.startswith("cache/"):
        path = os.path.join(ROOT, rel)
    return path


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = resolve(rel)
            if rel.startswith("cache/") and not os.path.exists(path):
                print("not present, hash not checked:", rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    assert ITEMS in rec["inputs"] and EXTENSION in rec["inputs"], "the projected files are not validation inputs"


def stable_ranks(values):
    """1-based reading order, lowest score first, ties kept in file order (the runner's mergesort)."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0] * len(values)
    for pos, i in enumerate(order):
        ranks[i] = pos + 1
    return ranks


def build():
    rows = list(csv.DictReader(open(os.path.join(PKG, ITEMS))))
    ext = json.load(open(os.path.join(PKG, EXTENSION)))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    n = len(rows)
    budget = max(int(round(BUDGET_FRACTION * n)), 1)
    invalid = [r["platinum_label"] == "0" for r in rows]
    n_llms = int(claims["C15"]["display_values"][0])
    assert all(abs(float(r["proportion_correct"]) * n_llms - round(float(r["proportion_correct"]) * n_llms)) < 1e-9 for r in rows), "proportion correct is not a count of 90"
    ranks = {m: stable_ranks([float(r[m]) for r in rows]) for m in ORDERINGS}
    items = [{"id": r["item_id"], "invalid": invalid[i], "ranks": {m: ranks[m][i] for m in ORDERINGS}} for i, r in enumerate(rows)]
    found = {m: sum(1 for it in items if it["invalid"] and it["ranks"][m] <= budget) for m in ORDERINGS}
    n_invalid = sum(invalid)
    assert n == ext["n_eval"] and n_invalid == ext["n_invalid_eval"], "cohort size differs from extension.json"
    assert budget == ext["secondary"]["mcnemar_at_15pct"]["k"], "budget differs from extension.json"
    for m in ORDERINGS:
        assert abs(found[m] / n_invalid - ext["secondary"]["sensitivity"][m][str(BUDGET_FRACTION)]) < 1e-12, f"{m} sensitivity differs"
    inside = lambda it, m: it["ranks"][m] <= budget
    only_gr = [it for it in items if it["invalid"] and inside(it, "gr_mean") and not inside(it, "proportion_correct")]
    only_pc = [it for it in items if it["invalid"] and inside(it, "proportion_correct") and not inside(it, "gr_mean")]
    mc = ext["secondary"]["mcnemar_at_15pct"]
    assert len(only_gr) == mc["only_gr_mean"] and len(only_pc) == mc["only_control"], "split counts differ from extension.json"
    for it in only_gr + only_pc:  # evidence values only for the cases a visitor can open
        r = rows[next(i for i, x in enumerate(rows) if x["item_id"] == it["id"])]
        it["values"] = {k: float(r[k]) for k in ("gr_mean", "proportion_correct", "gr_resid") + SIGNALS}
    only_gr.sort(key=lambda it: it["ranks"]["gr_mean"] - it["ranks"]["proportion_correct"])
    only_pc.sort(key=lambda it: it["ranks"]["proportion_correct"] - it["ranks"]["gr_mean"])
    chart = []
    for score, cid, p, lo, hi in CHART_ROWS:
        rec = ext["primary"] if score == "gr_mean" else ext["secondary"]["single_signal_minus_control"][score]
        dv = claims[cid]["display_values"]
        row = {"score": score, "claim": cid, "point": rec["point"], "lo": rec["ci95"][0], "hi": rec["ci95"][1],
               "labels": [dv[p], dv[lo], dv[hi]]}
        for value, label in zip((row["point"], row["lo"], row["hi"]), row["labels"]):
            decimals = len(label.split(".")[1]) if "." in label else 0
            assert round(value, decimals) == float(label), f"{score}: {value} does not round to {label}"
        chart.append(row)
    margin = claims["C2"]["display_values"][5]
    assert margin == "0.07", "tie margin label moved in C2"
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims.values()],
        "source": {"items": ITEMS, "items_sha256": sha256(os.path.join(PKG, ITEMS)), "extension_sha256": sha256(os.path.join(PKG, EXTENSION))},
        "n_eval": n, "n_invalid": n_invalid, "n_llms": n_llms, "budget": budget,
        "found_at_budget": found,
        "split_cases": {"only_gr_mean": [it["id"] for it in only_gr], "only_proportion_correct": [it["id"] for it in only_pc]},
        "saved_case": only_gr[0]["id"],
        "chart": {"rows": chart, "margin": float(margin), "margin_label": margin},
        "items": items,
    }
    return data


def main():
    check_validations()
    data = build()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=None, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), "items", data["n_eval"], "sha256", data["data_sha256"][:12])


if __name__ == "__main__":
    main()
