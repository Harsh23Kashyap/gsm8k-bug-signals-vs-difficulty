# Claims

Every sentence and number planned for the site or the email, with its evidence label and the files that back it. The same entries, with display values, are in claims.json.

## C1

On 792 held-out GSM8K items (66 marked invalid by GSM8K-Platinum), the Gaussian Rank Mean of the paper's three signals reached an AUROC of 0.834 against 0.799 for proportion correct, a difference of 0.035 (95% interval -0.016 to 0.089).

- Label: actual local execution
- Evidence: `results/extension/extension.json#/n_eval`, `results/extension/extension.json#/n_invalid_eval`, `results/extension/extension.json#/primary/auroc_gr_mean`, `results/extension/extension.json#/primary/auroc_control`, `results/extension/extension.json#/primary/point`, `results/extension/extension.json#/primary/ci95`

## C2

By the rules registered before the run, the result is inconclusive: the 95% interval includes 0, so the target was missed, and the 90% interval (-0.008 to 0.081) reaches past the 0.07 tie margin.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/verdict`, `results/extension/extension.json#/primary/ci90`, `PROTOCOL.md`

## C3

The result is not below the precision floor: the 95% half-width is 0.052 against a floor of 0.07, and the point estimate is below the 0.088 minimum detectable difference planned for 792 items at 80% power.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/primary/ci95`, `PROTOCOL.md`

## C4

With a label-free cubic fit on logit difficulty removed, the Gaussian Rank Mean still separated invalid from valid items: AUROC 0.622 (95% interval 0.551 to 0.695).

- Label: actual local execution
- Evidence: `results/extension/extension.json#/mechanism_check/auroc_residual`, `results/extension/extension.json#/mechanism_check/ci95`, `results/extension/extension.json#/mechanism_check/verdict`

## C5

At 15% of the held-out items inspected (119 of 792), the Gaussian Rank Mean found 40 of 66 invalid items, proportion correct 35 of 66, prediction variance 14 of 66 and Fleiss' kappa 18 of 66.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/sensitivity`, `results/extension/extension.json#/secondary/mcnemar_at_15pct/k`

## C6

At that budget, 9 invalid items were found only by the Gaussian Rank Mean and 4 only by proportion correct (13 discordant, exact McNemar p 0.267).

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/mcnemar_at_15pct`

## C7

Precision@40 was 26 of 40 for the Gaussian Rank Mean and 24 of 40 for proportion correct.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/precision_at_40`

## C8

Single signals minus proportion correct: tetrachoric correlation 0.045 (95% interval -0.0003 to 0.093), scalability 0.027 (-0.026 to 0.082), item-total correlation 0.024 (-0.029 to 0.082); no 95% interval lies above 0.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/single_signal_minus_control`

## C9

Prediction variance reached an AUROC of 0.495 and Fleiss' kappa exactly 0.5; in the released code Fleiss' kappa is one number for the whole matrix, so as a ranking it is file order.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/auroc_low/prediction_variance`, `results/extension/extension.json#/secondary/auroc_low/fleiss_kappa`, `BASELINE_FIDELITY.md`

## C10

With bootstrap seed 1 the 95% interval was -0.018 to 0.090, within 0.01 of seed 0.

- Label: actual local execution
- Evidence: `results/extension/extension.json#/secondary/rerun_seed1_primary/ci95`, `results/extension/extension.json#/secondary/seed_bounds_within_0.01`

## C11

On the 205-item development slice (22 invalid), each signal and the Gaussian Rank Mean found 12 of 22 invalid items at 15% inspected, against 3 of 22 for prediction variance and 2 of 22 for Fleiss' kappa.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`, `results/baseline-run2`

## C12

The released-value check could not be run: all 16 released GSM8K tetrachoric values are empty (NaN) at the dataset revision used.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`

## C13

A separately written validator recomputed the results from the item-level output: 78 of 78 checks passed and 9 of 9 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`

## C14

A clean rerun matched 86 of 86 result fields, and the item-level output file was byte identical.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/compared`, `results/rerun.json#/eval_items_byte_identical`

## C15

Data: 90 HELM LLMs answering 997 GSM8K items, 88 of them marked invalid by GSM8K-Platinum; the sealed run took 6.633 s in one CPU process.

- Label: actual local execution
- Evidence: `PROTOCOL.md`, `results/extension-run.json#/receipt_seconds`

## C16

Not run: Figure 2(a), Precision@50 against LLM pool size; a released-value replay on a benchmark with non-empty values; the license of the GSM8K-Platinum labels; whether Vendrow et al. (2025) report a difficulty-only ranking.

- Label: unrun
- Evidence: `PROTOCOL.md`
