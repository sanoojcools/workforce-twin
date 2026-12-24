"""The unseen test, in an order that cannot be cheated by accident.

    python -m twin.prove recognise     # does the voice model know these studies?  -> docs/recognition.json
    python -m twin.prove forecast      # all four methods, every variant           -> docs/forecasts_unseen.json
    git add -A && git commit           # forecasts must be committed first
    python -m twin.prove unseal        # refuses unless both files are committed and unchanged
    python -m twin.prove score         # needs docs/truth_unseen.json, see truth_template()

Needs twin/unseen.py, written from sealed/contexts.json after the new twin is frozen:
    OLD_FORMAT = {variant_id: case in the cases.py format}          one entry per scored variant
    NEW_FORMAT = {study_id: case in the studies.py format}          options carry "variant": variant_id
    STUDY_OF   = {variant_id: study_id}
"""
import argparse, hashlib, json, os, subprocess
from pathlib import Path
from statistics import mean, median
from . import rebuilt
from .engine import run
from .llm import api_key, make_clients, parse_json

ROOT = Path(__file__).resolve().parent.parent
FORECASTS, RECOG, TRUTH = (ROOT / "docs" / n for n in ("forecasts_unseen.json", "recognition.json", "truth_unseen.json"))
RESULT, SEALED = ROOT / "docs" / "score_unseen.json", ROOT / "sealed"
FLAT, FLAT_OK = 0.03, 0.10          # RULES.md: "no real change", and how close to zero a forecast must be
METHODS = ("new", "old", "rule", "nothing")

ASK = """Company: {context}
Before: {status_quo}
Change: {policy}

Is this a real, published study or a known employer? Reply with only JSON:
{{"recognise": <true|false>, "study_or_employer": "<authors, paper or employer, or empty>",
  "change_in_leaving_pct": <relative change in people leaving that was found, or null>, "confidence_pct": <0-100>}}"""


# ---------------------------------------------------------------- before the seal is opened

def recognise():
    from . import unseen
    from .batch import EFFORT, MODEL, _http, _params, _Usage
    from .usage import Ledger
    from concurrent.futures import ThreadPoolExecutor
    ledger = Ledger()

    def ask(job):
        c = unseen.OLD_FORMAT[job[0]]
        q = ASK.format(**{k: c[k] for k in ("context", "status_quo", "policy")})
        ledger.check()
        msg = json.loads(_http("https://api.anthropic.com/v1/messages",
                               _params("Answer from what you know. Say so plainly if you do not recognise it.", q, 1500)))
        ledger.record(session="recognise", role="recognise", model=MODEL, effort=EFFORT, usage=_Usage(msg["usage"]), latency_s=0)
        text = "".join(b["text"] for b in msg["content"] if b["type"] == "text")
        try:
            return parse_json(text)
        except ValueError:
            return {"unreadable": text[:200]}
    jobs = [(v, i) for v in unseen.OLD_FORMAT for i in range(3)]
    with ThreadPoolExecutor(4) as ex:
        answers = list(ex.map(ask, jobs))
    out = {v: [a for (w, _), a in zip(jobs, answers) if w == v] for v in unseen.OLD_FORMAT}
    RECOG.write_text(json.dumps(out, indent=1))
    print("written", RECOG.name)


def forecast(learned):
    from . import unseen
    from .batch import load_new, load_old
    off, out = make_clients(offline=True), {}
    from .cases import CASES
    CASES.update(unseen.OLD_FORMAT)            # so the old code paths run unchanged
    for vid in unseen.OLD_FORMAT:
        old = load_old(vid)
        rule = run(vid, off)["forecast"]["relative_change"]
        out[vid] = {"study": unseen.STUDY_OF[vid],
                    "old": {"change": median(old), "each_run": old, "range": [min(old), max(old)]},
                    "rule": {"change": rule}, "nothing": {"change": 0.0}}
    for sid, case in unseen.NEW_FORMAT.items():
        res = rebuilt.forecast(case, load_new(sid), learned)
        for o in case["options"]:
            out[o["variant"]]["new"] = res[o["id"]]
    missing = [v for v, r in out.items() if set(METHODS) - set(r)]
    if missing:
        raise SystemExit(f"no forecast from every method for {missing}")
    FORECASTS.write_text(json.dumps({"version": rebuilt.VERSION, "engine": rebuilt.ENGINE, "learned": learned, "forecasts": out}, indent=1))
    print(f"written {FORECASTS.name}: {len(out)} variants. Commit it before unsealing.")


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def committed(path):
    """True only if the file is in the last commit exactly as it is on disk."""
    rel = path.relative_to(ROOT).as_posix()
    return path.exists() and _git("cat-file", "-e", f"HEAD:{rel}").returncode == 0 and not _git("status", "--porcelain", "--", rel).stdout.strip()


