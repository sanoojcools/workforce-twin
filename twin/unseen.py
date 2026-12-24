"""The unseen cases, written from sealed/contexts.json after the new twin was frozen (commit faea38b) and before any
outcome was opened. How each target is scored is fixed here and in docs/UNSEEN_SETUP.md.

Both twins get the same facts, the same job titles and the same mix. Starting rates are the ones each context states,
in the period it states. Mixes the context does not give (caring duties, commute) are plain guesses, marked G.
"""
from . import population, sources

population.NAMES["se"] = {"F": ["Emma", "Sara", "Karin", "Leila", "Anna", "Elin"],
                          "M": ["Erik", "Johan", "Lars", "Amir", "Anders", "Oskar"]}
_CARE = {"junior": 0.15, "mid": 0.40, "manager": 0.55}      # G


def _base(key, rate, how):
    # Low and high are the stated rate give or take 10%. They move headcounts only, never the scored % change.
    sources.BASE_RATES[key] = {"rate": (rate * 0.9, rate, rate * 1.1), "kind": "published", "where": key, "how": how,
                               "url": "https://github.com/sanoojcools/workforce-twin/blob/main/sealed/contexts.json"}


_base("S1", 0.030, "3.0% leave by choice every two weeks")
_base("S2", 0.036, "3.6% leave every week")
_base("S3", 0.20, "about 20% leave over four years")
_base("S4", 0.24, "about 24% leave over three years")
_base("S5", 0.186, "1.55% leave every month, 18.6% a year")
_base("S6", 0.150, "15.0% of fully onsite staff leave every month")

