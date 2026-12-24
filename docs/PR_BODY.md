# Title
Rebuild Workforce Twin, test it on unseen cases, and use it on one decision

# Body
**Draft, not for merging yet. No scores here, so you can guess first: open `web/index.html`.** The README, `docs/RESULTS.md`, `docs/DECISION_MEMO.md` and `docs/LINKEDIN.md` all contain results.

What is in it:
- **Target and scoring rules**, committed before the rebuild
- **Audit** of the old twin, and a baseline rerun that reproduces its saved results
- **New engine**: voices say what a change is worth, and a published response rate turns that into leaving. Every design choice, including the ones dropped, is in `docs/DECISIONS.md`
- **Unseen test**: all forecasts were committed (`2883cd0`) before the outcomes were unlocked, the hashes matched, and nothing was tuned afterwards
- **Bengaluru decision memo**: five office days against three, with a recommendation, ranges, costs, who leaves, and three ways to soften it
- **Web page**: guess first, then the decision, then what still fails
- **LinkedIn story** in `docs/LINKEDIN.md`

Worth checking in review:
- `docs/UNSEEN_SETUP.md`: how ambiguous targets were fixed before unlocking
- The memo assumes about two office days a week today, on days people choose
- `docs/truth_unseen.json` puts the unlocked answers in the repo, so this test set cannot be reused

Tests: `python -m unittest tests.test_twin tests.test_rebuilt`

🤖 Generated with [Claude Code](https://claude.com/claude-code)
