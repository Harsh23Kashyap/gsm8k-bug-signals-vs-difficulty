# scripts

- `run_baseline.py`: the development-slice baseline (205 items). Writes to `results/baseline/` by default; use `--out` for a new folder.
- `run_extension.py`: the sealed held-out run (792 items). It checks the seal and the input sha256 before scoring and writes its run record exclusively, so a rerun needs `--package` pointing at a fresh copy of the sealed files (see the rerun step in `codex-tasks.json`).

Both are sealed with `PROTOCOL.md`.
