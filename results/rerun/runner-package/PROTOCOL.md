# Protocol: does the Gaussian Rank Mean beat item difficulty at finding invalid GSM8K items?

Paper: Truong et al., "Fantastic Bugs and Where to Find Them in AI Benchmarks", arXiv 2511.16842v1. Registered 2026-12-02.

## Status at registration

UNRUN; locally frozen. The sealed files are this protocol, `src/fbsignals.py`, `scripts/run_extension.py`, `scripts/run_baseline.py`, `tests/test_fbsignals.py`, `environment/requirements.in` and `environment/requirements.lock.txt` (hashes in `results/freeze.json`). Before the seal only the development slice's labels were read (`results/exposure-ledger.md`).

## Question

On GSM8K, how much of the measurement-theoretic signals' advantage in finding GSM8K-Platinum invalid items is explained by item difficulty alone?

## Hypothesis

The Gaussian Rank Mean of the three signals ranks invalid items above valid ones more often than proportion correct does, on items held out from all development work. Mechanism: a wrong answer key or an ambiguous question weakens an item's covariance with ability by more than its difficulty predicts (weak models can match a wrong key or answer an ambiguous item at random), which is what Corollaries 1 and 2 of the paper turn into a signal. Difficulty alone sees only that such items look hard.

## Data

`raw/lite_gsm_results_enhanced.pkl` from https://huggingface.co/datasets/stair-lab/fantastic-bugs at revision f352dfc90388ed0e67309dd7898bb411469db387, sha256 e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94 (checked by the runner). 90 HELM LLMs by 997 GSM8K items, binary correctness; 88 items carry `platinum_label` 0 (invalid). The labels cover only ambiguous questions and wrong keys, so they are a narrow, biased subset of invalid items (paper, page 6).

## Evaluation cohort

Rule, fixed now: an item belongs to the development slice when the first 8 hex digits of sha256("fb-gsm-split-v1:" + item id) are 0 modulo 5, where the item id is the first 16 hex digits of sha256 of the question text (`split_of` in `src/fbsignals.py`). Development slice: 205 items, 22 invalid, used before the seal for the baseline and the power check. Evaluation cohort: the other 792 items; their labels have not been read.

Size: the development-slice bootstrap gives a standard error of 0.0618 for the primary difference at 205 items. Under the precision floor below, the smallest cohort that clears it is 614 items (205 times (1.96 times 0.0618 / 0.07) squared, rounded up). The cohort is all 792 held-out items rather than a 614-item subset, because scoring cost does not depend on how many items are evaluated (the signals are computed from the whole matrix in one pass) and the standard error estimate rests on only 22 invalid items. Expected at 792: standard error 0.031, 95% half-width 0.062, minimum detectable difference 0.088 at 80% power and two-sided alpha 0.05.

## Methods

- Scores, computed once on the full 90 by 997 matrix with no labels (`compute_scores`): mean tetrachoric correlation (the pyrelimri 2.2.3 formula, diagonal included), the code's scalability `Zij.mean(0)`, item-total correlation, prediction variance, Fleiss' kappa, the item-level Zi, and proportion correct. Gaussian Rank Mean: mean of the Gaussian ranks of the three signals (`rank(method='first')`, then the normal quantile of rank / (N + 1)).
- Ranking: ascending, lower means more suspicious, stable sort for ties.
- Mechanism check: the Gaussian Rank Mean minus a cubic polynomial fit of it on logit(proportion correct), fitted over all 997 items without labels (`difficulty_residual`). Its AUROC on the evaluation cohort tests whether the signals separate invalid items once difficulty is removed.
- Runner: `scripts/run_extension.py` checks the seal, refuses an existing output directory, checks the input hash, and writes `results/extension/extension.json`, `results/extension/eval_items.csv`, `results/extension/progress.jsonl` and `results/extension-run.json`.

## Control

Proportion correct (lowest first), from the same matrix with no labels. It is the strongest equally informed control we found on the development slice (AUROC 0.700, against 0.427 for prediction variance and 0.500 for Fleiss' kappa, the paper's two baselines), and it is the confound Table 2 (page 14) names for two of the three signals.

## Primary endpoint

