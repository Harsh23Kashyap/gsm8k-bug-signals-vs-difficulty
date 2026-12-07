"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import csv
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    rows = list(csv.DictReader(open(os.path.join(PKG, data["source"]["items"]))))
    if hashlib.sha256(open(os.path.join(PKG, data["source"]["items"]), "rb").read()).hexdigest() != data["source"]["items_sha256"]:
        problems.append("eval_items.csv hash differs")
    ext = json.load(open(os.path.join(PKG, "results/extension/extension.json")))
    if len(rows) != len(data["items"]) or data["n_eval"] != ext["n_eval"] or data["n_invalid"] != ext["n_invalid_eval"]:
        problems.append("item counts differ")
    k = data["budget"]
    if k != ext["secondary"]["mcnemar_at_15pct"]["k"]:
        problems.append("budget differs from extension.json")
    for m, n_found in data["found_at_budget"].items():
        # independent recount: positions of invalid items in a (value, file index) sort
        order = sorted(((float(r[m]), i) for i, r in enumerate(rows)))
        got = sum(1 for pos, (_, i) in enumerate(order) if pos < k and rows[i]["platinum_label"] == "0")
        if got != n_found or abs(got / ext["n_invalid_eval"] - ext["secondary"]["sensitivity"][m]["0.15"]) > 1e-12:
            problems.append(f"found_at_budget {m} differs")
        rank = {i: pos + 1 for pos, (_, i) in enumerate(order)}
        for i, it in enumerate(data["items"]):
            if it["ranks"][m] != rank[i]:
                problems.append(f"rank {m} of item {it['id']} differs")
                break
    for i, (it, r) in enumerate(zip(data["items"], rows)):
        if it["id"] != r["item_id"] or it["invalid"] != (r["platinum_label"] == "0"):
            problems.append(f"item {i} id or label differs")
        for key, v in it.get("values", {}).items():
            if v != float(r[key]):
                problems.append(f"item {i} {key} differs")
    mc = ext["secondary"]["mcnemar_at_15pct"]
    if len(data["split_cases"]["only_gr_mean"]) != mc["only_gr_mean"] or len(data["split_cases"]["only_proportion_correct"]) != mc["only_control"]:
        problems.append("split case counts differ from extension.json")
    by_id = {it["id"]: it for it in data["items"]}
    for cid in data["split_cases"]["only_gr_mean"] + data["split_cases"]["only_proportion_correct"]:
        if set(by_id[cid].get("values", {})) != {"gr_mean", "proportion_correct", "gr_resid", "tetrachoric", "scalability_zij", "item_total_corr"}:
            problems.append(f"split case {cid} lacks its evidence values")
    for cid in data["split_cases"]["only_gr_mean"]:
        it = by_id[cid]
        if not (it["invalid"] and it["ranks"]["gr_mean"] <= k < it["ranks"]["proportion_correct"]):
            problems.append(f"split case {cid} is not found only by the Gaussian Rank Mean")
    for cid in data["split_cases"]["only_proportion_correct"]:
        it = by_id[cid]
        if not (it["invalid"] and it["ranks"]["proportion_correct"] <= k < it["ranks"]["gr_mean"]):
            problems.append(f"split case {cid} is not found only by proportion correct")
    for row in data["chart"]["rows"]:
        rec = ext["primary"] if row["score"] == "gr_mean" else ext["secondary"]["single_signal_minus_control"][row["score"]]
        if (row["point"], row["lo"], row["hi"]) != (rec["point"], rec["ci95"][0], rec["ci95"][1]):
            problems.append(f"chart row {row['score']} differs from extension.json")
        if not all(lab in claims[row["claim"]]["display_values"] for lab in row["labels"]):
            problems.append(f"chart row {row['score']} label not in claim {row['claim']}")
    if data["chart"]["margin_label"] not in claims["C2"]["display_values"]:
        problems.append("tie margin label not in C2")
    for p in problems[:20]:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['items'])} items, {len(data['chart']['rows'])} chart rows)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
