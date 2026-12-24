# Workforce Twin — Sealed Evaluation Set

## Purpose
This folder holds the sealed out-of-sample evaluation set for Workforce Twin. It is constructed outside the `sanoojcools/workforce-twin` repository so the forecasting run cannot inspect ground-truth outcomes before committing its forecasts.

## Files
- `contexts.json` — Anonymised case contexts and policy changes (6 studies: S1–S6), with policy variants listed separately where applicable. Contains no study names, authors, employer names, or outcomes.
- `sealed_outcomes.json.gpg` — AES-256 symmetrically encrypted ground-truth outcomes (decrypted only *after* all forecasts are committed, using `SEAL_KEY`).
- `sealed_outcomes.json` — Plaintext ground truth (restricted `chmod 400`; never placed in the repo).
- `SEAL_KEY.txt` — Random passphrase for `sealed_outcomes.json.gpg` (restricted `chmod 400`; never committed or printed).
- `SHA256SUMS` — SHA-256 checksums for `sealed_outcomes.json`, `contexts.json`, and `sealed_outcomes.json.gpg`.

## Method
1. Every study was verified directly against its original working paper or published PDF stored under `src/`.
2. Numbers (baseline rates, treatment effects, units, time windows, and standard errors/placebo ranges) were pulled directly from the primary regression or flow-rate tables.
3. Contexts were anonymised to industry, country, organization size, workforce type, era, baseline quit/separation rate, and policy change so the twin can be evaluated without leaking study identity.
4. Each study carries a fame / LLM-training-data recognition rating (`high`, `medium`, `low`) so evaluation scores can be reported both overall and excluding recognised cases.

## Coverage by Policy Type
- **Pay cuts (2):** S1, S2
- **Benefit cuts (1):** S3
- **Layoff survivors (1, with 2 scale variants):** S4 (small vs. large downsizing)
- **Return to office / hybrid frequency (2, with 6 schedule variants in S6):** S5, S6

## Exclusions
- **Trevor & Nyberg (2008)** — Excluded per study protocol.
- **The 3 in-repo backtest studies** (used for development/tuning in `twin/cases.py`):
  1. Bloom, Han & Liang (2024) — Trip.com hybrid WFH RCT (*Nature*).
  2. Ding, Jin, Ma, Xing & Yang (2024) — S&P 500 tech/finance RTO mandates (SSRN 5031481).
  3. Autonomy & 4 Day Week Global (2023) — UK four-day week pilot.
- **Overlapping federal-RTO paper** — Excluded due to overlap / lack of an accessible verified original PDF (`src/fed.pdf` and `src/fedabs.html` returned a publisher block page rather than the paper).

## Caveats and Known Gaps
- **S6 observational caveat:** S6 is an *observational* cross-sectional dose-response study (propensity-score weighted OLS across observed remote-work frequencies), not a randomized trial or mandated policy shock. Selection into remote schedules may remain despite weighting, and its baseline monthly turnover reflects a high-churn sector/period. It is included specifically to test multi-level schedule comparison (0–5 remote days/week) and should be interpreted with this caveat.
- **RTO causal gap:** Clean, publicly verifiable causal studies of *mandatory* RTO policies with explicit aggregate voluntary-quit rates (outside the excluded Ding et al. 2024 S&P 500 study) remain scarce. S5 provides a causal synthetic-control RTO study whose headline finding is about *leaver composition* rather than aggregate volume, while S6 is observational. Adding one more causal RTO study (e.g., equity-analyst RTO mandates, if the original PDF can be verified) would strengthen the RTO slice.
- **Sample size:** With 6 studies total, evaluation should report direction, error magnitude, range coverage, monotonicity across variants (S4, S6), and recognition-adjusted splits rather than relying on a single aggregate average.
