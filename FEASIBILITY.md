# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop (arm64, macOS).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Direct pins from `environment/requirements.lock.txt` (42 packages with sha256 hashes): numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, statsmodels 0.15.0, pyrelimri 2.2.3 (MIT), pyarrow 26.0.1, pytest 9.2.0. pyrelimri pulls nilearn, nibabel, scikit-learn, seaborn and matplotlib; our code imports only its `tetrachoric_correlation` module, and only in a test.
- No torch, flash-attn or vllm: the LLM-judge path of the upstream code is out of scope.

## Install commands used

```
cd environment
export UV_CACHE_DIR=<research root>/cache/uv
uv pip compile --python 3.12 --generate-hashes requirements.in -o requirements.lock.txt
uv venv --python 3.12 .venv
uv pip sync --python .venv/bin/python requirements.lock.txt
```

The environment is 483 MB in `environment/.venv` (left out of manifests).

## Inputs

All from https://huggingface.co/datasets/stair-lab/fantastic-bugs at revision f352dfc90388ed0e67309dd7898bb411469db387, stored under the shared `cache/datasets/stair-lab-fantastic-bugs-f352dfc/`:

- `raw/lite_gsm_results_enhanced.pkl`, 1,658,726 bytes, sha256 e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94.
- `data/gsm-00000-of-00001.parquet`, 14,708 bytes, sha256 23af6c8930a85ed7bc4e671e6251061fa854be28999417c2e81430b7132fb617.
- `README.md` (dataset card, MIT), 5,067 bytes, sha256 da19eb12dd8b271650a7aec80fe225f90a173f64f4dc3ac173be1c616355c5d2.

Code read, not copied: https://github.com/sangttruong/fantastic-bugs at cf7f9a822ba18bf670802685021d470df53832df (MIT). `src/fbsignals.py` reimplements the statistical path.

## Preflight

- Pickle safety: the opcode listing showed imports from numpy, pandas and builtins.slice only. The loader uses an allow-list unpickler that refuses any other class, tested with a pickle of `os.getcwd`. Runs use an environment with only HOME and PATH set.
- Data: 90 LLMs by 997 items, values 0 and 1 only, no missing rows, no zero-variance items, 88 items labeled invalid.
- Tests: `tests/test_fbsignals.py`, 11 passed in 3.82 s (last run before the seal) (tetrachoric equals pyrelimri on random pairs, Fleiss' kappa equals statsmodels, split rule, metric arithmetic, unpickler refusal, the verdict rules and McNemar counts on synthetic input, and the extension runner refusing a missing seal, a changed seal and an existing output directory).
- Runtime: one full scoring, the development-slice evaluation and 2 bootstraps of 2,000 resamples took 9.991 s wall time (receipt `results/receipts/baseline-run2.json.gz`). The sealed run does 6 such bootstraps on a cohort about 4 times larger; it is expected to take under 2 minutes (estimate, unrun).
- Disk: under 500 MB for the package, almost all of it the virtual environment.
