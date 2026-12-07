# Third-party notices

## Design method

- unslop by Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop at commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Its sign list and passes were used to review the study site; the review is in `website/UNSLOP_REVIEW.md`. No unslop text, code or images are copied into this package. Credit as the license asks: "unslop by Damir Sokolovsky (@heydamir), CC BY 4.0".

## Paper code and data

- Fantastic Bugs code, https://github.com/sangttruong/fantastic-bugs at commit cf7f9a822ba18bf670802685021d470df53832df, MIT License, copyright 2025 the paper's authors. The statistical path is reimplemented in `src/fbsignals.py`; no upstream file is copied into the public package.
- Data: https://huggingface.co/datasets/stair-lab/fantastic-bugs at revision f352dfc90388ed0e67309dd7898bb411469db387, dataset card license MIT. The site shows item ids, ranks and scores derived from the GSM8K response matrix; it shows no question text. GSM8K is listed as MIT in the paper's Table 1. The license of the GSM8K-Platinum labels was not checked.

## Software used to build or test

- pyrelimri 2.2.3, MIT License, used in a test that checks the tetrachoric correlation.
- The Python packages pinned in `environment/requirements.lock.txt` keep their own licenses and are not redistributed.
- Site build, development only: vite 7.3.8 (MIT), typescript 5.9.3 (Apache-2.0), esbuild 0.28.2 (MIT), rollup 4.69.2 (MIT). The built bundle in `website/dist/` carries Vite's small module preload helper (MIT) beside this package's own code.