def unseal():
    for f in (FORECASTS, RECOG):
        if not committed(f):
            raise SystemExit(f"Refused: {f.name} is not committed. The outcomes stay sealed until it is.")
    if not os.environ.get("SEAL_KEY"):
        raise SystemExit("SEAL_KEY is not set.")
    want = {l.split()[1]: l.split()[0] for l in (SEALED / "SHA256SUMS").read_text().splitlines() if l.strip()}
    for name in ("contexts.json", "sealed_outcomes.json.asc"):
        if hashlib.sha256((SEALED / name).read_bytes()).hexdigest() != want[name]:
            raise SystemExit(f"{name} does not match SHA256SUMS")
    r = subprocess.run(["gpg", "--batch", "--quiet", "--pinentry-mode", "loopback", "--passphrase-fd", "0", "-d",
                        str(SEALED / "sealed_outcomes.json.asc")], input=os.environ["SEAL_KEY"].encode() + b"\n", capture_output=True)
    if r.returncode:
        raise SystemExit("gpg could not decrypt: " + r.stderr.decode()[-300:])
    if hashlib.sha256(r.stdout).hexdigest() != want["sealed_outcomes.json"]:
        raise SystemExit("Decrypted outcomes do not match SHA256SUMS")
    (SEALED / "sealed_outcomes.json").write_bytes(r.stdout)
    print("Hash matches. Written to sealed/sealed_outcomes.json. Now fill docs/truth_unseen.json:\n" + truth_template())


def truth_template():
    return '{"<variant_id>": {"change": <relative change in leaving, e.g. 0.14>, "recognised": <true|false, by RULES.md>, "note": ""}}'


# ---------------------------------------------------------------- after

def direction_ok(pred, true):
    if abs(true) < FLAT:
        return abs(pred) <= FLAT_OK
    return pred * true > 0


def spread(rows, method):
    each = [r[method]["each_run"] for r in rows if "each_run" in r[method]]
    return median((max(e) - min(e)) * 100 for e in each) if each else 0.0


def summarise(rows):
    """rows: [{study, true, new, old, rule, nothing}]"""
    out = {}
    for m in METHODS:
        err = [abs(r[m]["change"] - r["true"]) * 100 for r in rows]
        by = {}
        for r, e in zip(rows, err):
            by.setdefault(r["study"], []).append(e)
        per_study = [mean(v) for v in by.values()]
        out[m] = {"median_error": median(err), "average_error": mean(err), "median_error_by_study": median(per_study),
                  "average_error_by_study": mean(per_study),
                  "direction_right": sum(direction_ok(r[m]["change"], r["true"]) for r in rows), "n": len(rows),
                  "spread": spread(rows, m)}
        if m in ("new", "old"):
            out[m]["inside_range"] = sum(r[m]["range"][0] <= r["true"] <= r[m]["range"][1] for r in rows)
    return out


def verdicts(s):
    """The four targets, each hit, miss or tie."""
    new, old = s["new"], s["old"]
    gap = max(new["spread"], old["spread"])

    def beats(other, tol):
        gaps = [s[other][k] - new[k] for k in ("median_error", "average_error")]
        return "miss" if min(gaps) < -tol else "hit" if min(gaps) > tol else "tie"
    tie_a = abs(old["median_error"] - new["median_error"]) <= gap
    a = "tie" if tie_a else "hit" if new["median_error"] <= old["median_error"] / 2 and new["average_error"] < old["average_error"] else "miss"
    b = [beats("rule", new["spread"]), beats("nothing", new["spread"])]
    v = {"a_halve_median_error": a, "b_beat_rule_and_nothing": "miss" if "miss" in b else "tie" if "tie" in b else "hit",
         "c_direction_every_case": "hit" if new["direction_right"] == new["n"] else "miss",
         "d_truth_inside_range": "hit" if new["inside_range"] >= 0.8 * new["n"] else "miss"}
    return {**v, "win": all(x == "hit" for x in v.values())}


def score():
    f, truth = json.loads(FORECASTS.read_text())["forecasts"], json.loads(TRUTH.read_text())
    if set(f) != set(truth):
        raise SystemExit(f"forecasts and truth cover different variants: {set(f) ^ set(truth)}")
    if not committed(FORECASTS):
        raise SystemExit("Refused: the forecasts changed after they were committed.")
    rows = [{**f[v], "id": v, "true": truth[v]["change"], "recognised": truth[v]["recognised"]} for v in f]
    out = {"all": summarise(rows), "rows": rows}
    out["verdicts"] = verdicts(out["all"])
    fresh = [r for r in rows if not r["recognised"]]
    if fresh and len(fresh) < len(rows):
        out["unrecognised_only"] = summarise(fresh)
        out["verdicts_unrecognised_only"] = verdicts(out["unrecognised_only"])
    RESULT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["recognise", "forecast", "unseal", "score"])
    c = ap.parse_args().cmd
    if c == "recognise" and not api_key():
        raise SystemExit("No API key.")
    if c == "forecast":
        from .holdout import learned_all
        forecast(learned_all())
    else:
        {"recognise": recognise, "unseal": unseal, "score": score}[c]()
