# Title
Rebuild Workforce Twin: audit, committed target and rules, new forecasting engine (live test pending)

# Body
**Draft. The new twin has not been run live or tested on the unseen cases, so this PR makes no accuracy claim.**

What is here:
- **Target and scoring rules**, committed before any rebuilding (`docs/TARGET.md`, `docs/RULES.md`)
- **Audit** of the old twin from its code, prompts and saved runs (`docs/ATTACK.md`)
- **New engine** (`twin/rebuilt.py`): voices say what a change is worth to them, and a published response rate turns
  that into leaving. It forecasts who leaves, gives a range, and carries a trust / don't trust flag
- **Cited sources** for every outside number (`twin/sources.py`)
- **Hold-one-out test** (`twin/holdout.py`) and half-price batch runs with a spending stop (`twin/batch.py`)
- **Seal guard and scorer** (`twin/prove.py`), written before any outcome was seen. Unsealing refuses to run until the
  forecasts are committed

Still to do: baseline rerun, live hold-one-out test, unseen forecasts, unsealing and scoring, the Bengaluru memo, the
web page, README and LinkedIn story. Steps are in `docs/NEXT_RUN.md`.

The old twin's forecasting code is unchanged. Tests: `python -m unittest tests.test_twin tests.test_rebuilt`
