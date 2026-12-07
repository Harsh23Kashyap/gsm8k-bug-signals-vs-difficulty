# Exposure ledger

What was seen before the seal, newest last. Item labels are GSM8K-Platinum `platinum_label` values in the response matrix (0 means invalid).

- 2026-12-02, data inspection: shape 90 by 997, total label counts 909 valid and 88 invalid (the paper's figure). No per-item label read.
- 2026-12-02, baseline attempt 1: failed before scoring; nothing seen.
- 2026-12-02, baseline attempt 2 (`results/baseline-run2/`): labels of the 205 development-slice items read. Seen on the slice: sensitivity at 10%, 15% and 30% and AUROC for every method, including the control (proportion correct), and the bootstrap of the Gaussian Rank Mean minus the control (point 0.103, 95% interval -0.015 to 0.234).
- Released curated output `data/gsm-00000-of-00001.parquet`: only the `question` and `tetrachoric_correlation` columns were loaded (all 16 values NaN). The `review` and `answer_key` columns were not read.
- `results/baseline-run2/scores_no_labels.csv` holds label-free scores for all 997 items, which is the input the sealed run recomputes.
- Evaluation cohort (792 items): no per-item label read and no metric computed on it. Its invalid count, 66, follows from the totals above and carries no item-level information.
- 2026-12-02 02:54, after the seal (02:34:41): the sealed run (`results/extension/`) read the labels of the 792 evaluation items for the first time; 66 are invalid, as the totals implied. Nothing on this cohort was computed before that run.
