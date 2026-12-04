# Error analysis: reproducibility and human judgments

This run applies the category families in issue #25 to the saved final predictions. The exact closed word lists in `src/dico_nli/errors.py` were written on 3 December 2026 after final predictions existed. Their timing is a deviation from the planned pre-registration, not evidence that those exact rules were fixed in advance. `config.json` records the data commit, source run, seed, code hash, and execution command. `findings.md` gives denominators, results and limitations.

To rerun, use the pinned dataset in `datasets/dico-nli.json`, run `uv sync`, and ensure the Jupyter `python3` kernel uses this checkout's virtual environment. For example, `uv run python -m ipykernel install --prefix .venv --name python3` registers a kernel inside the project's virtual environment. Then run `PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/04_error_analysis.ipynb`. The notebook refuses to overwrite judge files containing any judgments or reasons.

## Independent ambiguity judgments

- **First set.** Ahmad accepted the ratings in `tables/ambiguity_sample_ahmad_completed.csv`, prepared with AI assistance as recorded in the project disclosure.
- **Second set.** Shaheer, the planned second judge, was unwell and `tables/ambiguity_sample_shaheer.csv` stays blank. On 4 December 2026 the second set was drafted instead by an AI model (Claude) in `tables/ambiguity_sample_claude.csv`, and Fawwad reviewed the 40 ratings and accepted them. The model saw the two phrases and the gold label of each of the 40 instances and did not open Ahmad's completed file. It had seen the proposed system's prediction for two of the sampled pairs (*is lying* / *laying* and *Nigeria lawmaker* / *Nigerian MP*) while running the demo.
- **Both sets were prepared with AI assistance and accepted by an author** (Ahmad for the first, Fawwad for the second). They are not two independent human annotations, and the paper reads the agreement as descriptive only.
- **Agreement.** `tables/ambiguity_agreement.json` holds the output of the call below: the 3 by 3 table (order `clearly right`, `arguable`, `likely wrong`; rows are the first set), raw agreement 0.725, linearly weighted kappa 0.534 and the percentile bootstrap interval over items, 0.273 to 0.749. The sample contains 40 instances from 34 source pairs, and the item-level bootstrap does not account for the dependence of reversed twins.

```python
from dico_nli.errors import agreement_from_files

result = agreement_from_files(
    'experiments/2026-12-03-error-analysis-final-track1/tables/ambiguity_sample_ahmad_completed.csv',
    'experiments/2026-12-03-error-analysis-final-track1/tables/ambiguity_sample_claude.csv',
    second_judge='claude',
)
```

Do not rerun the analysis over completed judgment files without first preserving those files separately.
