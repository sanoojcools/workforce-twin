# Design choices

What was chosen, what was rejected, and why. "Tested" means tested by holding out one old study at a time.
**No choice below has been tested with live voices yet**, so each one is a candidate, not a proven improvement.

| # | Chosen | Rejected | Why |
| --- | --- | --- | --- |
| 1 | Voices say what a change is worth, as a % of pay | Voices give their own odds of quitting | The odds doubled even for people who said they would stay. Worth is something a person can judge about their own week |
| 2 | A published response rate turns worth into leaving (about 2: a job that feels 5% worse loses about 10% more people a year) | A shrink factor on the old odds | The old studies would need factors of 0.98, 0.15 and 1.16. No single factor fits, so it would only fit the study it was tuned on |
| 3 | The published rate is updated by the training studies, and its spread never falls below a floor | Trusting three studies fully, or ignoring them | Three studies disagree widely. The spread has to survive into the range |
| 4 | One response rate for perks and takeaways | A separate rate for takeaways | There is one takeaway among the old studies, so a separate rate could never be tested by holding it out |
| 5 | Feeling and quote are collected and shown, and never enter the forecast | Using feeling as an input | Keeps "unhappy" apart from "leaving". A test enforces it |
| 6 | Starting rates come from public data, each with a low, central and high value | The voices' guesses | Every headcount and rupee depends on it |
| 7 | 8 equal groups: high performer, critical role, strong options | The old 24 groups by gender, level, commute and caring | Same number of voices, spent on the question a CHRO asks. The old traits are still drawn at random from the case's mix |
| 8 | High performers start less likely to leave (global research), except in India | One global assumption | Zinnov's 2026 data for India's centres shows the opposite. The local figure wins |
| 9 | People with strong options respond 1x to 2x as much as others, drawn evenly | A single number | No usable public size was found. It is an assumption, so it widens the segment ranges |
| 10 | All drafts of a policy are shown to the same person together | Separate runs per draft | A comparison between drafts then reflects the drafts, not different people |
| 11 | If a person values a harsher draft more, the two answers are averaged, and the fix is counted | Leaving the contradiction in | Guarantees a harsher draft never forecasts fewer leavers. The count shows how often it was forced |
| 12 | The range is the middle 80% of simulated outcomes | Lowest to highest of three runs | The old range contained the truth 0 times in 3 |
| 13 | The trust flag follows fixed rules | Asking the model how sure it is | Models sound sure when they are wrong |
| 14 | Batch calls at half price, no Opus briefing | Live calls | The briefing never touched the forecast |
| 15 | No individual pay-cut or layoff study is used as an input | Using the best-known ones to set the response | They could be among the unseen cases. Only broad averages are used |
| 16 | Unsealing refuses to run until the forecasts are committed | Relying on discipline | The order of work is then checkable |
| 17 | Today's arrangement in Bengaluru is two chosen office days a week | Asking | The brief does not say. **Assumption, and it matters: from five days today, neither draft would cost anything** |

## The one test that cost nothing, and what it says

`python -m twin.holdout --proxy` replaces the voices with outside figures for what each change is worth (5% of pay
for two to three home days, from a 27-country survey; 17% for a 32-hour week on full pay). This tests decisions 2 and 3
on their own.

| Held-out result on the 3 old studies | Median error | Average error | Truth inside range |
| --- | --- | --- | --- |
| Published response, updated by the other studies | 20.2 | 18.1 | 2 of 3 |
| Published response only | 24.0 | 19.4 | 1 of 3 |
| Old studies only | 16.5 | 15.4 | 1 of 3 |
| Simple rule | 12.3 | 17.0 | no range |
| Old twin (not held out) | 7.7 | 28.5 | 0 of 3 |

**Read plainly: without voices, this design does not yet beat the simple rule on both measures.** It fixes the 77-point
blowout on the office mandate, and it under-predicts how much people value the perks. The studies imply response
rates of 8.4 and 5.4 for the perks and 2.7 for the takeaway. The live voices have to close that gap by pricing each
person's week better than a flat 5%. If they do not, the design has failed its own test and should change before the
unseen cases are opened.
