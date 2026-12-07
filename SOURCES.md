# Sources

All checked or downloaded on 2026-12-02.

## Chosen paper

- Truong, Tu, Hardy, Reuel, Tang, Burapacheep, Perera, Uwakwe, Domingue, Haber, Koyejo. "Fantastic Bugs and Where to Find Them in AI Benchmarks". NeurIPS 2025, Datasets and Benchmarks Track. arXiv 2511.16842v1, https://arxiv.org/abs/2511.16842v1, PDF https://arxiv.org/pdf/2511.16842v1, sha256 ce47855e80880a034152c7511e39798637ad744bfd244d0e6f0ced6ed1cf8e8f, 31 pages. Used for: method, evaluation, limitations and the reported numbers of the reproduced result (Section 4.1, Figures 1 and 2, Table 1).

## Code and data

- Code: https://github.com/sangttruong/fantastic-bugs, commit cf7f9a822ba18bf670802685021d470df53832df (2026-01-21), MIT License. Used for: the statistical analysis path (`src/config.py`, `src/metrics.py`, `src/analyze.py`, `scripts/run_analysis.py`, the precision and sensitivity functions in `scripts/generate_figures.py`). A shallow clone is kept in `private/repos/` for reading only.
- Data: https://huggingface.co/datasets/stair-lab/fantastic-bugs, revision f352dfc90388ed0e67309dd7898bb411469db387 (last modified 2026-01-20), dataset card license MIT. Used for: the file list and sizes; the GSM8K response matrix `raw/lite_gsm_results_enhanced.pkl` (1,658,726 bytes) is the planned input. Not downloaded in this stage.
- pyrelimri 2.2.3 on PyPI, https://pypi.org/project/pyrelimri/, MIT License. Used for: the license check of the tetrachoric correlation dependency.
- GSM8K: listed as MIT in the paper's Table 1. GSM8K-Platinum labels (Vendrow et al., 2025, cited by the paper) are bundled in the response matrix; their license was not checked.

## Candidates not chosen

- Kapoor, Truong, Haber, Ruiz-Primo, Domingue. "Prediction of Item Difficulty for Reading Comprehension Items by Creation of Annotated Item Repository". arXiv 2502.20663 (v2), https://arxiv.org/abs/2502.20663, CC BY-NC-ND 4.0. Used for: authorship, data description and the gate check (no released code or annotated data found).
- Kauvar, Doyle, Zhou, Haber. "Curious Replay for Model-based Adaptation". ICML 2023, arXiv 2306.15934v1, https://arxiv.org/abs/2306.15934v1, PDF sha256 a0b4dfdfcd0f3cfe697f0dcd3c8007b0d00aad98671f02af554916072ed2b418. Code https://github.com/AutonomousAgentsLab/curiousreplay (main branch), MIT License. Used for: authorship, affiliations and the compute statement in Appendix D.2.

## Professor pages

- Stanford Profiles, https://profiles.stanford.edu/nicholas-haber. Used for: title and appointment.
- Stanford Graduate School of Education faculty page, https://ed.stanford.edu/faculty/nhaber. Used for: title and email.
- Autonomous Agents Lab, https://autonomousagents.stanford.edu and https://autonomousagents.stanford.edu/contact/. Used for: lab affiliation and contact instructions.
- arXiv API, https://export.arxiv.org/api/query. Used for: titles, author lists and abstracts of the three candidates.
