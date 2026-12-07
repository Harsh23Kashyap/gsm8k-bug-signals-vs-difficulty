# validate

- `validate_extension.py`: recomputes the held-out results from `results/extension/eval_items.csv`, the raw input and the label-free baseline scores, without importing `src/` or the runners. `--write <path>` saves a new record (it refuses to overwrite). The recorded run is `results/extension-validation.json`: 78 of 78 checks, 9 of 9 planted corruptions rejected.
- `compare_rerun.py`: compares `results/extension/` with `results/rerun/extension/` field by field; the recorded result is `results/rerun.json` (86 of 86 fields matched).
