# Substance

## What an expert learns

On 792 held-out GSM8K items with GSM8K-Platinum labels (66 invalid), proportion correct alone reaches an AUROC of 0.799 against 0.834 for the paper's Gaussian Rank Mean (difference 0.035, 95% interval -0.016 to 0.089), so a plain difficulty ranking closes most of the AUROC gap between the Gaussian Rank Mean and prediction variance (0.495), one of the paper's two baselines, while a difficulty-removed residual still carries some signal (AUROC 0.622, 95% interval 0.551 to 0.695).

## Strongest objection

The GSM8K-Platinum labels mark only ambiguous questions and wrong answer keys, and both defects tend to make an item look hard, so this label set favors a difficulty control. A benchmark whose invalid items include defects that do not lower accuracy could give a different comparison; that case is untested here. The test also rests on 66 invalid items in one benchmark: the design was planned to detect a difference of 0.088 with 80% power, and the observed 0.035 is well under it, so "inconclusive" here does not mean "no difference".

## Auditor verdict

Accept (auditor, 2026-12-02, quick depth). All 16 claims trace to their evidence, the validator and the clean rerun back the held-out numbers, and the primary is reported as inconclusive, not as a gain. It is not thin: the sealed held-out test against a difficulty control, with a mechanism check, answers one specific question about the paper. Figure 2(a) and the GSM8K-Platinum license are still unrun (AUDIT.md).
