"""The rebuilt twin.

Old twin: ask people whether they would quit, and believe them.
New twin: ask people what a change is WORTH to them, then turn worth into leaving with a published response rate.

    voice  -> pay_equivalent_pct   "this feels like a 6% pay cut"            (the voice model's only number)
           -> feeling, quote       what they would say; reported, never used in the forecast
    code   -> chance of leaving    starting rate (public data) x (1 + pay_equivalent) ^ -response

No model output is ever read as a probability of quitting. Standard library only.
"""
import math, random
from statistics import NormalDist, median
from . import sources
from .population import AGE, NAMES, ROLES, TENURE

VERSION = "r1"                  # prompt and people. Change it with every prompt change; it also seeds who is drawn
ENGINE = "e2"                   # worth-to-leaving conversion: e1 one response rate, e2 gains and losses learned apart
SEEDS = (7, 8, 9)
PER_STRATUM = 6                 # 8 groups x 6 = 48 voices, the same as the old twin
SHARES = {"high": 0.20, "critical": 0.15, "options": 0.30}   # assumption unless the case overrides it
PAY_CLAMP = 60.0
NOISE_SD = 0.06                 # error in published effects, on the log scale (judgement)
MIN_BETWEEN_SD = 0.40           # response rates differ between policies at least this much (log scale, judgement)
DRAWS = 2000
RANGE = (0.10, 0.90)

SYSTEM = """You are standing in for one specific employee who has just heard about a possible change at work.
Think as this person, in their real week. You are not an HR analyst.

Work in this order:
1. What actually changes. Compare your ordinary week today with your ordinary week under the change. If you already
   live this way, would hardly notice, or it applies to other people, then little or nothing changes for you.
2. What it is worth. Give the permanent percentage change in your own take-home pay that would leave you exactly as
   well off, or as badly off, as this change does. Negative means it is like a pay cut. Positive means it is like a
   raise. 0 means no real difference, and it is a normal answer. Test it: offered that pay change instead, you would
   genuinely not mind which of the two you got. Count time, money, sleep, family, workload, job security and how you
   are treated. Do not add anything for being annoyed today if it will have faded in a month.
3. What you would say to a close colleague. This can be much stronger or weaker than 2.

Do not say whether you would quit. That is not your question to answer.
If several options are listed, judge each one against today, on the same scale.

Reply with only JSON:
{"options": [{"id": "<option id>", "what_changes": "<under 12 words>", "pay_equivalent_pct": <number>,
  "feeling": <-2 very negative .. 2 very positive>, "quote": "<1 sentence, your own voice>"}]}"""


# ---------------------------------------------------------------- people

def strata(case):
    s = {**SHARES, **case.get("shares", {})}
    out = []
    for h in (1, 0):
        for c in (1, 0):
            for o in (1, 0):
                w = (s["high"] if h else 1 - s["high"]) * (s["critical"] if c else 1 - s["critical"]) \
                    * (s["options"] if o else 1 - s["options"])
                out.append({"high": h, "critical": c, "options": o, "share": w})
    return out


def _pick(rng, weights):
    keys = list(weights)
    return rng.choices(keys, [weights[k] for k in keys])[0]


def people(case, seed):
    """48 people: equal numbers in each of the 8 who-leaves groups, everything else drawn from the case's mix."""
    pop, rng = case["population"], random.Random(f"{VERSION}-{seed}-{case['title']}")
    roles, out = case.get("roles", ROLES), []
    for g in strata(case):
        for i in range(PER_STRATUM):
            sex = "F" if rng.random() < pop["F"] else "M"
            level = _pick(rng, pop["level"])
            far, care = rng.random() < pop["long_commute"], rng.random() < pop["caregiver"][level]
            team = _pick(rng, case["teams"]) if case.get("teams") else None
            pool = case["team_roles"][team][level] if team else roles[level]
            out.append({
                **{k: g[k] for k in ("high", "critical", "options")}, "weight": g["share"] / PER_STRATUM,
                "sex": sex, "level": level, "long_commute": far, "caregiver": care, "team": team,
                "name": rng.choice(NAMES[pop["names"]][sex]), "age": rng.randint(*AGE[level]),
                "role": rng.choice(pool), "tenure": rng.randint(*TENURE[level]),
                "commute_min": rng.randint(55, 100) if far else rng.randint(10, 35),
                "home": rng.choice(["two young children", "a toddler", "an elderly parent who lives with them",
                                    "a child in primary school"] if care else
                                   ["lives alone", "lives with a partner, no children", "no caring duties"])})
    return out


