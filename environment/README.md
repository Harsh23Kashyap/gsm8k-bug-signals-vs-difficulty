# Environment

CPU only. Needs uv and network access once, for the wheels and the data file.

1. From this directory, create the environment from the hashed lockfile:

   ```
   uv venv --python 3.12 .venv
   uv pip sync --python .venv/bin/python requirements.lock.txt
   ```

2. Fetch the input into the shared cache, two levels above the package (`../../cache` from the package root):

   ```
   D=../../cache/datasets/stair-lab-fantastic-bugs-f352dfc
   B=https://huggingface.co/datasets/stair-lab/fantastic-bugs/resolve/f352dfc90388ed0e67309dd7898bb411469db387
   mkdir -p $D/raw $D/data
   curl -L -o $D/raw/lite_gsm_results_enhanced.pkl $B/raw/lite_gsm_results_enhanced.pkl
   curl -L -o $D/data/gsm-00000-of-00001.parquet $B/data/gsm-00000-of-00001.parquet
   shasum -a 256 $D/raw/lite_gsm_results_enhanced.pkl
   ```

   The pickle must hash to e1d2251b43f7b94a8709fde750e34469408d6e3c750001cdd9e5cbcf62984c94. Do not download the whole dataset repository: `raw/long.pkl` alone is 40,211,137,182 bytes.

3. Run the tests from the package root with no credentials in the environment:

   ```
   env -i HOME=$HOME PATH=/usr/bin:/bin environment/.venv/bin/python -m pytest -q tests
   ```

`requirements.in` lists the direct dependencies; `requirements.lock.txt` was produced from it with `uv pip compile --python 3.12 --generate-hashes`.
