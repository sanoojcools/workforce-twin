"""The Bengaluru decision: extra leavers and replacement cost for each draft.

    python -m twin.decision        # writes docs/decision_forecast.json from the saved runs, no API calls

Cost = extra leavers x average yearly pay x replacement cost as a share of pay. All three are uncertain, so the range
is simulated: leavers from the twin's own range, the other two drawn between their cited low and high.
"""
import json, random
from pathlib import Path
from . import rebuilt, sources
from .batch import load_new
from .holdout import learned_all
from .studies import DECISION

OUT = Path(__file__).resolve().parent.parent / "docs" / "decision_forecast.json"
# Yearly pay, Rs lakh. Kept here because sources.py was frozen first; it only turns leavers into rupees.
PAY = {"low": 18.4, "central": 23.5, "high": 36.8, "kind": "published",
       "how": ("Central: median for global technology centres in Bengaluru, 2026 (AIM Research). Low: the same report's "
               "all-India median. High: median total pay reported by Bengaluru software engineers (Levels.fyi, December 2026), "
               "which leans to well-paid firms."),
       "url": "https://analyticsindiamag.com/ai-highlights/global-capability-centers-gccs-salary-trends-in-india-2026",
       "url2": "https://www.levels.fyi/t/software-engineer/locations/greater-bengaluru"}


def cost_crore(leavers, leaver_range, draws=20000):
    """(low, central, high) in Rs crore. The leaver range is drawn as two half-triangles whose middle 80% is the range."""
    rng, r = random.Random("cost"), sources.REPLACEMENT
    lo, hi = leaver_range
    z = 1.2816
    out = []
    for _ in range(draws):
        g = rng.gauss(0, 1) / z
        n = leavers + g * ((hi - leavers) if g > 0 else (leavers - lo))
        out.append(n * rng.triangular(PAY["low"], PAY["high"], PAY["central"]) * rng.triangular(r["low"], r["high"], r["central"]) / 100)
    out.sort()
    return [out[int(q * draws)] for q in (0.1, 0.9)], leavers * PAY["central"] * r["central"] / 100


def main():
    learned, res = learned_all(), {"learned": None, "pay": PAY, "replacement": sources.REPLACEMENT, "base": sources.BASE_RATES["blr_tech_centre"]}
    res["learned"] = learned
    for cid, case in DECISION.items():
        f = rebuilt.forecast(case, load_new(cid), learned)
        for o in f.values():
            rng, mid = cost_crore(o["extra_leavers"], o["extra_range"])
            o["cost_crore"], o["cost_range"] = mid, rng
        res[cid] = f
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    for cid in DECISION:
        for k, o in res[cid].items():
            print(f"{cid} {k:4s} {o['change']:+.1%} ({o['range'][0]:+.0%} to {o['range'][1]:+.0%})  extra {o['extra_leavers']:.0f} "
                  f"({o['extra_range'][0]:.0f} to {o['extra_range'][1]:.0f})  Rs {o['cost_crore']:.1f} cr ({o['cost_range'][0]:.1f} to "
                  f"{o['cost_range'][1]:.1f})  pay {o['pay_equivalent']:+.1f}  no diff {o['no_difference_share']:.0%}  runs {[round(x*100) for x in o['each_run']]} {o['trust']['trust']} {o['trust']['why']}")
    for k in ("D3", "D5"):
        for s, v in res["blr_days"][k]["segments"].items():
            print(k, s, v["people"], f"start {v['start_rate']:.1%} {v['change']:+.0%} extra {v['extra_leavers']:.0f} ({v['extra_range'][0]:.0f} to {v['extra_range'][1]:.0f})")


if __name__ == "__main__":
    main()
