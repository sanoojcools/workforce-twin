> **Done on 23 December 2026.** Every step below was finished the same day. Kept as a record. The outcome is in `RESULTS.md`.

# Picking this up: the live half

**Status, 23 December 2026.** Done: target, audit, scoring rules, sources, rebuilt code, tests. Not done: anything that
needs a live model call, so there are no live forecasts from the new twin. The unseen contexts and outcomes have not
been opened. New API spend so far: $0.

**Why it stopped.** The session's sandbox rejects any request carrying your own API key before it reaches Anthropic.
The key itself could not be tested. Run the rest in Claude Code on this computer, in this folder, where
`.claude/settings.local.json` is loaded automatically. Stay on branch `rebuild-2026-12-23`.

| Step | Do | Rough cost |
| --- | --- | --- |
| 0. Baseline | `python -m twin.batch submit old --cases hybrid_trip rto_sp500 fourday_uk`, then `python -m twin.batch collect` until nothing is pending. Compare with the saved runs and record the drift | $0.60 |
| 3a. New twin on old studies | `python -m twin.batch submit new --cases hybrid_trip rto_sp500 fourday_uk`, collect, then `python -m twin.holdout` | $0.70 each time |
| 3b. Fix or drop | Keep a change only if it lowers held-out error. Change `VERSION` in `rebuilt.py` with every prompt change. Log it in `DECISIONS.md` | |
| 3c. Freeze | Commit. Nothing in `rebuilt.py` or `sources.py` changes after this | |
| 4a. Open the contexts | Only now read `sealed/contexts.json` and write `twin/unseen.py` (format in `prove.py`). Use the starting quit rate a case states, if it states one | |
| 4b. Forecast | Submit `old` for every variant and `new` for every study, collect, then `python -m twin.prove recognise` and `python -m twin.prove forecast` | $4 to $5 |
| 4c. Commit, then unseal | `python -m twin.prove unseal` refuses until the forecasts are committed | |
| 4d. Score | Fill `docs/truth_unseen.json`, then `python -m twin.prove score`. No tuning after this | |
| 5. Decision | `python -m twin.batch submit new --cases blr_days blr_fixes`, collect, write `DECISION_MEMO.md`. Costs use `REPLACEMENT` in `sources.py` | $1 |
| 6 and 7 | The page, README, LinkedIn story and PR | |

Costs are estimates from the saved runs at batch price. Total about $7 of the $12 stop. The code refuses to send a
batch that would pass $12 of new spend or $15 in total.

## Check first
- If step 3a does not beat the simple rule on held-out median **and** average error, do not go to step 4.
- For the memo, average pay is still missing a solid source. A vendor page puts Bengaluru technology pay at about
  Rs 14 lakh a year, which looks low for a product centre.
- Mitigations: commute time has been linked to leaving among US teachers (Santelli & Grissom 2024). No study was found
  that measures shuttles or role exceptions directly, so say "unknown" where the twin is the only evidence.