def options_of(case):
    """[{id, text, harsh}] - `harsh` orders drafts of one policy (higher = takes more away). Optional."""
    return case.get("options") or [{"id": "A", "text": case["policy"]}]


def prompt(case, p):
    perf = "one of the top performers in the team" if p["high"] else "a solid performer, about average for the team"
    crit = "very few people here could do your job, and it would take months to replace you" if p["critical"] \
        else "several colleagues could cover your job"
    opts = "recruiters contact you most weeks and similar jobs are easy to find" if p["options"] \
        else "few openings match your skills right now"
    lines = "\n".join(f"Option {o['id']}: {o['text']}" for o in options_of(case))
    return (f"Your company: {case['context']}\n\n"
            f"You: {p['name']}, {p['age']}, {'woman' if p['sex'] == 'F' else 'man'}, {p['role']} ({p['level']} level), "
            f"{p['tenure']} years here, {perf}. {crit[0].upper() + crit[1:]}. Outside: {opts}. "
            f"Commute if you go in: about {p['commute_min']} minutes each way. At home: {p['home']}.\n\n"
            f"Today: {case['status_quo']}\n\nPossible change, compared with today:\n{lines}\n\nReply with only the JSON.")


# ---------------------------------------------------------------- reading the answers

def _num(x, lo, hi):
    x = float(x)
    if not math.isfinite(x):
        raise ValueError("not a number")
    return max(lo, min(hi, x))


def read_answer(case, reply):
    """Validated answers by option id. Raises ValueError if any option is missing, so the voice is asked again."""
    got = {str(o.get("id", "")).replace("Option", "").strip(): o for o in reply.get("options", [])}
    out = {}
    for o in options_of(case):
        if o["id"] not in got:
            raise ValueError(f"option {o['id']} missing")
        r = got[o["id"]]
        try:
            out[o["id"]] = {"pay": _num(r["pay_equivalent_pct"], -PAY_CLAMP, PAY_CLAMP), "feeling": _num(r["feeling"], -2, 2),
                            "quote": str(r.get("quote", ""))[:300], "what_changes": str(r.get("what_changes", ""))[:120]}
        except (KeyError, TypeError) as e:
            raise ValueError(f"option {o['id']} unreadable") from e
    return out


def make_monotonic(case, answers):
    """A harsher draft may not be worth more to the same person. Violations are averaged away, and counted."""
    opts = [o for o in options_of(case) if "harsh" in o]
    levels = sorted({o["harsh"] for o in opts})
    broken = 0
    if len(levels) < 2:
        return answers, broken
    for a in answers:
        rows = []
        for lv in levels:
            ids = [o["id"] for o in opts if o["harsh"] == lv]
            rows.append([sum(a[i]["pay"] for i in ids) / len(ids), 1, [lv]])
        blocks = []
        for row in rows:                                   # pool adjacent violators, pay must not rise with harshness
            blocks.append(row)
            while len(blocks) > 1 and blocks[-1][0] > blocks[-2][0] + 1e-9:
                v, n, l = blocks.pop(); u, m, k = blocks.pop()
                blocks.append([(v * n + u * m) / (n + m), n + m, k + l])
                broken += 1
        fitted = {lv: b[0] for b in blocks for lv in b[2]}
        for o in opts:
            a[o["id"]]["pay_raw"], a[o["id"]]["pay"] = a[o["id"]]["pay"], fitted[o["harsh"]]
    return answers, broken


# ---------------------------------------------------------------- from worth to leaving

def start_rates(case, ps, base):
    """Yearly starting quit rate for each person. The average over the workforce is exactly `base`."""
    s, nd = {**SHARES, **case.get("shares", {})}, NormalDist()
    ratio = case.get("high_performer_ratio")               # a direct local figure beats the global correlation

    def tilt(rho, share, member):
        cut = nd.pdf(nd.inv_cdf(1 - share))
        z = cut / share if member else -cut / (1 - share)  # average standing of this group on the trait
        return nd.cdf((nd.inv_cdf(base) + rho * z) / math.sqrt(1 - rho * rho)) / base
    raw = []
    for p in ps:
        m = tilt(sources.WHO["alternatives_rho"], s["options"], p["options"])
        m *= (ratio if p["high"] else 1.0) if ratio else tilt(sources.WHO["performance_rho"], s["high"], p["high"])
        raw.append(base * m)
    k = base * sum(p["weight"] for p in ps) / sum(p["weight"] * r for p, r in zip(ps, raw))
    return [min(0.9, r * k) for r in raw]


