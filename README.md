# Is it the bug or the difficulty? A held-out check of benchmark-bug signals on GSM8K

[Study website](https://harsh23kashyap.github.io/gsm8k-bug-signals-vs-difficulty/)

This package reproduces part of Truong et al., "Fantastic Bugs and Where to Find Them in AI Benchmarks" (arXiv 2511.16842v1, NeurIPS 2025 Datasets and Benchmarks Track), and extends it with one registered comparison. The data is the authors' released GSM8K response matrix: 90 HELM LLMs answering 997 items, 88 of them marked invalid by GSM8K-Platinum.

## Question

The paper ranks benchmark items by three measurement signals (tetrachoric correlation, item scalability, item-total correlation) to find invalid items. Invalid items also tend to look hard. How much of the signal is item difficulty alone?

## Finding

On the 792 held-out items (66 invalid), the Gaussian Rank Mean of the three signals reached an AUROC of 0.834. The control, proportion correct with the lowest first, reached 0.799 on the same items. The difference is 0.035, with a 95% interval of -0.016 to 0.089. By the rules registered before the run the result is inconclusive: the 95% interval includes 0, so the target was missed, and the 90% interval (-0.008 to 0.081) reaches past the 0.07 tie margin.

With a label-free cubic fit on logit difficulty removed, the Gaussian Rank Mean still separated invalid from valid items: AUROC 0.622 (95% interval 0.551 to 0.695). This mechanism check is reported on its own rule and is not combined with the primary result.

At 15% of the held-out items inspected (119 of 792), the Gaussian Rank Mean found 40 of 66 invalid items, proportion correct 35 of 66, prediction variance 14 of 66 and Fleiss' kappa 18 of 66.

## What is here

- Reproduced: the Section 4.1 GSM8K sensitivity comparison of Figure 1 (left), on a 205-item development slice (22 invalid) before the seal. Each signal and the Gaussian Rank Mean found 12 of 22 at 15% inspected, against 3 of 22 for prediction variance and 2 of 22 for Fleiss' kappa.
- Extended and measured: the held-out comparison against proportion correct and the difficulty-residual check above, with the protocol sealed in `PROTOCOL.md` before the held-out labels were read.
- Application: a static site with a review bench. A visitor opens one of the 13 held-out invalid items that the two rankings split, compares rankings and exports a review slip that `website/tools/check_export.py` checks.

## How to run

From this folder. CPU only; uv and network access are needed once.

1. Environment and data: follow `environment/README.md` (hashed lockfile, then the 1,658,726-byte response matrix and one parquet file from the dataset at revision f352dfc).
2. Tests: `env -i HOME=$HOME PATH=/usr/bin:/bin environment/.venv/bin/python -m pytest -q tests`
3. Validator on the saved outputs: `environment/.venv/bin/python validate/validate_extension.py` (prints `"passed": true`, 78 checks, 9 of 9 corruptions rejected).
4. Rerun comparison: `environment/.venv/bin/python -B validate/compare_rerun.py` compares `results/extension/` with `results/rerun/extension/`. The commands of the recorded rerun are in `results/rerun.json`.
5. Site: in `website/`, `npm ci`, `npm run build`, `npm run check`, then `npm run preview` (binds 127.0.0.1). `SITE_BASE` sets the base path and defaults to relative paths.
6. Export check: `python3 website/tools/check_export.py qa/exports/review-slip-10b2571763643503.json`

## Evidence labels

- Baseline on the development slice: actual local execution.
- Protocol, code and lockfiles: locally frozen (`results/freeze.json`).
- Held-out comparison: actual local execution (6.633 s in one CPU process).
- Validator: separately implemented local validation, 78 of 78 checks, 9 of 9 planted corruptions rejected.
- Rerun: clean rerun, 86 of 86 result fields matched and the item-level output file byte identical.
- Site: locally QA checked, 40 of 40 checks. Hosting: awaiting deployment.
- Figure 2(a) (Precision@50 against LLM pool size): unrun.

## Limits

- GSM8K-Platinum labels mark only ambiguous questions and wrong answer keys, a narrow and biased subset of invalid items (paper, page 6). Both defects tend to make an item look hard, which favors a difficulty control.
- One benchmark and 66 held-out invalid items. The design could detect a difference of 0.088 with 80% power, so a true difference the size of the observed 0.035 had much less power to show.
- The released tetrachoric values for GSM8K are all empty (NaN), so the released-value check could not run; the estimator was checked against pyrelimri 2.2.3 instead.
- The item is the unit of analysis; the 90 LLMs answer every item and no clustering is modeled.
- Unrun: Figure 2(a); a released-value replay on a benchmark with non-empty values; the license of the GSM8K-Platinum labels; whether Vendrow et al. (2025) report a difficulty-only ranking.

## Licenses and credits

Our code is MIT (`LICENSE`). The paper's code (MIT) and data (MIT dataset card) belong to their authors; see `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`. The site design was reviewed with unslop by Damir Sokolovsky (@heydamir), CC BY 4.0.

Harsh Kashyap wrote and ran this study with the help of an AI coding assistant. Every number comes from the commands and records in this folder. It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
