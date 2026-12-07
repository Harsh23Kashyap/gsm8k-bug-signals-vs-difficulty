"""Check a review slip exported by the site against data.json, claims.json and the validated item-level output.

Usage, from the package folder: python3 website/tools/check_export.py <slip.json>
"""
import csv
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main(path):
    slip = json.load(open(path))
    data_path = os.path.join(PKG, "website", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(PKG, "website", "public", "data.json")
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if slip.get(key) != data.get(key):
            problems.append(f"{key} differs from data.json")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not slip.get("claim_ids") or not set(slip["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    items_rel = data["source"]["items"]
    if hashlib.sha256(open(os.path.join(PKG, items_rel), "rb").read()).hexdigest() != slip.get("source_items_sha256"):
        problems.append("eval_items.csv hash differs from the slip")
    rows = list(csv.DictReader(open(os.path.join(PKG, items_rel))))
    index = next((i for i, r in enumerate(rows) if r["item_id"] == slip.get("item_id")), None)
    if index is None:
        problems.append("item_id not in the held-out cohort")
    else:
        row = rows[index]
        if (row["platinum_label"] == "0") != (slip.get("platinum_label") == "invalid"):
            problems.append("platinum label differs")
        if slip.get("n_eval") != len(rows) or slip.get("budget") != data["budget"]:
            problems.append("cohort size or budget differs")
        methods = set(slip.get("ranks", {}))
        if "gr_mean" not in methods or slip.get("comparison") not in methods or len(methods) != 2:
            problems.append("ranks must hold gr_mean and the comparison")
        for m in methods:
            if m not in rows[0]:
                problems.append(f"unknown ranking {m}")
                continue
            order = sorted((float(r[m]), i) for i, r in enumerate(rows))
            rank = next(pos + 1 for pos, (_, i) in enumerate(order) if i == index)
            if slip["ranks"][m] != rank:
                problems.append(f"rank by {m} is {slip['ranks'][m]}, recomputed {rank}")
            if slip.get("read_within_budget", {}).get(m) != (rank <= data["budget"]):
                problems.append(f"read_within_budget for {m} is wrong")
        for key, value in (slip.get("values") or {}).items():
            if value != float(row[key]):
                problems.append(f"value {key} differs from eval_items.csv")
        if not slip.get("values"):
            problems.append("values missing")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", slip.get("item_id"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
