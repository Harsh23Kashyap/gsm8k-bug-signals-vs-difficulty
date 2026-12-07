# Findings

Paper: Truong et al., "Fantastic Bugs and Where to Find Them in AI Benchmarks", arXiv 2511.16842v1 (NeurIPS 2025 Datasets and Benchmarks Track). Data: the authors' released GSM8K response matrix, 90 HELM LLMs answering 997 items, with 88 items marked invalid by GSM8K-Platinum. Question: how much of the paper's signal for finding invalid items is item difficulty alone? All numbers below come from actual local execution on a CPU unless a line says otherwise.

## Primary result: inconclusive, target missed

On the 792 held-out items (66 of them invalid), the Gaussian Rank Mean of the paper's three signals (tetrachoric correlation, item scalability, item-total correlation) reached an AUROC of 0.834. The control, proportion correct with the lowest first, reached 0.799 on the same items. The difference is 0.035, with a 95% bootstrap interval of -0.016 to 0.089 (standard error 0.027, 2,000 paired resamples, seed 0).

By the rules registered before the run, this is inconclusive. The 95% interval includes 0, so the target (an interval above 0) was missed. It is not a tie either: the 90% interval, -0.008 to 0.081, reaches past the 0.07 tie margin. The result is not below the precision floor, since the 95% half-width is 0.052 and the floor is 0.07. The point estimate sits below the 0.088 minimum detectable difference planned for 792 items, and below the 0.103 seen on the development slice before the seal.

A second bootstrap seed (seed 1) gave a 95% interval of -0.018 to 0.090. Both bounds are within 0.01 of seed 0, so the planned 10,000-resample amendment was not needed.

## Mechanism check: supported on its own rule

After a label-free cubic fit of the Gaussian Rank Mean on logit difficulty was removed, the residual still separated invalid from valid items, with an AUROC of 0.622 (95% interval 0.551 to 0.695, above 0.5). The protocol has no rule that combines an inconclusive primary with a supported mechanism check, so the two are reported separately and the primary is not called a gain.

## Secondary results on the 792 held-out items

At 15% of the cohort inspected (119 of 792 items), the Gaussian Rank Mean found 40 of 66 invalid items and proportion correct found 35 of 66. The paper's two baselines found fewer: 14 of 66 for prediction variance and 18 of 66 for Fleiss' kappa. So the ordering the paper reports against its own baselines holds on items that no development work touched. Prediction variance had an AUROC of 0.495 and Fleiss' kappa exactly 0.5.

At the same budget, 9 invalid items were found only by the Gaussian Rank Mean and 4 only by proportion correct. That gives 13 discordant items (the floor was 10) and an exact McNemar p of 0.267.

Precision@40 (the paper's 50 scaled to 792 of 997 items) was 26 of 40 for the Gaussian Rank Mean and 24 of 40 for proportion correct.

Against proportion correct, the single signals differ by 0.045 for tetrachoric correlation (95% interval -0.0003 to 0.093), 0.027 for scalability (-0.026 to 0.082) and 0.024 for item-total correlation (-0.029 to 0.082). None of the three 95% intervals lies above 0.

The item-level Zi that the paper defines on page 4 reached an AUROC of 0.824, against 0.826 for the code's Zij mean that the main results use.

## Baseline on the development slice

Before the seal, the baseline ran on a 205-item development slice with 22 invalid items. At 15% inspected, each of the three signals and the Gaussian Rank Mean found 12 of 22, against 3 of 22 for prediction variance and 2 of 22 for Fleiss' kappa. At 30% inspected, the Gaussian Rank Mean found 16 of 22. Both results are within the tolerance stated before the run.

## What failed

- The primary target was missed: the 95% interval of the difference includes 0.
- The released-value check was not testable. All 16 released GSM8K tetrachoric values are empty (NaN) at the dataset revision used, so the estimator was checked against pyrelimri 2.2.3 on random item pairs instead (equal within 1e-12).
- The first baseline attempt stopped before scoring because our pickle safety check refused the file. The check was replaced by an allow-list unpickler and the second attempt completed. Both receipts are kept.
- In the released code, Fleiss' kappa is one number for the whole matrix. As a ranking it reduces to file order, which is why its AUROC is exactly 0.5.

## Limits

- The GSM8K-Platinum labels mark only ambiguous questions and wrong answer keys, a narrow and biased subset of invalid items (paper, page 6). Both defects tend to make an item look hard, which favors a difficulty control.
- One benchmark and 66 invalid items. The design was planned to detect a difference of 0.088 with 80% power, so a true difference the size of the observed 0.035 had much less power to show.
- The item is the unit of analysis. Every one of the 90 LLMs answers every item, and no clustering is modeled.
- The main signals follow the released code's scalability (Zij mean), not the item-level Zi from the paper's text. The two differ by 0.002 in AUROC here.

## Verification

- A validator written separately from the analysis code recomputed the difference, the residual AUROC, the sensitivities, Precision@40 and the McNemar counts from the item-level output. 78 of 78 checks passed and 9 of 9 planted corruptions were rejected (separately implemented local validation). Its bootstrap was independent, not draw for draw, and matched every reported interval bound within 0.01. It did not refit the cubic difficulty model.
- A clean rerun with bytecode caching off and a reduced environment matched 86 of 86 result fields, and the item-level output file was byte identical (clean rerun).
- The sealed run took 6.633 s in one CPU process.

## Unrun

- Figure 2(a), Precision@50 against LLM pool size over 10 shuffles. No runner is written yet.
- A released-value replay on a benchmark whose released tetrachoric values are not empty.
- The license of the GSM8K-Platinum labels.
- Whether Vendrow et al. (2025), the source of GSM8K-Platinum, report a difficulty-only ranking.
- The LLM-judge path (Section 4.3), which needs a paid API and is out of scope.
- A re-judgment of the authors' expert review behind Figure 1 (right).
