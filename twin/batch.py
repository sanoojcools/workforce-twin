"""Live runs through the half-price batch API, for the old and the rebuilt twin. Standard library only.

    python -m twin.batch submit old --cases hybrid_trip rto_sp500 fourday_uk   # baseline rerun, saved settings
    python -m twin.batch submit new --cases hybrid_trip rto_sp500 fourday_uk
    python -m twin.batch collect                       # fetch finished batches; run again until nothing is pending

State is kept in runs/batches/, so a closed laptop loses nothing. Unreadable replies are asked once more.
Spending stops at WT_STOP_NEW_USD of new spend (default 12) and at WT_BUDGET_USD in total, before a batch is sent.
"""
import argparse, json, os, time, urllib.error, urllib.request
from pathlib import Path
from . import engine, population, rebuilt
from .cases import CASES
from .llm import api_key, parse_json
from .population import voices
from .studies import ALL
from .usage import BudgetExceeded, Ledger, cost

ROOT = Path(__file__).resolve().parent.parent
OUT, STATE = ROOT / "runs" / "rebuild", ROOT / "runs" / "batches"
API, MODEL, EFFORT = "https://api.anthropic.com/v1/messages/batches", "claude-sonnet-5-5", "low"
SPENT_BEFORE_REBUILD = 2.9894                  # ledger total on 2026-11-11


def _http(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        "x-api-key": api_key() or "", "anthropic-version": "2023-06-01", "content-type": "application/json"})
    tries = 1 if body and url == API else 4       # never resend a batch: it could be paid for twice
    for n in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            raise SystemExit(f"API said {e.code}: {e.read().decode()[:300]}")
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if n == tries - 1:
                raise
            time.sleep(2 * (n + 1))


def unseen_cases():
    """Added only after the new twin is frozen: twin/unseen.py defines OLD_FORMAT and NEW_FORMAT."""
    try:
        from . import unseen
        return unseen.OLD_FORMAT, unseen.NEW_FORMAT
    except ImportError:
        return {}, {}


def case_for(which, cid):
    old_unseen, new_unseen = unseen_cases()
    return ({**CASES, **old_unseen} if which == "old" else {**ALL, **new_unseen})[cid]


def build(which, cid, seed):
    """[(who, system, user, max_tokens)] for one run of one case."""
    case = case_for(which, cid)
    if which == "old":                         # exactly the saved settings: prompt v2, 2 voices per group
        shipped = population.ROLES
        population.ROLES = case.get("roles", shipped)     # unseen cases: job titles that fit, see docs/UNSEEN_SETUP.md
        try:
            return [(v, engine.PROMPTS["v2"], engine.persona_prompt(case, v["persona"]), 3000) for v in voices(case, 2, seed)]
        finally:
            population.ROLES = shipped
    return [(p, rebuilt.SYSTEM, rebuilt.prompt(case, p), 3000) for p in rebuilt.people(case, seed)]


def _params(system, user, max_tokens):
    return {"model": MODEL, "max_tokens": max_tokens, "output_config": {"effort": EFFORT},
            "system": [{"type": "text", "text": system}], "messages": [{"role": "user", "content": user}]}


def check_budget(ledger, requests):
    """Assume about twice the tokens the saved runs used, at batch price, so a sent batch cannot surprise us."""
    guess = sum(cost(MODEL, input_tokens=len(json.dumps(r["params"])) / 3, output_tokens=400) / 2 for r in requests)
    stop = min(ledger.budget, SPENT_BEFORE_REBUILD + float(os.environ.get("WT_STOP_NEW_USD", 12)))
    if ledger.total() + pending_usd() + guess > stop:
        raise BudgetExceeded(f"Would pass ${stop:.2f} in total (spent ${ledger.total():.2f}, this batch about ${guess:.2f}).")
    return guess


def pending_usd():
    return sum(s["guess"] for s in _states() if s["status"] == "sent")


def _states():
    return [json.loads(f.read_text()) for f in sorted(STATE.glob("*.json"))] if STATE.exists() else []


def _save(state):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"{state['id']}.json").write_text(json.dumps(state, indent=1))


def _send(jobs, attempt, ledger):
    """jobs: [[which, case, seed, voice index]]. Prompts are rebuilt from the seed, so state stays small."""
    built, reqs = {}, []
    for j in jobs:
        key = tuple(j[:3])
        built.setdefault(key, build(*key))
        _, system, user, mt = built[key][j[3]]
        reqs.append({"custom_id": f"r{len(reqs)}", "params": _params(system, user, mt)})
    guess = check_budget(ledger, reqs)
    b = json.loads(_http(API, {"requests": reqs}))
    _save({"id": b["id"], "jobs": jobs, "attempt": attempt, "guess": guess, "status": "sent",
           "sent": time.strftime("%Y-%m-%dT%H:%M:%S")})
    print(f"sent {b['id']}: {len(reqs)} voices, about ${guess:.2f}")


