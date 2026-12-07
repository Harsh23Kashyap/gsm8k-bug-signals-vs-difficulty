# Study site

A static site for this study: the question, the paper's GSM8K result, our held-out comparison against proportion correct, and a review bench where a visitor opens one of the 13 held-out invalid items the two rankings split, compares rankings and exports a review slip.

- `build/project_data.py` writes `public/data.json` from validated results only (`results/extension/eval_items.csv`, `results/extension/extension.json`, `claims.json`) and stops if a validation failed or an input hash changed.
- `build/check_projection.py` compares every projected field in `dist/data.json` back to those files.
- `tools/check_export.py` checks an exported review slip against `data.json`, `claims.json` and the item-level output.
- `UI-SPEC.md` is the design written before the markup; `palette.json` and `design-entry.json` hold the declared colors and the registry entry; `UNSLOP_REVIEW.md` records the design review.

Build and check, from this folder: `npm ci`, `npm run build`, `npm run check`. Preview: `npm run preview` (binds 127.0.0.1). QA, from this folder: `cd ../../../toolkit/qa && node qa.mjs <path to the package folder>`. Check an export, from the package folder: `python3 website/tools/check_export.py <slip.json>`. The base path comes from `SITE_BASE` at build time and defaults to relative paths.
