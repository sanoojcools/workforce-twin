# Workforce Twin

**Forecasts how many people quit after a workplace policy change, and says plainly how wrong it has been.**

> **Want to guess first?** Open `web/index.html` before reading on. The next section contains scores.

**Links:** [The full story](https://sanoojcools.github.io/writing/workforce-twin/) · [Guess who quits (live page)](https://sanoojcools.github.io/guess-who-quits/)

## Does it work? Not well enough yet

A one-line rule beat the first version. It was audited, rebuilt, and tested on 11 forecasts from 6 published studies it had
never seen. Forecasts were committed before the outcomes were unlocked.

| | Typical miss (median) | Average miss | Direction right | Truth inside its range |
| --- | --- | --- | --- | --- |
| New twin | 32 | 57 | 7 of 11 | 1 of 11 |
| Old twin | 49 | 65 | 7 of 11 | 0 of 11 |
| One-line rule | **22** | **53** | 7 of 11 | no range |
| "Nothing changes" | 44 | 56 | 0 of 11 | no range |

*Points of relative change in leaving. Lower is better.*

**It missed all four targets set beforehand.** It misses by less than the old twin, and it does not beat the rule. Details, checks and
reasons: [docs/RESULTS.md](docs/RESULTS.md).

## What it does

1. **People.** 48 synthetic employees per run, in equal numbers across high performers, critical roles and strong outside
   options, then weighted to the real mix.
2. **Voices.** Claude Sonnet 5.5 plays each person and says what the change is *worth* to them, as a percentage of pay. They
   are never asked whether they would quit. How they feel is recorded and never enters the forecast.
3. **Conversion.** A published response rate turns worth into leaving. It is updated by three old studies, with gains and losses learned
   separately.
4. **Starting rates** come from cited public data, never from the model ([twin/sources.py](twin/sources.py)).
5. **Output.** Median of three runs, a range, who leaves, and a trust flag. The flag says "don't trust the number" for every case
   until the twin passes an unseen test.

Several drafts can be compared together. A harsher draft can never forecast fewer leavers. That is built in, so it is not evidence that
the order is right.

## How it was tested

| Step | Where |
| --- | --- |
| Target and scoring rules, committed before the rebuild | [TARGET](docs/TARGET.md), [RULES](docs/RULES.md) |
| What was wrong with the old twin | [ATTACK](docs/ATTACK.md) |
| Every design choice, what was rejected, held-out results | [DECISIONS](docs/DECISIONS.md) |
| Unseen cases set up before unlocking | [UNSEEN_SETUP](docs/UNSEEN_SETUP.md) |
| Forecasts, recognition check, scores | [forecasts](docs/forecasts_unseen.json), [recognition](docs/recognition.json), [scores](docs/score_unseen.json) |
| One real decision: office days in Bengaluru | [DECISION_MEMO](docs/DECISION_MEMO.md) |

## Limits

- **Use it for** listing what each group stands to lose, and choosing what to pilot. **Do not use it for** budgets, pay cuts,
  layoffs, fully remote work, or deciding who is a flight risk.
- The response to losses was learned from one office mandate. It does not carry over to pay cuts or layoffs.
- It assumes more flexibility never raises leaving. One study found the opposite for fully remote staff.
- It failed its one real test on *who* leaves.
- Six studies are few. One gives 5 of the 11 forecasts and compares groups rather than testing a change.
- Whoever rebuilt it had read a note listing the types of policy in the test, though no results.
- The model named the right employer in one case. Results with and without that case are reported, and the verdicts are the same.
- The unseen set is now used up. Another rebuild needs new studies.
- The workforce is synthetic. A real deployment should use grouped HR data, never individual records.

## Run it

Python 3.10+. No packages are needed except `anthropic` for the old live path. Live calls need `HR_APPS_ANTHROPIC_KEY` or `ANTHROPIC_API_KEY`.

```bash
python -m unittest tests.test_twin tests.test_rebuilt   # no key
python -m twin.holdout          # three old studies, one held out at a time, from saved runs
python -m twin.prove score      # rescore the unseen cases from committed forecasts
python -m twin.decision         # Bengaluru numbers from saved runs
python -m web.build_page        # rebuild web/index.html
python -m twin.batch submit new --cases blr_days   # live, half price; then: python -m twin.batch collect
python -m twin.usage            # spend
```

Costs and the spending cap: [COSTS.md](COSTS.md). The first version's own results: [runs/scoreboard.md](runs/scoreboard.md). Its human check:
[validation/results.md](validation/results.md). Its explainer page, `web/explainer.html`, is kept as a record and says so at the top.
