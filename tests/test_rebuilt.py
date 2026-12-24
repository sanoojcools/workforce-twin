import copy, json, math, random, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from twin import batch, prove, rebuilt, sources
from twin.studies import ALL, DECISION, OLD
from twin.usage import BudgetExceeded, Ledger


def fake_runs(case, pay):
    """pay: number, or {option id: number}"""
    out = []
    for s in rebuilt.SEEDS:
        ps, rng = rebuilt.people(case, s), random.Random(s)
        out.append({"seed": s, "people": ps, "answers": [
            {o["id"]: {"pay": (pay[o["id"]] if isinstance(pay, dict) else pay) + rng.gauss(0, 2), "feeling": -1}
             for o in rebuilt.options_of(case)} for _ in ps]})
    return out


LEARNED = rebuilt.learn_response([])


class People(unittest.TestCase):
    def test_weights_and_repeatability(self):
        for c in ALL.values():
            ps = rebuilt.people(c, 7)
            self.assertEqual(len(ps), 48)
            self.assertAlmostEqual(sum(p["weight"] for p in ps), 1)
            self.assertEqual(ps, rebuilt.people(c, 7))
            self.assertNotEqual(ps, rebuilt.people(c, 8))

    def test_start_rates_average_to_the_public_figure(self):
        for c in ALL.values():
            base = sources.BASE_RATES[c["base"]]["rate"][1]
            ps = rebuilt.people(c, 7)
            self.assertAlmostEqual(sum(p["weight"] * r for p, r in zip(ps, rebuilt.start_rates(c, ps, base))), base)


class Wall(unittest.TestCase):
    def test_outcome_and_quit_question_never_reach_a_prompt(self):
        for c in OLD.values():
            for p in rebuilt.people(c, 7):
                text = rebuilt.SYSTEM + rebuilt.prompt(c, p)
                self.assertNotIn(c["published"]["study"].split(" ")[0], text)
                self.assertNotIn(f"{abs(c['published']['relative_change']) * 100:.0f}%", text)
                self.assertNotIn("leave_pct", text)

    def test_every_number_has_a_source(self):
        for r in sources.BASE_RATES.values():
            lo, mid, hi = r["rate"]
            self.assertTrue(lo <= mid <= hi and r["url"].startswith("https://"))

    def test_seal_stays_shut_until_forecasts_are_committed(self):
        with mock.patch.object(prove, "FORECASTS", prove.ROOT / "docs" / "not_there.json"), \
                mock.patch.dict("os.environ", {"SEAL_KEY": "x"}), self.assertRaises(SystemExit) as e:
            prove.unseal()
        self.assertIn("Refused", str(e.exception))


class Conversion(unittest.TestCase):
    def test_feeling_never_moves_the_forecast(self):
        c = OLD["rto_sp500"]; a = fake_runs(c, -6); b = copy.deepcopy(a)
        for r in b:
            for x in r["answers"]:
                x["A"]["feeling"] = 2
        self.assertEqual(rebuilt.forecast(c, a, LEARNED)["A"]["change"], rebuilt.forecast(c, b, LEARNED)["A"]["change"])

    def test_no_change_in_worth_means_no_extra_leavers(self):
        self.assertAlmostEqual(rebuilt.leave_with_policy(0.15, 0, 2), 0.15)
        self.assertGreater(rebuilt.leave_with_policy(0.15, -5, 2), 0.15)
        self.assertLess(rebuilt.leave_with_policy(0.15, 5, 2), 0.15)

    def test_implied_response_recovers_the_truth(self):
        c = OLD["rto_sp500"]; ps = rebuilt.people(c, 7); st = rebuilt.start_rates(c, ps, 0.144); pays = [-6.0] * 48
        target = rebuilt.change(ps, st, pays, 2.5)
        self.assertAlmostEqual(rebuilt.implied_response(ps, st, pays, target), 2.5, places=3)

    def test_gains_and_losses_learn_apart(self):
        l = rebuilt.learn_by_direction([(1, 8), (1, 8), (-1, 1.2)])
        self.assertGreater(l["gain"]["mu"], l["loss"]["mu"])
        self.assertEqual(rebuilt.learn_by_direction([(1, 8)])["loss"], LEARNED)
        c = OLD["rto_sp500"]
        self.assertEqual(rebuilt.forecast(c, fake_runs(c, -30), l)["A"]["each_run"],
                         rebuilt.forecast(c, fake_runs(c, -30), {**l, "gain": LEARNED})["A"]["each_run"])

    def test_range_holds_the_forecast_and_new_policies_stay_uncertain(self):
        c = OLD["rto_sp500"]; f = rebuilt.forecast(c, fake_runs(c, -6), LEARNED)["A"]
        self.assertTrue(f["range"][0] <= f["change"] <= f["range"][1])
        self.assertGreaterEqual(rebuilt.learn_response([3, 3, 3])["sd"], rebuilt.MIN_BETWEEN_SD)


