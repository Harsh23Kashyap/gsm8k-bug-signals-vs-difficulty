# Data and licenses

## Data used

- Dataset: https://huggingface.co/datasets/stair-lab/fantastic-bugs at revision f352dfc90388ed0e67309dd7898bb411469db387. Dataset card license: MIT.
- File used for every run: `raw/lite_gsm_results_enhanced.pkl`, 1,658,726 bytes, sha256 e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94. It holds 90 HELM LLMs by 997 GSM8K items (binary correctness) and the GSM8K-Platinum labels (88 items invalid). It is kept in the shared download cache, not in this package; `environment/README.md` has the download and hash commands.
- `environment/README.md` also downloads `data/gsm-00000-of-00001.parquet` from the same revision.
- The whole dataset repository is not needed and must not be downloaded: `raw/long.pkl` alone is 40,211,137,182 bytes.

## Licenses of what we used

- GSM8K: MIT, as listed in the paper's Table 1.
- GSM8K-Platinum labels (Vendrow et al., 2025): license not checked (unrun).
- The paper's code, https://github.com/sangttruong/fantastic-bugs at commit cf7f9a822ba18bf670802685021d470df53832df: MIT. No upstream file is copied here; the statistical path is reimplemented in `src/fbsignals.py`.
- The paper PDF is read from arXiv and is not redistributed.

## What this package publishes

- Our code, tests, validators and site source: MIT (`LICENSE`).
- `results/` and `website/public/data.json` hold values derived from the MIT dataset: item ids (hashes of the question text), labels, scores, ranks and summary statistics. No GSM8K question text is published.
- Third-party credits: `THIRD_PARTY_NOTICES.md`.
