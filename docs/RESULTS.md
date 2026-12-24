# Results on the unseen cases

> **Contains scores.** If you want to guess first, open `web/index.html` instead.

**The new twin did not win. All four targets are misses.** It is better than the old twin, and it does not beat a
one-line rule. Forecasts were committed at `2883cd0`, before the outcomes were opened. Nothing was tuned afterwards.

## The four targets

| | Target | Result | Verdict |
| --- | --- | --- | --- |
| (a) | Cut the median error by at least half versus the old twin | 49 to 32 points: cut by about a third | **Miss** |
| (b) | Beat the simple rule and "nothing changes", on median and average | Rule: loses on both. "Nothing changes": wins on median, loses on average by 1 point | **Miss** |
| (c) | Direction right on every case | 7 of 11, the same as the old twin and the rule | **Miss** |
| (d) | Truth inside the range at least 8 times in 10 | 1 of 11 | **Miss** |

## Scores (error in points of relative change in leaving, 11 forecasts, 6 studies)

| | Median error | Average error | Direction right | Inside range |
| --- | --- | --- | --- | --- |
| New twin | 32.0 | 56.6 | 7 of 11 | 1 of 11 |
| Old twin | 49.5 | 65.3 | 7 of 11 | 0 of 11 |
| Simple rule | **22.1** | **53.3** | 7 of 11 | no range |
| "Nothing changes" | 44.2 | 55.5 | 0 of 11 | no range |

**Without the recognised case** (S5: the voice model named the right employer). Ten forecasts, same four verdicts:
new 31.0 median and 53.2 average, old 46.7 and 56.9, rule 21.0 and 48.3, nothing 43.8 and 53.4.

**Counting each study once** (averaging its variants first): medians are 51.2 new, 51.5 old, 53.0 rule and 52.4 nothing.
Averages are 49.7, 66.7, 51.4 and 51.2. The new twin is lowest on both, by margins too small to mean anything.

## Case by case (change in leaving)

| Case | What really happened | New twin (range) | Old twin | Rule | Yearly-style view: points on the starting rate |
| --- | --- | --- | --- | --- | --- |
| S1 Harder commission targets | +97% | +27% (+11 to +59) | +53% | +24% | 3.0% to 5.9% every two weeks |
| S2 Lower commissions | -17%, not clearly different from zero | +15% (+4 to +34) | +37% | +24% | 3.6% to 3.0% a week |
| S3 Smaller future pensions | +12% | +11% (+2 to +26) | +61% | +24% | 20.0% to 22.4% over four years |
| S4a Small layoffs, those who stay | +33% | +3% (-4 to +12) | +48% | +24% | 24.0% to 31.9% over three years |
| S4b Large layoffs, those who stay | +44% | +9% (0 to +23) | +94% | +24% | 24.0% to 34.6% over three years |
| S5 Return to office, US technology | -77%, not clearly different from zero | +13% (+3 to +29) | +72% | +26% | 1.55% to 0.35% a month, see below |
| S6b One home day | -43% | -15% (-27 to -5) | -15% | -26% | 15.0% to 8.5% a month |
| S6c Two home days | -48% | -26% (-42 to -13) | -26% | -26% | 15.0% to 7.8% a month |
| S6d Three home days | -14% | -32% (-51 to -17) | -29% | -26% | 15.0% to 12.9% a month |
| S6e Four home days | +58% | -35% (-54 to -19) | -34% | -26% | 15.0% to 23.7% a month |
| S6f Five home days | +168% | -35% (-54 to -20) | -32% | -26% | 15.0% to 40.2% a month |

**About S5.** The paper's own estimate is -1.2 points on 1.55% a month, and that is what the committed rule scores. The same
table shows the raw rates barely moving, and the authors read it as "no large change in volumes". If the raw figures are
used instead (about -1%), the new twin's error falls to 29.9 median and 49.7 average, the rule's average falls to 46.4, and
**all four verdicts stay misses**. Dropping S5, or dropping S6 (a comparison between groups, not an experiment), does not
change any verdict either.

## Who leaves
- **S2 is the real test, and the twin failed it.** It forecast almost the same rise for high performers (+17%) as for others
  (+15%). In the study, average leaving did not rise, and leaving among the best performers rose sharply.
- So the segment figures in the Bengaluru memo are unproven.

## The trust flag failed too
Six forecasts were marked "trust" (S5 and all of S6). Three of the six had the wrong direction. Of the five marked
"don't trust", four had the right direction. The flag now says "don't trust the number" for everything until the twin passes
a test like this one. That change only adds caution. No forecast was altered.

## What improved
- Wild overstatement of takeaways is gone. The old twin was 50 points too high on pensions and on large layoffs, and the
  new one is within a point on pensions.
- On the old studies, held out one at a time, it narrowly beat the rule. That did not carry over to new cases.

## Why it missed (a reading after the fact, not tested)
1. **Not every loss works the same way.** The response to losses was learned from one office mandate. People reacted far
   more strongly to a cut in commission, and to seeing colleagues laid off, than to that.
2. **Voices price a week, not a signal.** They valued surviving a layoff at -2% to -7% of pay. Real survivors read it as news
   about their own future.
3. **More home days are not always better.** The twin assumes a softer policy never raises leaving, as the brief asked. In
   S6 leaving was lowest at one to two home days and highest for fully remote staff. Those groups may differ in other ways.
4. **The ranges cover the wrong doubt.** They vary the response around what three studies taught. The unseen cases sat
   outside that.

## What it cost
See `python -m twin.usage`. New spend was about $6.20 of the $12 allowed.