def submit(which, cases, seeds):
    ledger = Ledger()
    _send([[which, c, s, i] for c in cases for s in seeds for i in range(len(build(which, c, s)))], 1, ledger)


def _read(which, cid, text):
    reply = parse_json(text)
    if which == "new":
        return rebuilt.read_answer(case_for("new", cid), reply)
    return {"base": engine._clamp(reply.get("leave_pct_if_no_change"), 0, 100),
            "policy": engine._clamp(reply.get("leave_pct_with_policy"), 0, 100),
            "feeling": engine._clamp(reply.get("feeling"), -2, 2),
            "quote": str(reply.get("quote", ""))[:400], "top_factor": str(reply.get("top_factor", ""))[:60]}


class _Usage:
    def __init__(self, d):
        self.__dict__.update(d)


def _part(which, cid, seed):
    return OUT / f"{which}-{cid}-s{seed}.json"


def collect():
    ledger, retry, waiting = Ledger(), [], 0
    for st in _states():
        if st["status"] != "sent":
            continue
        info = json.loads(_http(f"{API}/{st['id']}"))
        if info["processing_status"] != "ended":
            waiting += 1
            print(f"{st['id']}: still running, {info['request_counts']}")
            continue
        got = {}
        for line in _http(info["results_url"]).splitlines():
            row = json.loads(line)
            job, res = st["jobs"][int(row["custom_id"][1:])], row["result"]
            if res["type"] == "succeeded":
                msg = res["message"]
                ledger.record(session=st["id"][-10:], role=f"persona-{job[0]}", model=MODEL, effort=EFFORT,
                              usage=_Usage(msg["usage"]), latency_s=0, discount=0.5)
                try:
                    got[tuple(job)] = _read(job[0], job[1], "".join(b["text"] for b in msg["content"] if b["type"] == "text"))
                    continue
                except (ValueError, AttributeError):
                    pass
            if st["attempt"] < 2:
                retry.append(job)
        for key in {tuple(j[:3]) for j in st["jobs"]}:
            f, who = _part(*key), build(*key)
            run = json.loads(f.read_text()) if f.exists() else {
                "twin": key[0], "case": key[1], "seed": key[2], "model": MODEL, "effort": EFFORT, "via": "batch",
                "version": rebuilt.VERSION if key[0] == "new" else "v2", "answers": {}, "expected": len(who)}
            run["answers"].update({str(k[3]): v for k, v in got.items() if k[:3] == key})
            OUT.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(run, indent=1))
        st["status"] = "done"; _save(st)
        print(f"{st['id']}: {len(got)} of {len(st['jobs'])} answers read")
    if retry:
        _send(retry, 2, ledger)
    print(f"Spend: ${ledger.total():.2f} in total, ${ledger.total() - SPENT_BEFORE_REBUILD:.2f} new. Pending batches: "
          f"{waiting + bool(retry)}")


def load_new(cid, seeds=rebuilt.SEEDS):
    """Runs in the shape rebuilt.forecast expects. Voices that never answered are dropped."""
    runs = []
    for s in seeds:
        run, ps = json.loads(_part("new", cid, s).read_text()), rebuilt.people(case_for("new", cid), s)
        if run["version"] != rebuilt.VERSION:
            raise SystemExit(f"{cid} seed {s} was run with version {run['version']}, code is {rebuilt.VERSION}")
        if len(run["answers"]) < 0.9 * len(ps):
            raise SystemExit(f"{cid} seed {s}: only {len(run['answers'])} of {len(ps)} voices answered")
        keep = [i for i in range(len(ps)) if str(i) in run["answers"]]
        total = sum(ps[i]["weight"] for i in keep)
        runs.append({"seed": s, "people": [{**ps[i], "weight": ps[i]["weight"] / total} for i in keep],
                     "answers": [run["answers"][str(i)] for i in keep]})
    return runs


def load_old(cid, seeds=rebuilt.SEEDS):
    """Old-twin forecasts, one per run, using the old twin's own aggregation."""
    case, out = case_for("old", cid), []
    for s in seeds:
        run, vs = json.loads(_part("old", cid, s).read_text()), voices(case, 2, s)
        vs = [{**v, "reaction": run["answers"][str(i)]} for i, v in enumerate(vs) if str(i) in run["answers"]]
        out.append(engine.aggregate(case, vs)["relative_change"])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit")
    s.add_argument("which", choices=["old", "new"]); s.add_argument("--cases", nargs="+", required=True)
    s.add_argument("--seeds", nargs="+", type=int, default=list(rebuilt.SEEDS))
    sub.add_parser("collect")
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("No API key: set HR_APPS_ANTHROPIC_KEY.")
    collect() if a.cmd == "collect" else submit(a.which, a.cases, a.seeds)
