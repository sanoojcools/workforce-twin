"""Build web/index.html from the committed forecasts and scores. No numbers are typed in twice.

    python -m web.build_page
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = [  # study, scored variant the visitor guesses, title, story, lesson
    ("S1", "S1", "Moving the goalposts", "A US store chain runs a big sales call centre. With no warning, it makes commission harder to earn. For the same work, people can expect to earn 13% less. Hourly pay stays the same.",
     "Leaving nearly doubled. A sudden cut in what you earn for the same work hits hard, and in this job it is easy to go elsewhere."),
    ("S2", "S2", "A smaller commission", "Another US sales company cuts commission in two of its six divisions. Total pay falls by about 7% on average. Base pay stays the same.",
     "On average, leaving did not rise. The small drop could be chance. But the best sellers left far more often, so the average hid the real cost."),
    ("S3", "S3", "A pension worth less", "A US state cuts the future pensions of teachers and officials with under ten years of service. The pension loses about 43% of its value. Today's pay does not change.",
     "Only slightly more people left over four years. A loss that is decades away moves few people today."),
    ("S4", "S4b", "Your colleagues are laid off", "A Swedish workplace of about 275 people lays off a large share of its staff, more than one in ten. You keep your job on the same pay. We follow those who stayed for three years.",
     "Many survivors left too, mostly for new jobs. After small layoffs the figure was 133."),
    ("S5", "S5", "Back to the office", "In spring 2022, a very large US technology company ends two years of remote work. Coming in regularly becomes the default. Its rivals have not done this yet.",
     "The authors themselves read this as \"no large change\", so a guess near 100 was a fair one. This case is left out of your score. What did change was who left: more senior people."),
    ("S6", "S6f", "Never in the office", "A very large Chinese education company has staff on every pattern, from no home days to five. Compare people who work from home all five days with people who are always in the office.",
     "Fully remote staff left most. Staff with one or two home days left least, at 57 and 52. These groups may differ in other ways, so this is a comparison, not proof."),
]
LABELS = {"S1": "Harder commission targets", "S2": "Lower commission", "S3": "Smaller future pension", "S4a": "Small layoffs, those who stay",
          "S4b": "Large layoffs, those who stay", "S5": "Back to the office, US", "S6b": "One home day", "S6c": "Two home days",
          "S6d": "Three home days", "S6e": "Four home days", "S6f": "Five home days"}
CITES = ["Moving the goalposts: Coviello, Deserranno and Persico (2021), <a href='https://doi.org/10.1093/jeea/jvab031'>Counterproductive Worker Behavior After a Pay Cut</a>",
         "A smaller commission: Sandvik, Saouma, Seegert and Stanton (2018), <a href='https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3160255'>Analyzing the Aftermath of a Compensation Reduction</a>",
         "A pension worth less: Quinby and Wettstein (2019), <a href='https://crr.bc.edu/working-papers/do-deferred-benefit-cuts-for-current-employees-increase-separation/'>Do Deferred Benefit Cuts for Current Employees Increase Separation?</a>",
         "Your colleagues are laid off: Häggkvist (2026), <a href='https://www.ifau.se/en/Research/Publications/Working-papers/'>Surviving a layoff</a>",
         "Back to the office: Van Dijcke, Gunsilius and Wright (2026), <a href='https://arxiv.org/abs/2405.04352'>Return to Office and the Tenure Distribution</a>",
         "Never in the office: Lu and Yu (2025), <a href='https://arxiv.org/abs/2512.10328'>Balancing Turnover and Promotion Outcomes</a>"]
FIX = [("Nothing", ""), ("Exceptions for hard-to-replace roles, and for caring or health needs", "E"),
       ("Office hours of 11am to 4pm, to avoid the rush", "H"), ("Free shuttles, with an hour of the ride counted as work", "S")]


def per100(x):
    return round(100 * (1 + x))


def main():
    score = json.loads((ROOT / "docs" / "score_unseen.json").read_text(encoding="utf-8"))
    dec = json.loads((ROOT / "docs" / "decision_forecast.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in score["rows"]}
    view = lambda r: {"truth": per100(r["true"]), "new": per100(r["new"]["change"]), "old": per100(r["old"]["change"]),
                      "rule": per100(r["rule"]["change"]), "range": [per100(x) for x in r["new"]["range"]]}
    days, fixes, s, v = dec["blr_days"], dec["blr_fixes"], score["all"], score["verdicts"]
    share = lambda d, n: f"{100 * days[d]['segments'][n]['extra_leavers'] / days[d]['segments'][n]['people']:.1f}"
    segs = [("Top performers", "High performers"), ("Everyone else", "Everyone else (performance)"), ("Hard-to-replace roles", "Critical roles"),
            ("Other roles", "Other roles"), ("People who could easily get another job", "Strong outside options"),
            ("People with few openings elsewhere", "Weak outside options"), ("Product engineers", "Product engineers"),
            ("Data and AI", "Data and AI"), ("Support functions", "Support functions")]
    data = {
        "cases": [{"id": i, "title": t, "story": st, "lesson": le, **view(rows[vid])} for i, vid, t, st, le in CASES],
        "all": [{"label": LABELS[k], **view(r)} for k, r in rows.items()], "score": s, "cites": CITES,
        "days": {n: {"extra": round(o["extra_leavers"]), "cost": o["cost_crore"], "range": [round(x) for x in o["extra_range"]],
                     "plan": [round(x) for x in o["planning"]["extra_leavers"]], "plancost": o["planning"]["cost_crore"], "worst": o["planning"]["cost_if_all_high"]}
                 for n, o in ((3, days["D3"]), (4, days["D4"]), (5, days["D5"]))},
        "segs": [[a, share("D3", b), share("D5", b)] for a, b in segs],
        "fixes": [[t, *(f"{round(fixes[d + k]['regretted_extra'])} of {round(fixes[d + k]['extra_leavers'])}" for d in ("D3", "D5"))] for t, k in FIX],
        "targets": [
            ["Halve the old AI's typical miss", f"From {s['old']['median_error']:.0f} to {s['new']['median_error']:.0f}, about a third", v["a_halve_median_error"]],
            ["Beat the rule of thumb and \"nothing changes\"", "Lost to the rule. Split with \"nothing changes\"", v["b_beat_rule_and_nothing"]],
            ["Right direction every time", f"{s['new']['direction_right']} of {s['new']['n']}, same as the old AI", v["c_direction_every_case"]],
            ["True answer inside its range 8 times in 10", f"{s['new']['inside_range']} of {s['new']['n']}", v["d_truth_inside_range"]]],
    }
    assert all(t[2] == "miss" for t in data["targets"]), "the page text says every target was missed"
    html = (ROOT / "web" / "page_template.html").read_text(encoding="utf-8")
    (ROOT / "web" / "index.html").write_text(html.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8", newline="\n")
    print("web/index.html written")


if __name__ == "__main__":
    main()
