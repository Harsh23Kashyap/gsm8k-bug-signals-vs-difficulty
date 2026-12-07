"""Compare the clean rerun against the sealed run by the PROTOCOL.md rerun tolerance rules.

Deterministic values (scores, AUROCs, sensitivities, precision, counts) must agree to 1e-12; bootstrap
bounds for the same seed must match exactly. Writes results/rerun.json and never overwrites it.
"""
import gzip
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, RERUN = "results/extension", "results/rerun/extension"
TOL = 1e-12
EXCLUDED = ["seconds"]


def flatten(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flatten(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flatten(v, f"{path}[{i}]")
    else:
        yield path, x


def main():
    a = dict(flatten(json.load(open(os.path.join(PKG, FIRST, "extension.json")))))
    b = dict(flatten(json.load(open(os.path.join(PKG, RERUN, "extension.json")))))
    diffs, compared = [], []
    for key in sorted(set(a) | set(b)):
        if key in EXCLUDED:
            continue
        compared.append(key)
        x, y = a.get(key), b.get(key)
        boot = "ci95" in key or "ci90" in key or key.endswith(".se")
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            ok = (x == y) if boot else abs(x - y) <= TOL
        else:
            ok = x == y
        if not ok:
            diffs.append({"field": key, "first": x, "rerun": y})
    ca = pd.read_csv(os.path.join(PKG, FIRST, "eval_items.csv"), dtype={"item_id": str})
    cb = pd.read_csv(os.path.join(PKG, RERUN, "eval_items.csv"), dtype={"item_id": str})
    same_shape = ca.shape == cb.shape and list(ca.columns) == list(cb.columns)
    if not same_shape or not ca["item_id"].equals(cb["item_id"]) or not ca["platinum_label"].equals(cb["platinum_label"]):
        diffs.append({"field": "eval_items.csv ids, labels or shape", "first": list(ca.shape), "rerun": list(cb.shape)})
    else:
        num = [c for c in ca.columns if c not in ("item_id", "platinum_label")]
        gap = float(np.abs(ca[num].to_numpy() - cb[num].to_numpy()).max())
        if gap > TOL:
            diffs.append({"field": "eval_items.csv numeric columns", "first": 0, "rerun": gap})
    sha = {p: hashlib.sha256(open(os.path.join(PKG, p, "eval_items.csv"), "rb").read()).hexdigest() for p in (FIRST, RERUN)}
    receipt = json.load(gzip.open(os.path.join(PKG, "results", "receipts", "rerun-run1.json.gz")))
    record = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/.venv, environment/requirements.lock.txt), no new build; "
                       "python -B with PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX set to an empty directory, "
                       "so no cached bytecode was read or written; env reduced to HOME and PATH=/usr/bin:/bin",
        "commands": [
            "cd toolkit && python3 -m prt heavy -- python3 -c \"import os; from prt import integrity; "
            "P=os.path.abspath('../projects/study-125'); R=P+'/results/rerun'; integrity.run_with_receipt("
            "[P+'/environment/.venv/bin/python', '-B', P+'/scripts/run_extension.py', '--package', R+'/runner-package', "
            "'--out', R+'/extension'], P+'/results/receipts/rerun-run1.json.gz', cwd=P, env={'HOME': os.environ['HOME'], "
            "'PATH': '/usr/bin:/bin', 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPYCACHEPREFIX': R+'/empty-pycache'}, "
            "inputs=[os.path.abspath('../cache/datasets/stair-lab-fantastic-bugs-f352dfc/raw/lite_gsm_results_enhanced.pkl')])\"",
            "environment/.venv/bin/python -B validate/compare_rerun.py",
        ],
        "runner_package_note": "--package points at results/rerun/runner-package, byte-identical copies of the 7 sealed files "
                               "and results/freeze.json, so the runner's seal check passed there and its own run record went to "
                               "results/rerun/runner-package/results/extension-run.json instead of overwriting results/extension-run.json; "
                               "the code executed is the package's own scripts/run_extension.py and src/fbsignals.py",
        "receipt": {"path": "results/receipts/rerun-run1.json.gz", "returncode": receipt["returncode"],
                    "seconds": receipt["seconds"], "input_sha256_matches": list(receipt["input_sha256"].values())
                    == ["e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94"]},
        "re_run": "every method and control: 7 scores, Gaussian Rank Mean, residual, proportion correct, all 6 bootstraps, McNemar",
        "compared": compared + ["eval_items.csv (792 rows by 11 columns)"],
        "excluded_fields": EXCLUDED,
        "tolerances": {"deterministic values": TOL, "bootstrap bounds and standard errors, same seed": "exact"},
        "eval_items_sha256": sha,
        "eval_items_byte_identical": sha[FIRST] == sha[RERUN],
        "matched": not diffs and receipt["returncode"] == 0,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "fields": len(compared), "differences": diffs,
                      "byte_identical_csv": record["eval_items_byte_identical"]}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