def leave_with_policy(start, pay, response):
    """Yearly chance of leaving once the job feels `pay` percent better or worse."""
    hazard = -math.log(1 - start)
    return 1 - math.exp(-hazard * (1 + pay / 100) ** -response)


def _responses(ps, response, k, options_share, pays=None):
    """response: one rate, or (rate when the job gets better, rate when it gets worse)."""
    scale = 1 / (options_share * k + 1 - options_share)         # average response over the workforce stays `response`
    rate = (lambda i: response[0 if pays[i] >= 0 else 1]) if isinstance(response, tuple) else (lambda i: response)
    return [rate(i) * scale * (k if p["options"] else 1) for i, p in enumerate(ps)]


def change(ps, starts, pays, response, k=1.5, options_share=0.3, idx=None, keep=None):
    """Relative change in people leaving, for everyone or for the people `keep` selects."""
    rs, before, after = _responses(ps, response, k, options_share, pays), 0.0, 0.0
    for i in idx if idx is not None else range(len(ps)):
        if keep and not keep(ps[i]):
            continue
        w = ps[i]["weight"]
        before += w * starts[i]
        after += w * leave_with_policy(starts[i], pays[i], rs[i])
    return after / before - 1 if before else None


def implied_response(ps, starts, pays, published, options_share=0.3):
    """The response rate that would have made this old study come out right. None if no positive rate can."""
    lo, hi = 0.05, 30.0
    f = lambda e: change(ps, starts, pays, e, options_share=options_share) - published
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
    return math.sqrt(lo * hi)


def learn_response(implied):
    """Published response rate, updated by what the training studies imply. Returns log mean and log spread
    for a NEW policy: the spread keeps the differences between policies, so three studies cannot make it look sure."""
    mu0, sd0 = math.log(sources.RESPONSE["median"]), sources.RESPONSE["log_sd"]
    xs = [math.log(x) for x in implied if x]
    if not xs:
        return {"mu": mu0, "sd": math.hypot(sd0, MIN_BETWEEN_SD), "n": 0}
    m = sum(xs) / len(xs)
    var = sum((x - m) ** 2 for x in xs) / (len(xs) - 1) if len(xs) > 1 else 0.0
    tau2 = max(MIN_BETWEEN_SD ** 2, var)
    prec = 1 / sd0 ** 2 + len(xs) / tau2
    mu = (mu0 / sd0 ** 2 + sum(xs) / tau2) / prec
    return {"mu": mu, "sd": math.sqrt(1 / prec + tau2), "n": len(xs)}


def learn_by_direction(implied):
    """implied: [(better_or_worse sign, response rate)]. Gains learn only from gains and losses only from losses.
    Both start from the same published rate, so a direction with no old study falls back to it."""
    return {name: learn_response([x for sign, x in implied if sign == want]) for name, want in (("gain", 1), ("loss", -1))}


SEGMENTS = {
    "High performers": lambda p: p["high"], "Everyone else (performance)": lambda p: not p["high"],
    "Critical roles": lambda p: p["critical"], "Other roles": lambda p: not p["critical"],
    "Strong outside options": lambda p: p["options"], "Weak outside options": lambda p: not p["options"],
}


def _q(xs, q):
    xs = sorted(xs)
    pos = q * (len(xs) - 1)
    i = int(pos)
    return xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * (pos - i)