STUDIES = {
    "S1": {
        "title": "Harder commission targets at a US retail call centre", "family": "pay_cut", "names": "us", "flex": -1,
        "context": ("The inbound sales call centre of a large US store chain, in mid-2014, with hundreds of sales "
                    "representatives. You are paid by the hour plus commission, about $950 every two weeks in total. "
                    "Most people have been here about two years, and people leave often."),
        "status_quo": "You earn commission once your sales conversion rate passes two set thresholds.",
        "population": {"F": 0.68, "level": {"junior": 0.55, "mid": 0.45, "manager": 0.0}, "long_commute": 0.25, "caregiver": _CARE},
        "roles": {"junior": ["inbound sales representative"], "mid": ["senior inbound sales representative"], "manager": ["sales team lead"]},
        "options": {"S1": ("With no notice, management raises both conversion-rate thresholds you must reach to earn "
                           "commission. For the same work, expected earnings fall by about 13%. Base hourly pay does not "
                           "change. Fixed-wage customer-service colleagues in the same centre are not affected.")}},
    "S2": {
        "title": "Lower commissions at a US digital-services sales centre", "family": "pay_cut", "names": "us", "flex": -1,
        "context": ("A large US sales organisation, in 2016-2017, that sells cable, mobile and internet subscriptions to "
                    "people who call in. It has six divisions. You are paid a base wage plus commission. Most people are in "
                    "their twenties, have been here 10 to 20 months, and people leave often."),
        "status_quo": "You earn a base wage plus commission on each sale under the current formula.",
        "population": {"F": 0.30, "level": {"junior": 0.80, "mid": 0.20, "manager": 0.0}, "long_commute": 0.25, "caregiver": _CARE},
        "roles": {"junior": ["inbound sales agent"], "mid": ["senior inbound sales agent"], "manager": ["sales team lead"]},
        "options": {"S2": ("With no notice, the company lowers the commission formula in your division and one other, but not "
                           "in the other four. Expected commission falls by about 17%, which lowers average total take-home "
                           "pay by about 7%. Base wages do not change.")}},
    "S3": {
        "title": "Smaller future pensions for US state employees", "family": "benefit_cut", "names": "us", "flex": -1,
        "context": ("A US state's public workforce in 2005: school teachers and state government civil servants, tens of "
                    "thousands of people. You are mid-career with fewer than 10 years of service, so your pension rights "
                    "are not yet locked in."),
        "status_quo": ("You are building up a traditional state pension with yearly cost-of-living increases, and "
                       "subsidised health insurance if you retire before 65."),
        "population": {"F": 0.65, "level": {"junior": 0.35, "mid": 0.65, "manager": 0.0}, "long_commute": 0.25, "caregiver": _CARE},
        "roles": {"junior": ["school teacher", "state agency caseworker"], "mid": ["school teacher", "state programme analyst"],
                  "manager": ["agency supervisor"]},
        "options": {"S3": ("A new law cuts future retirement benefits for current employees with fewer than 10 years of "
                           "service. The normal retirement age goes up, the pension builds up more slowly, cost-of-living "
                           "increases after retirement are capped, and subsidised retiree health insurance before 65 ends. The "
                           "expected lifetime value of these future benefits falls by about 43%. Current salaries do not "
                           "change. Employees with 10 or more years of service are not affected.")}},
    "S4": {
        "title": "Staying on after layoffs at a Swedish workplace", "family": "layoff_survivors", "names": "se", "flex": -1,
        "context": ("A private-sector workplace in Sweden with about 275 employees, some time between 2005 and 2019. You are "
                    "a permanent employee."),
        "status_quo": "Business as usual, with no layoffs announced.",
        "population": {"F": 0.40, "level": {"junior": 0.35, "mid": 0.50, "manager": 0.15}, "long_commute": 0.25, "caregiver": _CARE},
        "roles": {"junior": ["production operator", "warehouse worker", "office assistant"],
                  "mid": ["skilled technician", "sales representative", "engineer"], "manager": ["production manager", "office manager"]},
        "options": {
            "S4a": ("The workplace formally announces layoffs affecting a small share of staff, below about 11%. You are not "
                    "laid off. You stay in your job on the same pay."),
            "S4b": ("The workplace formally announces layoffs affecting a large share of staff, clearly above 11%. You are not "
                    "laid off. You stay in your job on the same pay.")},
        "harsh": {"S4a": 1, "S4b": 2}},
    "S5": {
        "title": "Return to a hybrid office default at a very large US technology company", "family": "office_days", "names": "us", "flex": -1,
        "context": ("A very large US multinational software and technology company with more than 100,000 employees, in "
                    "spring 2022. You are a salaried professional. Other very large technology companies have not yet "
                    "required people to come back to the office."),
        "status_quo": "You have worked largely from home for the past two years.",
        "population": {"F": 0.30, "level": {"junior": 0.35, "mid": 0.45, "manager": 0.20}, "long_commute": 0.40, "caregiver": _CARE},
        "roles": {"junior": ["software engineer", "business analyst"], "mid": ["senior software engineer", "product manager"],
                  "manager": ["engineering manager", "principal engineer"]},
        "options": {"S5": ("The company ends the remote period and makes a hybrid office week the default. You must come in "
                           "regularly unless you are granted an exception.")}},
    "S6": {
        "title": "Home days at a very large Chinese education-technology company", "family": "office_days", "names": "zh", "flex": +1,
        "context": ("A very large education-technology company in a major Chinese city, in spring 2021. Staff teach, develop "
                    "courses, or work in marketing, operations, sales and technical support. People leave often."),
        "status_quo": "You work fully onsite, five days a week in the office.",
        "population": {"F": 0.55, "level": {"junior": 0.55, "mid": 0.33, "manager": 0.12}, "long_commute": 0.45, "caregiver": _CARE},
        "roles": {"junior": ["online tutor", "sales associate", "technical support specialist"],
                  "mid": ["senior instructor", "course researcher", "marketing specialist"], "manager": ["teaching team manager", "operations manager"]},
        "options": {
            "S6b": "You work from home one day a week and in the office four days.",
            "S6c": "You work from home two days a week and in the office three days.",
            "S6d": "You work from home three days a week and in the office two days.",
            "S6e": "You work from home four days a week and in the office one day.",
            "S6f": "You work from home all five days and do not come to the office."},
        "harsh": {"S6b": 4, "S6c": 3, "S6d": 2, "S6e": 1, "S6f": 0}},
}

OLD_FORMAT, NEW_FORMAT, STUDY_OF = {}, {}, {}
for _sid, _s in STUDIES.items():
    _pop = {**_s["population"], "names": _s["names"]}
    _common = {k: _s[k] for k in ("title", "context", "status_quo", "roles")}
    _opts = []
    for _vid, _text in _s["options"].items():
        OLD_FORMAT[_vid] = {**_common, "population": _pop, "kind": "forward", "flex_change": _s["flex"], "policy": _text,
                            "published": None, "title": _s["title"] + ("" if len(_s["options"]) == 1 else f" ({_vid})")}
        _opts.append({"id": _vid, "variant": _vid, "text": _text, **({"harsh": _s["harsh"][_vid]} if "harsh" in _s else {})})
        STUDY_OF[_vid] = _sid
    NEW_FORMAT[_sid] = {**_common, "population": _pop, "id": _sid, "base": _sid, "family": _s["family"], "employees": 1000,
                        "options": _opts, "published": None}
