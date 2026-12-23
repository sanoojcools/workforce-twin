# What was wrong with the old twin

An audit from the code, the prompts and the 13 saved runs of the shipped version (Sonnet 5.5 voices, say-do
prompt). Written before any change. Error is in percentage points of relative change in leaving.

## Old twin against the two dumb alternatives

| Study | Published | Old twin (range of 3) | Old twin error | Rule error | "Nothing changes" error |
| --- | --- | --- | --- | --- | --- |
| Hybrid work, travel-tech | -33% | -34% (-35 to -34) | 0.8 | 6.5 | 33.0 |
| Office mandate, US | +14% | +91% (+89 to +94) | 77.1 | 12.3 | 14.0 |
| Four-day week, UK | -57% | -49% (-50 to -48) | 7.7 | 32.1 | 57.0 |
| **Average error** | | | **28.5** | **17.0** | **34.7** |
| **Median error** | | | **7.7** | **12.3** | **33.0** |

The rule beats the old twin on average error and loses on median error. One study causes the whole loss.
On that study even "nothing changes" beats the twin by a wide margin.

## Problems, ranked by how much each hurts the forecast

### 1. Being unhappy is counted as leaving (costs up to 77 points on one study)
Each voice is asked for its own odds of leaving, and that number is used as the forecast. People are poor judges
of their own future quitting. On the office mandate, 124 of 144 voices say in words that they will grumble, comply
or stay put (a keyword count). The odds those same voices give still double, from 9.8% to 19.8%. Only 15% of the stated extra leaving showed up in the
published result. For the two perks, 98% and 116% did.
**Labour economist:** nothing in the model links the size of the loss to the size of the response.
**Fix:** ask voices what the change is worth to them, not whether they would quit. Convert worth to leaving with
a published rate.

### 2. Nobody is allowed to shrug (feeds problem 1)
624 of 624 voices moved their odds, all in the expected direction. The prompt says "many shrug", then asks for two
numbers side by side, which invites a difference. In the four-day-week runs no voice moved by less than a third.
**Fix:** ask what really changes in this person's week first, and say that zero is a normal answer.

### 3. The range shows repetition, not doubt (0 of 3 true values inside)
Three runs land within 5 points of each other, and the miss is up to 77 points. The model repeats itself reliably.
**CFO:** a range that has never contained the answer is worse than no range.
**Fix:** build the range from what is really uncertain: how strongly people respond, and how that varies by policy.

### 4. Starting quit rates are guesses (does not move the % change, corrupts every headcount and rupee)
The voices guess their own starting odds, using only six to ten different values per case. No source is given.
**Fix:** cited public rates for country and industry, in code, with their own range.

### 5. It cannot say who leaves
Performance is a random label. Critical roles and outside options do not exist.
**CHRO:** losing 50 people I can replace is a different problem from losing 50 I cannot.
**Fix:** make high performer, critical role and outside options part of the design, with equal voices in each group.

### 6. Tested on one takeaway, and failed it
Two of the three studies are perks. The unseen set is mostly takeaways, so expect the old twin to do worse there.
**Fix:** none available without new data. State it, and let it widen the range and lower the trust flag.

### 7. Time windows are mixed
Six-month trials are scored against a 12-month forecast. A relative change softens this but does not remove it.
**Fix:** none that three studies can support. Disclosed.

## The rule is weak too

Its direction is typed in by hand for each case, so it gets no credit for direction. It cannot tell a big change
from a small one: five office days and three office days in Bengaluru both get +28%.
