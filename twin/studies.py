"""Cases for the rebuilt twin: the three old studies, plus the Bengaluru decision.

The old studies keep their exact context, status quo, policy and mix from cases.py. Only the cited starting rate and
the policy family are added. `published` is read by holdout.py and never reaches a prompt (tests check this).
"""
from .cases import CASES


def _old(cid, base, family, **extra):
    c = CASES[cid]
    return {**{k: c[k] for k in ("title", "context", "status_quo", "policy", "population", "published")},
            "id": cid, "base": base, "family": family, "employees": 5000, **extra}


OLD = {
    "hybrid_trip": _old("hybrid_trip", "china_all", "office_days"),
    "rto_sp500": _old("rto_sp500", "us_tech_finance", "office_days"),
    "fourday_uk": _old("fourday_uk", "uk_all", "hours"),
}

_ENG = {"junior": ["software engineer", "QA engineer"], "mid": ["senior software engineer", "product engineer"],
        "manager": ["engineering manager"]}
_DATA = {"junior": ["data analyst", "machine learning engineer"], "mid": ["senior data scientist", "senior ML engineer"],
         "manager": ["data science manager"]}
_SUP = {"junior": ["finance analyst", "HR associate", "IT support engineer"],
        "mid": ["senior finance analyst", "HR business partner"], "manager": ["operations manager", "finance manager"]}

_BLR = {
    "context": ("A 3,000-person technology centre in Bengaluru, India, that builds products for a global company. "
                "Traffic is heavy and many people live an hour or more away. Other centres hire the same skills, and "
                "most of them still offer hybrid work."),
    # Assumption: the brief does not say what happens today.
    "status_quo": "Hybrid. Most people come in about two days a week, on days they choose.",
    "population": {"F": 0.35, "level": {"junior": 0.45, "mid": 0.40, "manager": 0.15}, "long_commute": 0.55,
                   "caregiver": {"junior": 0.15, "mid": 0.45, "manager": 0.65}, "names": "in"},
    "teams": {"Product engineers": 0.60, "Data and AI": 0.15, "Support functions": 0.25},
    "team_roles": {"Product engineers": _ENG, "Data and AI": _DATA, "Support functions": _SUP},
    "base": "blr_tech_centre", "family": "office_days", "employees": 3000,
    "high_performer_ratio": 16.5 / 14.3, "published": None,
}
_FIVE = "From next quarter everyone works from the office five days a week."
_THREE = "From next quarter everyone works from the office three days a week, on days fixed for the whole team."
_SHUTTLE = " The company runs free shuttles on the main routes and counts one hour of the ride as working time."
_EXCEPT = " People in hard-to-replace roles, and anyone with caring or health needs, can keep today's arrangement."
_HOURS = " In-office hours are 11am to 4pm, so people can travel outside the rush and finish work at home."

DECISION = {
    "blr_days": {**_BLR, "id": "blr_days", "title": "Office days at a Bengaluru technology centre", "options": [
        {"id": "D3", "harsh": 3, "text": _THREE},
        {"id": "D4", "harsh": 4, "text": "From next quarter everyone works from the office four days a week, on days fixed for the whole team."},
        {"id": "D5", "harsh": 5, "text": _FIVE}]},
    "blr_fixes": {**_BLR, "id": "blr_fixes", "title": "Softening the office policy at a Bengaluru technology centre", "options": [
        {"id": "D3", "text": _THREE}, {"id": "D3S", "text": _THREE + _SHUTTLE}, {"id": "D3E", "text": _THREE + _EXCEPT},
        {"id": "D3H", "text": _THREE + _HOURS},
        {"id": "D5", "text": _FIVE}, {"id": "D5S", "text": _FIVE + _SHUTTLE}, {"id": "D5E", "text": _FIVE + _EXCEPT},
        {"id": "D5H", "text": _FIVE + _HOURS}]},
}
ALL = {**OLD, **DECISION}
