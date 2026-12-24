"""The Bengaluru decision: extra leavers and replacement cost for each draft.

    python -m twin.decision        # writes docs/decision_forecast.json from the saved runs, no API calls

Cost = extra leavers x average yearly pay x replacement cost as a share of pay. All three are uncertain, so the range
is simulated: leavers from the twin's own range, the other two drawn between their cited low and high.
"""
import json, math, random
from pathlib import Path
from statistics import median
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
       "hire_fee": "Agency fee in India: 8.33% to 15% of yearly pay plus 18% tax, so about 10% to 18%",
       "hire_fee_url": "https://www.thehirehub.ai/blog/recruitment-agency-fees-india",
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


def regretted(case, runs, learned):
    """Extra leavers among high performers and people in critical roles together."""
    e = tuple(math.exp(learned[k]["mu"]) for k in ("gain", "loss"))
    base, keep, out = sources.BASE_RATES[case["base"]]["rate"][1], (lambda p: p["high"] or p["critical"]), {}
    ready = [(r["people"], rebuilt.make_monotonic(case, r["answers"])[0]) for r in runs]
    for o in rebuilt.options_of(case):
        each = []
        for ps, ans in ready:
            st = rebuilt.start_rates(case, ps, base)
            before = case["employees"] * sum(p["weight"] * s for p, s in zip(ps, st) if keep(p))
            each.append(before * rebuilt.change(ps, st, [a[o["id"]]["pay"] for a in ans], e, keep=keep))
        out[o["id"]] = median(each)
    return out


def planning(o, miss):
    """The forecast give or take the typical miss on the unseen cases. Wider than the twin's own range, which failed."""
    r, per = sources.REPLACEMENT, PAY["central"] * sources.REPLACEMENT["central"] / 100
    lo, hi = o["change"] - miss, o["change"] + miss
    n = o["leavers_before"]
    top = PAY["high"] * r["high"] / 100               # if pay and replacement cost both come in high as well
    return {"cost_if_all_high": n * hi * top, "change": [lo, hi], "extra_leavers": [n * lo, n * hi], "cost_crore": [n * lo * per, n * hi * per]}


def main():
    learned, res = learned_all(), {"learned": None, "pay": PAY, "replacement": sources.REPLACEMENT, "base": sources.BASE_RATES["blr_tech_centre"]}
    res["learned"] = learned
    score = OUT.parent / "score_unseen.json"
    miss = json.loads(score.read_text())["all"]["new"]["median_error"] / 100 if score.exists() else None
    for cid, case in DECISION.items():
        f = rebuilt.forecast(case, load_new(cid), learned)
        for o in f.values():
            rng, mid = cost_crore(o["extra_leavers"], o["extra_range"])
            o["cost_crore"], o["cost_range"] = mid, rng
            if miss is not None:
                o["planning"] = planning(o, miss)
        for k, x in regretted(case, load_new(cid), learned).items():
            f[k]["regretted_extra"] = x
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
