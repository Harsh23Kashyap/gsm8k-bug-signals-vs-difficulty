# Ideas

Quick depth: two candidates, no literature search.

## Candidates

1. Difficulty control. Rank items by proportion of LLMs answering correctly (lowest first) and compare it with the Gaussian Rank Mean on held-out GSM8K items. Cost: one matrix analysis, about 10 seconds of CPU. Mechanism: a wrong answer key makes an item look hard, and Table 2 (page 14) lists difficulty sensitivity as a critique of two of the three signals.
2. Scalability definition. Compare the released `Zij.mean(0)` with the item-level Zi of page 4 on the same held-out items. Cost: the same run. On the development slice the two already give identical sensitivity at 10%, 15% and 30% (11, 12 and 16 of 22), so this candidate is unlikely to separate outcomes; it is kept as a secondary measure.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Vendrow et al. (2025), the GSM8K-Platinum work cited by the paper, whose prediction-variance method is the paper's baseline; whether it reports a difficulty-only ranking was not checked. Within the paper, Table 2 (page 14) names the difficulty confound as a known critique, and the pages read (1 to 7, 10, and Table 2 on page 14) contain no proportion-correct control.

## Chosen hypothesis

Candidate 1. Hypothesis: on GSM8K items held out from all development work, the Gaussian Rank Mean ranks GSM8K-Platinum invalid items above valid ones more often than proportion correct does, because invalid items show weaker covariance with ability than their difficulty predicts (weak models match a wrong key, or answer an ambiguous item at random), which is the Rasch-model mechanism of Corollaries 1 and 2.

Outcomes that can be told apart (primary endpoint: AUROC of the Gaussian Rank Mean minus AUROC of proportion correct, evaluation cohort only):

- Supported: 95% interval above 0, and the mechanism check (AUROC of the Gaussian Rank Mean after removing a label-free fit on difficulty) has a 95% interval above 0.5.
- Difficulty explains the gain: 90% interval inside plus or minus 0.07.
- Difficulty is better: 95% interval below 0.
- Anything else: inconclusive. If the primary is supported but the mechanism check is not, the gain is reported without the mechanism claim.

The full rules are in PROTOCOL.md.
