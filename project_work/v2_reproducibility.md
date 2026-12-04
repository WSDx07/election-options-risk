# v2 reproducibility and IV source hash

## IV history: line-ending conversion

The recorded SHA256 for `SPY Options Data/spy_provider_iv30_history_2021_2026.csv` in `Supporting Files/project_source_manifest.json` is `4c8e89c03cd81ee469e8e28198c129c7f254aeafd5fe6470334abc6cc92ba09d`. The checked-in file's raw SHA256 is `ca4e4d4dab2b03982737d9654c6965b4ecf76f32a52765f5022ba4fd50fc5e91`. Converting each LF line ending of the checked-in file to CRLF yields the exact recorded manifest hash. Git commit `33a511e` contains the same LF bytes as the current file. This identifies a byte-level line-ending difference; it does not establish vendor accuracy, publication timing, or the history of every source observation.

The v2 notebook accepts the recorded hash only if either the raw bytes match or the file's bytes match after converting line endings to CRLF. It rejects a mismatch after that conversion and records both the exact-byte and line-ending-aware results in `project_work/results_v2/reproducibility.json`. It also checks that the original 642 overlapping IV rows match. The CSV and manifest were not changed. This normalization accounts for line endings only; it does not discard whitespace, alter data values or bypass a genuine content change.

## Clean pinned-environment execution

The v2 notebook was run from a fresh kernel using **Python 3.12.14** and all direct package versions pinned in `requirements.txt`. The output records versions, input hashes, the specification hash and check results. The clean run passed the notebook's assertions. Comparing the 37 primary forecasts and 37 state-extension forecasts against the prior Python 3.10 run showed maximum absolute numeric differences of approximately `1.94e-16` and `4.44e-16`, respectively; the saved subgroup timing metrics matched exactly at stored precision. No reported rounded conclusions changed.

Example from the project root, using an installed Python 3.12 and `uv`:

```sh
uv venv --python 3.12 /tmp/election-project-v2-verified
uv pip install --python /tmp/election-project-v2-verified/bin/python -r requirements.txt
/tmp/election-project-v2-verified/bin/python -m ipykernel install --prefix /tmp/election-project-v2-verified --name election-v2-verified --display-name 'Election v2 verified Python 3.12'
JUPYTER_PATH=/tmp/election-project-v2-verified/share/jupyter V2_KERNEL_NAME=election-v2-verified /tmp/election-project-v2-verified/bin/python scripts/build_notebook_v2.py
```

The builder regenerates `Final_Project_v2.ipynb` and writes results into `project_work/results_v2/`; review local changes before running it. The commands use Unix-style paths. A normal interactive Jupyter run should select the corresponding Python 3.12 kernel and execute from the repository root. A teammate should independently repeat the run and confirm all files are available to the grader. Package pins do not independently verify exchange-calendar accuracy, state contract rules, source permissions or historical data revisions.