class Drafts(unittest.TestCase):
    def test_harsher_never_forecasts_fewer_leavers(self):
        c = DECISION["blr_days"]                       # noisy voices, one of which prefers the harsher draft
        for pays in ({"D3": -3, "D4": -5, "D5": -8}, {"D3": -8, "D4": -5, "D5": -3}, {"D3": -4, "D4": -4, "D5": -4}):
            f = rebuilt.forecast(c, fake_runs(c, pays), LEARNED)
            for k in ("change", "extra_leavers"):
                self.assertLessEqual(f["D3"][k], f["D4"][k] + 1e-9); self.assertLessEqual(f["D4"][k], f["D5"][k] + 1e-9)
            for i in (0, 1):
                self.assertLessEqual(f["D3"]["range"][i], f["D5"]["range"][i] + 1e-9)

    def test_segments_cover_everyone_and_add_up(self):
        c = DECISION["blr_days"]; f = rebuilt.forecast(c, fake_runs(c, {"D3": -3, "D4": -5, "D5": -8}), LEARNED)["D5"]
        for a, b in (("High performers", "Everyone else (performance)"), ("Critical roles", "Other roles"),
                     ("Strong outside options", "Weak outside options")):
            self.assertEqual(f["segments"][a]["people"] + f["segments"][b]["people"], 3000)
        self.assertGreater(f["segments"]["Strong outside options"]["change"], f["segments"]["Weak outside options"]["change"])

    def test_missing_option_is_rejected(self):
        with self.assertRaises(ValueError):
            rebuilt.read_answer(DECISION["blr_days"], {"options": [{"id": "D3", "pay_equivalent_pct": -3, "feeling": 0}]})

    def test_trust_flag_warns_on_untested_policies(self):
        c = {**OLD["rto_sp500"], "family": "pay_cut"}
        t = rebuilt.forecast(c, fake_runs(c, -6), LEARNED)["A"]["trust"]
        self.assertFalse(t["trust"]); self.assertTrue(t["why"])

    def test_nothing_is_trusted_after_a_failed_test(self):
        c = OLD["rto_sp500"]
        self.assertFalse(rebuilt.forecast(c, fake_runs(c, -6), LEARNED)["A"]["trust"]["trust"])
        with mock.patch.object(rebuilt, "PASSED_UNSEEN_TEST", True):
            self.assertNotIn("missed its targets", " ".join(rebuilt.forecast(c, fake_runs(c, -6), LEARNED)["A"]["trust"]["why"]))


class Money(unittest.TestCase):
    def test_batch_is_refused_before_it_is_sent(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger(path=f"{d}/u.jsonl", budget_usd=15)
            led.rows = [{"usd": 14.98, "session": "x"}]
            reqs = [{"params": batch._params(rebuilt.SYSTEM, "x" * 2000, 3000)}] * 48
            with self.assertRaises(BudgetExceeded):
                batch.check_budget(led, reqs)

    def test_batch_price_is_half(self):
        with tempfile.TemporaryDirectory() as d:
            led, u = Ledger(path=f"{d}/u.jsonl", budget_usd=1), SimpleNamespace(input_tokens=1000, output_tokens=1000)
            kw = dict(session="s", role="p", model=batch.MODEL, effort="low", usage=u, latency_s=0)
            self.assertAlmostEqual(led.record(**kw, discount=0.5)["usd"] * 2, led.record(**kw)["usd"])

    def test_submit_and_collect_with_a_fake_api(self):
        """Whole path, including one unreadable reply that is asked again."""
        sent = {}

        def http(url, body=None):
            if body:
                bid = f"msgbatch_{len(sent)}"; sent[bid] = body["requests"]; return json.dumps({"id": bid})
            if url.endswith("/results"):
                bid = url.split("/")[-2]; rows = []
                for i, r in enumerate(sent[bid]):
                    text = "sorry" if bid.endswith("_0") and i == 0 else json.dumps({"options": [
                        {"id": "A", "what_changes": "x", "pay_equivalent_pct": -4, "feeling": -1, "quote": "q"}]})
                    rows.append(json.dumps({"custom_id": r["custom_id"], "result": {"type": "succeeded", "message": {
                        "content": [{"type": "text", "text": text}], "usage": {"input_tokens": 700, "output_tokens": 100}}}}))
                return "\n".join(rows)
            bid = url.split("/")[-1]
            return json.dumps({"processing_status": "ended", "results_url": f"{batch.API}/{bid}/results", "request_counts": {}})
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with mock.patch.object(batch, "_http", http), mock.patch.object(batch, "OUT", d / "o"), \
                    mock.patch.object(batch, "STATE", d / "s"), mock.patch("builtins.print"), \
                    mock.patch.object(batch, "Ledger", lambda: Ledger(path=d / "u.jsonl", budget_usd=15)):
                batch.submit("new", ["rto_sp500"], [7, 8, 9])
                batch.collect(); batch.collect()
                runs = batch.load_new("rto_sp500")
        self.assertEqual([len(r["answers"]) for r in runs], [48, 48, 48])
        self.assertGreater(rebuilt.forecast(OLD["rto_sp500"], runs, LEARNED)["A"]["change"], 0)


class Scoring(unittest.TestCase):
    def row(self, true, new, old, rule, rng):
        return {"study": "s", "true": true, "new": {"change": new, "each_run": [new, new + .01, new - .01], "range": rng},
                "old": {"change": old, "each_run": [old, old + .01, old], "range": [old, old + .01]},
                "rule": {"change": rule}, "nothing": {"change": 0.0}}

    def test_win_needs_all_four(self):
        good = [self.row(.2, .22, .9, .5, [.1, .4])] * 5
        self.assertTrue(prove.verdicts(prove.summarise(good))["win"])
        bad = good[:4] + [self.row(.2, -.02, .9, .5, [-.1, .1])]
        v = prove.verdicts(prove.summarise(bad))
        self.assertEqual(v["c_direction_every_case"], "miss"); self.assertFalse(v["win"])

    def test_small_gap_is_a_tie(self):
        rows = [self.row(.2, .25, .255, .9, [.1, .4])] * 3
        self.assertEqual(prove.verdicts(prove.summarise(rows))["a_halve_median_error"], "tie")

    def test_flat_truth(self):
        self.assertTrue(prove.direction_ok(0.0, 0.01)); self.assertFalse(prove.direction_ok(0.3, 0.01))


if __name__ == "__main__":
    unittest.main()