Delta = AUROC(Gaussian Rank Mean) minus AUROC(proportion correct) on the 792 evaluation items, where AUROC is the probability that a random invalid item scores lower than a random valid item (ties count half). Numerical target for "signals add information beyond difficulty": the 95% bootstrap interval of Delta lies above 0. The development-slice point estimate was 0.103 (95% interval -0.015 to 0.234), which is not a prediction of the evaluation value.

## Analysis plan

- Independent unit: the item. No clustering is modeled; GSM8K items are separate problems, and all 90 LLMs answer every item.
- Interval: paired, label-stratified bootstrap over items, 2,000 resamples, seed 0. Both rankings are evaluated on the same resampled items.
- Decision rules on Delta: 95% interval above 0, signals add information beyond difficulty; 95% interval below 0, difficulty ranks invalid items better; 90% interval inside plus or minus 0.07 (the equivalence margin), tie; anything else, inconclusive.
- Precision floor: if the realized 95% half-width exceeds 0.07, the result is reported as below the precision floor and called inconclusive whatever the point estimate.
- Minimum detectable effect and sample size: 0.088 at 792 items (above). A margin of 0.03 was considered and dropped before the seal because the expected 90% half-width, 0.052, exceeds it, so a tie could never be declared.
- Mechanism check: the residual AUROC's 95% interval (same bootstrap, seed 0) above 0.5 supports the mechanism, below 0.5 contradicts it, otherwise inconclusive. A supported primary with a non-supported mechanism check is reported as a gain without the mechanism claim.
- Discordant-pair floor: for the McNemar secondary at a 15% budget (119 items), at least 10 invalid items must be found by exactly one of the two rankings; below that the McNemar result is reported as below the floor.
- Seeds: bootstrap seed 0 for every interval; seed 1 for the primary only, as a rerun check.

## Secondary measures

- Sensitivity at 10%, 15% and 30% of the cohort inspected, AUROC and Precision@40 (50 scaled to 792 of 997 items) for every score.
- Delta for each single signal against proportion correct.
- McNemar exact test at a 15% budget, Gaussian Rank Mean against proportion correct.
- Item-level Zi against the code's Zij mean.

## Costs

CPU only, no API, no GPU, no money. The baseline-sized computation took 9.991 s wall time; the sealed run (6 bootstraps of 2,000 resamples) is estimated at under 2 minutes. Run it through `python3 -m prt heavy`.

## Rerun tolerance

Scores, AUROCs, sensitivities and precision are deterministic: a clean rerun must reproduce them to 1e-12. Bootstrap interval bounds must match exactly for the same seed; between seeds 0 and 1 the primary interval bounds must agree within 0.01 (the runner records this as `seed_bounds_within_0.01`), otherwise the bootstrap is rerun with 10,000 resamples and that is reported as an amendment.

## Failure handling

- Seal check fails, or the input hash differs: stop; nothing runs.
- The runner fails partway: the output directory and the receipt are kept. A fix goes in `AMENDMENT-1.md`, and the next attempt writes to a new directory (`--out results/extension-run2`).
- Results are never overwritten; the runner refuses an existing output directory.

## Validation scope

A separate validator, written by a different agent from `results/extension/eval_items.csv`, this protocol and the paper's AUROC and sensitivity definitions, recomputes Delta, the residual AUROC and the sensitivities without importing `src/fbsignals.py` or the runners. The validation covers this GSM8K cohort and these labels only; it says nothing about other benchmarks, other label sets, or invalid items that GSM8K-Platinum does not mark.

## Unrun

- The sealed extension run, from the research root: `cd toolkit && python3 -m prt heavy -- python3 -c "import os; from prt import integrity; P=os.path.abspath('../projects/study-125'); integrity.run_with_receipt([P+'/environment/.venv/bin/python', P+'/scripts/run_extension.py'], P+'/results/receipts/extension-run1.json.gz', cwd=P, env={'HOME': os.environ['HOME'], 'PATH': '/usr/bin:/bin'})"`.
- Figure 2(a) (Precision@50 over 10 pool sizes by 10 shuffles), after the sealed run, because it needs every item's label.
- A released-output replay on a split whose released `tetrachoric_correlation` values are not empty (the GSM8K split's 16 values are all NaN).
- The license of the GSM8K-Platinum labels, and whether Vendrow et al. (2025) report a difficulty-only ranking.