def forecast(case, runs, learned, recognised=None, draws=DRAWS):
    """runs: [{seed, people, answers}]. Returns, for each option: forecast, range, segments, feeling and trust flag."""
    low, mid, high = sources.BASE_RATES[case["base"]]["rate"]
    n = case.get("employees", 5000)
    both = learned if "gain" in learned else {"gain": learned, "loss": learned}
    rates = lambda z: tuple(math.exp(both[k]["mu"] + z * both[k]["sd"]) for k in ("gain", "loss"))
    e_mid = rates(0)
    opt_share = {**SHARES, **case.get("shares", {})}["options"]
    ready = []
    for r in runs:
        ans, broken = make_monotonic(case, [dict((k, dict(v)) for k, v in a.items()) for a in r["answers"]])
        ready.append({"ps": r["people"], "ans": ans, "broken": broken, "starts": start_rates(case, r["people"], mid)})
    segs = dict(SEGMENTS)
    for t in case.get("teams", {}):
        segs[t] = lambda p, t=t: p["team"] == t
    out = {}
    # the same draws are used for every option, so two drafts differ only because the drafts differ
    rng, sims = random.Random(f"range-{case['title']}"), []
    for _ in range(draws):
        r = rng.choice(ready)
        sims.append((r, rates(rng.gauss(0, 1)), rng.uniform(*sources.OPTIONS_RESPONSE["range"]),
                     rng.gauss(0, NOISE_SD), rng.triangular(low, high, mid), [rng.randrange(len(r["ps"])) for _ in r["ps"]]))
    for o in options_of(case):
        oid = o["id"]
        pays = [[a[oid]["pay"] for a in r["ans"]] for r in ready]
        by_id = {id(r): p for r, p in zip(ready, pays)}
        each = [change(r["ps"], r["starts"], p, e_mid, options_share=opt_share) for r, p in zip(ready, pays)]
        rel, extra = [], []
        for r, e, k, noise, base, idx in sims:
            x = (1 + change(r["ps"], r["starts"], by_id[id(r)], e, k, opt_share, idx)) * math.exp(noise) - 1
            rel.append(x); extra.append(n * base * x)
        point = median(each)
        seg = {}
        for name, keep in segs.items():
            each_s = [change(r["ps"], r["starts"], p, e_mid, options_share=opt_share, keep=keep) for r, p in zip(ready, pays)]
            each_s = [x for x in each_s if x is not None]
            if not each_s:
                continue
            sim_s = [change(r["ps"], r["starts"], by_id[id(r)], e, k, opt_share, idx, keep) for r, e, k, _, _, idx in sims[::4]]
            sim_s = [x for x in sim_s if x is not None]
            share = sum(p["weight"] for p in ready[0]["ps"] if keep(p)) if name not in case.get("teams", {}) else case["teams"][name]
            st = median(sum(p["weight"] * s for p, s in zip(r["ps"], r["starts"]) if keep(p)) /
                        max(1e-9, sum(p["weight"] for p in r["ps"] if keep(p))) for r in ready)
            seg[name] = {"people": round(n * share), "start_rate": st, "change": median(each_s),
                         "range": [_q(sim_s, RANGE[0]), _q(sim_s, RANGE[1])],
                         "extra_leavers": n * share * st * median(each_s),
                         "extra_range": [n * share * st * _q(sim_s, q) for q in RANGE]}
        res = {"change": point, "each_run": each, "range": [_q(rel, RANGE[0]), _q(rel, RANGE[1])],
               "start_rate": mid, "quit_rate_points": mid * point * 100, "leavers_before": n * mid,
               "extra_leavers": n * mid * point, "extra_range": [_q(extra, RANGE[0]), _q(extra, RANGE[1])],
               "pay_equivalent": median(sum(p["weight"] * x for p, x in zip(r["ps"], pp)) for r, pp in zip(ready, pays)),
               "feeling": median(sum(p["weight"] * a[oid]["feeling"] for p, a in zip(r["ps"], r["ans"])) for r in ready),
               "no_difference_share": median(sum(p["weight"] for p, x in zip(r["ps"], pp) if abs(x) < 0.5) for r, pp in zip(ready, pays)),
               "order_fixes": sum(r["broken"] for r in ready), "segments": seg}
        res["trust"] = trust(case, res, recognised)
        out[oid] = res
    return out


TESTED = {"office_days": "one randomised trial and one US study of office mandates", "hours": "one UK pilot with no control group"}


# Added after the unseen test (docs/RESULTS.md). It can only make the flag more cautious; no forecast changed.
# Six unseen forecasts passed the rules below and were marked "trust". Three of the six had the wrong direction.
PASSED_UNSEEN_TEST = False


def trust(case, res, recognised=None):
    """A plain flag, set by fixed rules rather than by the model."""
    why, (lo, hi) = [], res["range"]
    if not PASSED_UNSEEN_TEST:
        why.append("the twin missed its targets on cases it had never seen, so the size and the range are not reliable")
    fam = case.get("family")
    if fam not in TESTED:
        why.append("this kind of policy was never checked against a real outcome while the twin was built")
    if lo < 0 < hi:
        why.append("the range includes no change at all, so even the direction is unsure")
    if (1 + hi) / (1 + lo) > 2:
        why.append("the high end is more than double the low end")
    if sources.BASE_RATES[case["base"]]["kind"] == "assumption" or case.get("base_is_a_stretch"):
        why.append("the starting quit rate comes from a different kind of workforce")
    if recognised:
        why.append("the voice model may have read this study")
    return {"trust": not why, "label": "Trust the direction and rough size" if not why else "Don't trust the number here",
            "why": why or [f"similar policies were checked against {TESTED[fam]}, and the range is narrow enough to act on"]}
