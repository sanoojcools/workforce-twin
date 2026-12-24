"""Hold out one old study at a time: learn the response rate from the other two, forecast the third.

    python -m twin.holdout            # needs collected runs of the new twin on the three old studies
    python -m twin.holdout --proxy    # no voices: uses published values of the change instead (see DECISIONS.md)

A design choice stays only if it lowers held-out error. The variants below are the choices being tested.
"""
import argparse, json, math
from statistics import mean, median
from . import rebuilt, sources
from .engine import run
from .llm import make_clients
from .studies import OLD

# What each change is worth, from outside the voice model. Hybrid and office mandate: 27-country survey, 5% of pay
# for two to three home days. Four-day week: same pay for 32 hours instead of 37.5.
PROXY_PAY = {"hybrid_trip": 5.0, "rto_sp500": -5.0, "fourday_uk": (37.5 / 32 - 1) * 100}


def runs_for(cid, proxy):
    if not proxy:
        from .batch import load_new
        return load_new(cid)
    out = []
    for s in rebuilt.SEEDS:
        ps = rebuilt.people(OLD[cid], s)
        out.append({"seed": s, "people": ps, "answers": [{"A": {"pay": PROXY_PAY[cid], "feeling": 0}} for _ in ps]})
    return out


def halve_losses(runs):
    """Stated losses count about double (Brown et al. 2024, average loss aversion 1.96). Tested, not used."""
    return [{**r, "answers": [{"A": {**a["A"], "pay": a["A"]["pay"] / (1.96 if a["A"]["pay"] < 0 else 1)}} for a in r["answers"]]}
            for r in runs]


def implied(cid, runs):
    case, xs = OLD[cid], []
    base = sources.BASE_RATES[case["base"]]["rate"][1]
    for r in runs:
        starts = rebuilt.start_rates(case, r["people"], base)
        xs.append(rebuilt.implied_response(r["people"], starts, [a["A"]["pay"] for a in r["answers"]],
                                           case["published"]["relative_change"]))
    xs = [x for x in xs if x]
    return median(xs) if xs else None


def learned_for(train, imp, variant):
    if variant == "published response only":
        return rebuilt.learn_response([])
    if variant == "old studies only":
        logs = [math.log(imp[c]) for c in train if imp[c]]
        return {"mu": mean(logs), "sd": max(rebuilt.MIN_BETWEEN_SD, abs(logs[0] - logs[-1]) / math.sqrt(2)), "n": len(logs)}
    return rebuilt.learn_response([imp[c] for c in train])


def sign_of(runs):
    """Does the change make the job better (+1) or worse (-1), according to the voices. Never the published result."""
    return 1 if median(sum(p["weight"] * a["A"]["pay"] for p, a in zip(r["people"], r["answers"])) for r in runs) >= 0 else -1


CHOSEN = "gains and losses learned apart"


def learned_all():
    """What the frozen twin uses: every old study, gains and losses apart."""
    runs = {c: runs_for(c, False) for c in OLD}
    return rebuilt.learn_by_direction([(sign_of(runs[c]), implied(c, runs[c])) for c in OLD])


VARIANTS = (CHOSEN, "gains and losses apart, losses halved", "published response, updated by the other studies", "published response only", "old studies only")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", action="store_true")
    a = ap.parse_args(argv)
    runs = {c: runs_for(c, a.proxy) for c in OLD}
    imp = {c: implied(c, runs[c]) for c in OLD}
    truth = {c: OLD[c]["published"]["relative_change"] for c in OLD}
    print("response rate each study implies on its own:", {c: round(x, 1) if x else None for c, x in imp.items()})
    table = {}
    for v in VARIANTS:
        table[v] = {}
        for held in OLD:
            train, use = [c for c in OLD if c != held], runs
            if v in VARIANTS[:2]:
                use = {c: halve_losses(r) for c, r in runs.items()} if v == VARIANTS[1] else runs
                learned = rebuilt.learn_by_direction([(sign_of(use[c]), implied(c, use[c])) for c in train])
            else:
                learned = learned_for(train, imp, v)
            f = rebuilt.forecast(OLD[held], use[held], learned)["A"]
            table[v][held] = {"forecast": f["change"], "range": f["range"], "truth": truth[held],
                              "error": abs(f["change"] - truth[held]) * 100,
                              "inside": f["range"][0] <= truth[held] <= f["range"][1],
                              "direction": f["change"] * truth[held] > 0}
    off = make_clients(offline=True)
    table["simple rule"] = {c: {"forecast": (x := run(c, off)["forecast"]["relative_change"]), "truth": truth[c],
                                "error": abs(x - truth[c]) * 100} for c in OLD}
    table["nothing changes"] = {c: {"forecast": 0.0, "truth": truth[c], "error": abs(truth[c]) * 100} for c in OLD}
    for v, rows in table.items():
        e = [r["error"] for r in rows.values()]
        print(f"\n{v}: median error {median(e):.1f}, average {mean(e):.1f}"
              + (f", inside the range {sum(r['inside'] for r in rows.values())}/3" if "inside" in next(iter(rows.values())) else ""))
        for c, r in rows.items():
            rg = f" ({r['range'][0]:+.0%} to {r['range'][1]:+.0%})" if "range" in r else ""
            print(f"  {c:12s} forecast {r['forecast']:+.0%}{rg}  published {r['truth']:+.0%}  error {r['error']:.1f}")
    return {"implied": imp, "table": table}


if __name__ == "__main__":
    main()
