# Baseline fidelity

Written on 2026-12-02 before the baseline ran. Paper: Truong et al., "Fantastic Bugs and Where to Find Them in AI Benchmarks", arXiv 2511.16842v1. The Verdict section was filled after the run.

## Reported

- Figure 1 (left), page 6: sensitivity on GSM8K (90 LLMs by 997 items, 88 items marked invalid by GSM8K-Platinum) against the number of questions inspected, for tetrachoric correlation, item scalability, item-total correlation, their Gaussian Rank Mean and the vote rules, against prediction variance and Fleiss' kappa. The paper gives no table for these curves. Read from the plot (approximate): the three signals and the Gaussian Rank Mean reach about 0.6 near 100 to 150 inspected questions and about 0.8 near 300; prediction variance and Fleiss' kappa stay near the diagonal.
- Figure 2(a), page 7: Precision@50 on GSM8K against LLM pool size, 10 shuffles. Read from the plot: about 0.21 to 0.26 at the smallest pool and about 0.62 to 0.66 at 90 LLMs.
- Released outputs: the dataset file `data/gsm-00000-of-00001.parquet` (revision f352dfc) holds 16 GSM8K items flagged by the authors, each with a released `tetrachoric_correlation` value.

## Ours

- Input: `raw/lite_gsm_results_enhanced.pkl`, sha256 e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94, 90 by 997, no missing rows and no zero-variance items. The pickle opcodes were listed before loading; it imports only numpy, pandas and builtins.slice.
- Scores are computed once on the full 90 by 997 matrix; scoring reads no labels. Labels are read only for the development slice: items whose salted hash of the question text falls in 1 of 5 buckets (rule in `src/fbsignals.py`, `split_of`). Sensitivity is measured inside that slice, ranking the slice's items by their full-matrix scores, at 10%, 15% and 30% of the slice inspected (the slice-scale versions of about 100, 150 and 300 of 997).
- Tetrachoric correlation is a vectorized form of the pyrelimri 2.2.3 formula the upstream code calls, cos(pi / (1 + sqrt(AD / BC))), with the same NaN and identical-column rules; a test compares it with pyrelimri on random item pairs.
- Scalability follows the upstream code (`Zij.mean(0)`). The item-level Zi the paper defines on page 4 is computed alongside and reported as a secondary column only.
- Fleiss' kappa is one number for the whole matrix, so its ranking is a tie broken by file order (stable sort). The upstream figure code uses pandas' default sort for ties.
- Figure 2(a) is not run in this stage: Precision@50 over all 997 items would expose the evaluation items' labels before the seal. It stays unrun.
- One CPU process, no parallel workers.

## Tolerance

Stated before the run.

- T1, released-output replay: for every released GSM8K item matched by question text, the absolute difference between our mean tetrachoric correlation and the released value is at most 1e-6. The count matched out of 16 is reported.
- T2, ordering on the development slice: at 15% of the slice inspected, each of the three signals and the Gaussian Rank Mean reaches a sensitivity of at least 0.40, and the Gaussian Rank Mean exceeds both prediction variance and Fleiss' kappa by at least 0.20.
- T3, level: at 30% of the slice inspected, the Gaussian Rank Mean sensitivity lies between 0.60 and 1.00 (plot reading 0.8; with about 18 invalid items in the slice one item moves sensitivity by about 0.056).
- Decision rule: T1 failing means our pipeline differs from the authors' and must be explained before the seal. T2 or T3 failing is recorded as a discrepancy with its likely cause; the extension design is then revisited.

## Verdict

Filled after the run on 2026-12-02. Evidence label: actual local execution, development slice only.

- Runs: attempt 1 failed before scoring (our pickle allow-list check misread memoized strings and refused the file; receipt `results/receipts/baseline-run1.json.gz`, empty directory `results/baseline/` kept). The loader was replaced by an allow-list unpickler; attempt 2 completed in 9.991 s wall time (receipt `results/receipts/baseline-run2.json.gz`, outputs in `results/baseline-run2/`). Slice: 205 of 997 items, 22 of them invalid.
- T1, not testable on GSM8K: all 16 released `tetrachoric_correlation` values in the GSM8K split are NaN at revision f352dfc, and 11 of the 16 question texts match the matrix exactly. Decision: the estimator is checked against pyrelimri 2.2.3 on random item pairs instead (test passes at 1e-12), and the full chain is checked by T2 and T3. A replay on a split with non-empty released values is unrun.
- T2, pass: at 15% of the slice inspected, tetrachoric, scalability, item-total correlation and the Gaussian Rank Mean each find 12 of 22 (0.545); prediction variance finds 3 of 22 (0.136) and Fleiss' kappa 2 of 22 (0.091), so the Gaussian Rank Mean leads by 0.409 and 0.455.
- T3, pass: at 30% inspected, the Gaussian Rank Mean finds 16 of 22 (0.727).
- Overall: within tolerance on T2 and T3; T1 could not be tested because the released GSM8K values are empty. The reported ordering is reproduced on this slice.
- Also seen on the slice (not part of the tolerance): AUROC (invalid items scoring lower) 0.804 for the Gaussian Rank Mean, 0.700 for proportion correct, 0.427 for prediction variance and 0.500 for Fleiss' kappa (one value, 0.163, for the whole matrix). The item-level Zi and the code's Zij mean give the same sensitivity at all three budgets.
- Unrun: Figure 2(a), Precision@50 over pool sizes, because it needs labels of every item; it is listed in PROTOCOL.md for after the sealed run.
