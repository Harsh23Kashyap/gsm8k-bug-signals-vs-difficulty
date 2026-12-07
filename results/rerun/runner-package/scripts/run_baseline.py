"""Development-slice baseline: released-output replay, Figure 1 (left) ordering, and the discriminating-power check.

Reads labels of development-slice items only. Refuses to overwrite an earlier output directory.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
from src import fbsignals as fb  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache", "datasets", "stair-lab-fantastic-bugs-f352dfc")
FRACTIONS = [0.10, 0.15, 0.30]
METHODS = fb.SIGNALS + ["gr_mean", "scalability_zi"] + fb.BASELINES + ["proportion_correct"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(PKG, "results", "baseline"))
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"refusing to overwrite {args.out}")
    os.makedirs(args.out)
    progress = os.path.join(args.out, "progress.jsonl")
    started = time.time()

    pkl = os.path.join(CACHE, "raw", "lite_gsm_results_enhanced.pkl")
    df = fb.load_matrix(pkl)
    scores = fb.compute_scores(df)
    scores["split"] = [fb.split_of(i) for i in scores["item_id"]]
    integrity.append_progress(progress, {"step": "scored", "shape": list(df.shape), "seconds": round(time.time() - started, 2)})
    with integrity.open_new(os.path.join(args.out, "scores_no_labels.csv")) as f:
        scores.to_csv(f, index=False)

    released = pd.read_parquet(os.path.join(CACHE, "data", "gsm-00000-of-00001.parquet"), columns=["question", "tetrachoric_correlation"])
    text_to_row = {t: i for i, t in enumerate(df.columns.get_level_values("input.text"))}
    replay = []
    for q, val in zip(released["question"], released["tetrachoric_correlation"]):
        row = text_to_row.get(q)
        replay.append({"matched": row is not None, "released": float(val),
                       "ours": None if row is None else float(scores["tetrachoric"].iloc[row])})
    diffs = [abs(r["ours"] - r["released"]) for r in replay if r["matched"]]

    labels = df.columns.get_level_values("platinum_label").to_numpy()
    dev = (scores["split"] == "dev").to_numpy()
    invalid_dev = labels[dev] == 0
    dev_scores = scores[dev]
    sens = {m: fb.sensitivity_at(dev_scores[m].to_numpy(), invalid_dev, FRACTIONS) for m in METHODS}
    auc = {m: fb.auroc_low(dev_scores[m].to_numpy(), invalid_dev) for m in METHODS}

    n_dev, n_eval = int(dev.sum()), int((~dev).sum())
    power = {}
    for other in ["proportion_correct", "prediction_variance"]:
        bs = fb.paired_bootstrap(dev_scores["gr_mean"].to_numpy(), dev_scores[other].to_numpy(), invalid_dev, n_boot=2000, seed=0)
        se_eval = bs["se"] * np.sqrt(n_dev / n_eval)
        power[f"gr_mean_minus_{other}"] = {**bs, "se_scaled_to_eval": float(se_eval),
                                           "mde_80pct_power_eval": float(2.8 * se_eval),
                                           "ci95_halfwidth_eval": float(1.96 * se_eval)}

    t2 = all(sens[m][0.15] >= 0.40 for m in fb.SIGNALS + ["gr_mean"]) and all(
        sens["gr_mean"][0.15] - sens[b][0.15] >= 0.20 for b in fb.BASELINES)
    t3 = 0.60 <= sens["gr_mean"][0.30] <= 1.00
    record = {
        "input_sha256": integrity.sha256_file(pkl),
        "n_items": int(df.shape[1]), "n_llms": int(df.shape[0]),
        "n_dev": n_dev, "n_eval": n_eval, "n_invalid_dev": int(invalid_dev.sum()),
        "released_replay": {"n_released": len(replay), "n_matched": len(diffs),
                            "max_abs_diff": max(diffs) if diffs else None, "rows": replay},
        "dev_sensitivity": {m: {str(k): v for k, v in d.items()} for m, d in sens.items()},
        "dev_auroc_low": auc,
        "power_check": power,
        "tolerance": {"T1": bool(diffs) and len(diffs) == len(replay) and max(diffs) <= 1e-6, "T2": t2, "T3": t3},
        "fleiss_kappa_value": float(scores["fleiss_kappa"].iloc[0]),
        "seconds": round(time.time() - started, 2),
    }
    with integrity.open_new(os.path.join(args.out, "baseline.json")) as f:
        json.dump(record, f, indent=1)
    integrity.append_progress(progress, {"step": "done", "seconds": record["seconds"]})
    print(json.dumps({k: record[k] for k in ("n_dev", "n_eval", "n_invalid_dev", "tolerance", "seconds")}))


if __name__ == "__main__":
    main()
