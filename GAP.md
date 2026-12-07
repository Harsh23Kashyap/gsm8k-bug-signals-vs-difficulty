# Gap

Paper: Truong et al., "Fantastic Bugs and Where to Find Them in AI Benchmarks", NeurIPS 2025 Datasets and Benchmarks Track, arXiv 2511.16842v1.

## Demonstrated

- On GSM8K (90 LLMs by 997 items from HELM), three measurement-theoretic signals (mean tetrachoric correlation, Mokken item scalability, item-total correlation) and their Gaussian Rank Mean rank the 88 items that GSM8K-Platinum marks invalid well ahead of two baselines, prediction variance and Fleiss' kappa (Figure 1 left, page 6; read from the plot: sensitivity about 0.6 at 100 to 150 inspected items and about 0.8 at 300, baselines near the diagonal).
- Precision@50 on GSM8K rises from about 0.21 to 0.26 at the smallest LLM pool to about 0.62 to 0.66 at 90 LLMs (Figure 2(a), page 7, plot reading).
- Assumption behind the signals: the sum score is sufficient for ability, which makes the Rasch model the data-generating model (Theorem 1, page 4); under it every valid item has non-negative inter-item and positive item-total correlation.
- The labels are a narrow criterion (ambiguous questions and wrong answer keys only), which the authors call "a biased subset of all invalid questions" (page 6).

## Reproducible here

- The full statistical path on the released GSM8K matrix runs on one CPU in about 10 seconds (receipt `results/receipts/baseline-run2.json.gz`, 9.991 s wall time including start-up). Scoring needs no labels.
- On a development slice of 205 of 997 items (22 invalid), the Figure 1 (left) ordering holds: at 15% of the slice inspected, each signal and the Gaussian Rank Mean finds 12 of 22 invalid items (0.545), against 3 of 22 (0.136) for prediction variance and 2 of 22 (0.091) for Fleiss' kappa. Details in BASELINE_FIDELITY.md.
- Not reproducible here: the expert review behind Figure 1 (right) and the LLM-judge results of Section 4.3 (paid API).

## Weakness

- The paper compares the signals with prediction variance and Fleiss' kappa only (pages 5 to 7). Neither is a strong control. Fleiss' kappa is one number for the whole matrix in the released code (`src/metrics.py`), so as a ranking it is file order; on the development slice its AUROC is exactly 0.500. Prediction variance ranks items with proportion correct near 0 or 1 first, which mixes very easy and very hard items; its development-slice AUROC is 0.427, below chance.
- Item difficulty (proportion of LLMs answering correctly) is not used as a control in the pages read, yet a wrong answer key makes an item look hard. Table 2 (page 14) itself lists difficulty sensitivity as a known critique: item scalability is "sensitive to difficulty distribution", and item-total correlation is capped when the proportion correct moves away from 0.50 (Henrysson, 1963). On the development slice, proportion correct alone reaches AUROC 0.700 against 0.804 for the Gaussian Rank Mean. How much of the signals' gain over the paper's baselines comes from difficulty is therefore open.
- The released scalability code averages the pairwise Zij matrix (`Zij.mean(0)`), not the item-level Zi defined on page 4. On the development slice the two give the same sensitivity at all three budgets.

## Prior work

- Vendrow et al. (2025), the source of GSM8K-Platinum: the paper uses their detection method, prediction variance, as a baseline. Whether a difficulty-only ranking was compared there was not checked in this stage.
- Classical item analysis (Hambleton et al., 1991, cited on page 3) already combines difficulty and discrimination to flag misfitting items, so a difficulty control is a standard idea, not a new one. What is open is the measured size of the signals' advantage over it on these labels.
- No later work was searched (quick depth).

## Outcomes

- Useful: the Gaussian Rank Mean beats proportion correct on held-out items by a margin whose 95% interval excludes zero, and a difficulty-residualized version still separates invalid from valid items. This would show the signals carry information beyond item difficulty.
- Tie: the 90% interval of the AUROC difference lies inside plus or minus 0.07. This would mean the reported gain over the paper's baselines is largely a difficulty effect on GSM8K-Platinum labels.
- Failure of the idea: proportion correct beats the Gaussian Rank Mean (95% interval below zero). Any other pattern is inconclusive and is reported as such.
