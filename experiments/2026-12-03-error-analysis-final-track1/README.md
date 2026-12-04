# Error analysis: reproducibility and human judgments

This run applies the category families in issue #25 to the saved final predictions. The exact closed word lists in `src/dico_nli/errors.py` were written on 3 December 2026 after final predictions existed. Their timing is a deviation from the planned pre-registration, not evidence that those exact rules were fixed in advance. `config.json` records the data commit, source run, seed, code hash, and execution command. `findings.md` gives denominators, results and limitations.

To rerun, use the pinned dataset in `datasets/dico-nli.json`, run `uv sync`, and ensure the Jupyter `python3` kernel uses this checkout's virtual environment. For example, `uv run python -m ipykernel install --prefix .venv --name python3` registers a kernel inside the project's virtual environment. Then run `PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/04_error_analysis.ipynb`. The notebook refuses to overwrite judge files containing any judgments or reasons.

## Independent ambiguity judgments

- Ahmad accepted the ratings in `tables/ambiguity_sample_ahmad_completed.csv`, prepared with AI assistance as recorded in the project disclosure. Shaheer works independently in `tables/ambiguity_sample_shaheer.csv`, which has the same 40 instances and gold labels without model predictions or Ahmad's answers. Shaheer should complete his file before looking at Ahmad's completed file.
- For each row, Shaheer enters `clearly right`, `arguable`, or `likely wrong` in his judgment column and a short explanation in the reason column, without viewing Ahmad's completed file.
- Keep instance IDs unchanged. After both judgments are complete, use the helper below to align the files by instance ID and calculate the 3 by 3 matrix, raw agreement, linearly weighted kappa, and the percentile bootstrap interval over items. The helper rejects incomplete or mismatched files; it reports the number of non-degenerate bootstrap draws.

```python
from dico_nli.errors import agreement_from_files
from pprint import pprint

result = agreement_from_files(
    'experiments/2026-12-03-error-analysis-final-track1/tables/ambiguity_sample_ahmad_completed.csv',
    'experiments/2026-12-03-error-analysis-final-track1/tables/ambiguity_sample_shaheer.csv',
)
pprint(result)
```

Matrix order is `clearly right`, `arguable`, `likely wrong`. The sample contains 40 instances from 34 source pairs; the planned item-level bootstrap does not account for the dependence of reversed twins. Ahmad has accepted his ratings; Shaheer's ratings and agreement values remain pending. Do not rerun the analysis over completed judgment files without first preserving those files separately.
