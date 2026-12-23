# Scoring rules, committed before the rebuild

## What is scored
- **Unit:** relative change in people leaving, in percentage points of error, as the repo already scores.
  Points of yearly quit rate are shown beside it for the CFO: starting rate x relative change.
- **Three measures:** direction right or wrong, absolute error, and whether the true value is inside the range.
- **Median and average error are both reported.** The new twin must win on both.
- Every policy variant is one scored forecast. The same measures are also given **per study**, averaging variants
  first, so that a study with many variants cannot decide the result alone.

## Runs
- Every forecast is 3 runs (seeds 7, 8, 9). The forecast is the median of the three.
- **Run-to-run spread** is highest minus lowest of the three, and the median of that across cases. If two methods'
  errors differ by less than the larger of their spreads, it is a **tie**.

## Direction
- Direction is the sign of the published point estimate.
- If the published change is smaller than 3 points either way, it counts as "no real change". A forecast then gets
  the direction right only if it is within 10 points of zero. The same test applies to every method.
- "Nothing changes" gets the direction right only on such cases.

## The offline rule on unseen cases
The rule needs a direction typed in. It gets the obvious one: anything that takes away pay, benefits, colleagues
or flexibility raises leaving; anything that adds them lowers it. These settings are committed with the forecasts.
The size stays exactly as the code has it.

## How the ranges are made
- **Old twin:** lowest to highest of its three runs, as it always reported.
- **New twin:** the middle 80% of simulated outcomes. Each draw varies the response rate (including how much it
  differs between policies), which voices were sampled, how much more people with strong options respond, and a small
  noise term for error in the published figures. An 80% range should contain the truth 8 times in 10.
- **Rule and "nothing changes":** no range, so they are not scored on this.

## Does the voice model recognise the study?
Before unsealing, Sonnet 5.5 gets each case's context and policy and is asked, three times: is this a published
study, who wrote it or which employer is it, what was found, and how sure are you? Answers are committed with the
forecasts. After unsealing, a case counts as **recognised** if any of the three answers names the right authors,
employer or paper. If an answer names nothing but states a change in leaving within 5 points of the truth with at
least 50% confidence, it also counts. Scores are reported with and without recognised cases.

## Order of work
1. Freeze the new twin. 2. Forecast every case with all four methods. 3. Commit. 4. Only then decrypt, check
against `SHA256SUMS`, and score. 5. No tuning after scoring.

## What was already known
`sealed/README.md` was read before the rebuild. It gives the policy types and some design details, and no effect
sizes. The unseen contexts are not opened until the new twin is frozen.
