# Target, committed before any rebuild

On the unseen cases, the new twin must:

| | Target | How it is judged |
| --- | --- | --- |
| (a) | Cut the median error by at least half versus the old twin | Median over all scored forecasts. The average is reported beside it, and the new twin must win on both |
| (b) | Beat both the offline rule and "nothing changes" | Lower median **and** lower average error than each |
| (c) | Get the direction right on every case | One wrong direction is a miss |
| (d) | Have the true value inside its range in at least 8 of 10 cases | At least 80% of scored forecasts |

Each is reported as **hit, miss or tie**. A gap smaller than the run-to-run spread is a tie.
It is called a win only if all four hold.

The scoring details are in [RULES.md](RULES.md), also committed before the rebuild.
