"""Every outside number the rebuilt twin uses, with where it came from.

Nothing here is the model's guess. `kind` says how solid each one is:
  published   a figure stated in the source
  derived     simple arithmetic on a published figure (shown in `how`)
  assumption  no usable public figure was found; a judgement, varied in the ranges
Checked 2026-12-23.
"""

# Yearly voluntary quit rates before the policy: (low, central, high) as shares of staff.
BASE_RATES = {
    "us_tech_finance": {
        "rate": (0.132, 0.144, 0.180), "kind": "derived", "where": "US, finance and insurance",
        "how": "average monthly quits rate 1.2% in 2023 x 12; low and high are 2024 (1.1%) and 2022 (1.5%)",
        "url": "https://www.bls.gov/news.release/jolts.t22.htm"},
    "us_professional": {
        "rate": (0.276, 0.312, 0.396), "kind": "derived", "where": "US, professional and business services",
        "how": "average monthly quits rate 2.6% in 2023 x 12; low and high are 2025 (2.3%) and 2022 (3.3%)",
        "url": "https://www.bls.gov/news.release/jolts.t22.htm"},
    "uk_all": {
        "rate": (0.12, 0.15, 0.20), "kind": "published", "where": "UK, full-time staff, voluntary exits",
        "how": "natural attrition 'closer to 15%'; low and high are a judgement",
        "url": "https://www.raconteur.net/talent-culture/how-many-employees-should-you-aim-to-lose-each-year"},
    "china_all": {
        "rate": (0.11, 0.144, 0.17), "kind": "published", "where": "China, all industries, voluntary exits",
        "how": "14.4% resigned in 2017 (Aon Hewitt); low and high are the median and upper quarter of technology firms, 2015",
        "url": "https://www.yicaiglobal.com/news/chinese-wage-growth-drops-to-65-lowest-rate-since-2010",
        "url2": "https://rewards.aon.com/aon.radford/media/files/articles/2015/how_china_economic_situation_is_impacting_its_technology_workforce.pdf"},
    "blr_tech_centre": {
        "rate": (0.107, 0.143, 0.165), "kind": "published", "where": "Bengaluru, engineering and R&D staff, voluntary exits",
        "how": ("14.3% (Zinnov 2026). Low: Aon 2026 technology products, 13.8% total x 78% voluntary. "
                "High: Zinnov 2026 high-performer attrition across India's centres, 16.5%"),
        "url": "https://zinnov.com/global-talent/high-performer-attrition-gcc-india-2026-zinnov-blog/",
        "url2": "https://www.peoplematters.in/news/business/indian-companies-project-91percent-salary-hikes-in-2027-up-from-9percent-in-2026-52751"},
}

# How much quitting moves when a job gets worse or better by a given share of pay.
# -2 means: a job that feels 5% worse-paid loses about 10% more people a year.
RESPONSE = {
    "median": 2.0, "log_sd": 0.42, "kind": "derived",
    "how": ("Bassier, Dube & Naidu (2022) put the pull of a firm's pay on its labour supply at about 4. By Manning's "
            "standard result that is twice the response of quits, so quits respond at about 2. The spread puts 90% of "
            "the weight between 1 and 4 and is a judgement."),
    "url": "https://jhr.uwpress.org/content/57/S/S50"}

# Why stated odds of quitting are not used: they are related to leaving but far from equal to it.
SAY_DO = {
    "rho": 0.56, "kind": "published",
    "how": "corrected correlation of withdrawal thoughts with actually leaving; it explains about a third of who leaves",
    "url": "https://www.gwern.net/doc/economics/2017-rubenstein.pdf"}

# Who starts out more likely to leave (corrected correlations with voluntary leaving, Rubenstein et al. 2018).
WHO = {
    "performance_rho": -0.21, "alternatives_rho": 0.23, "kind": "published",
    "url": "https://www.gwern.net/doc/economics/2017-rubenstein.pdf",
    "india_high_performer_ratio": 16.5 / 14.3,
    "india_how": ("Zinnov 2026: high performers in India's centres leave MORE than average, the opposite of the global "
                  "average. 16.5% is national and 14.3% is Bengaluru engineering, so the ratio is approximate."),
    "india_url": "https://zinnov.com/centers-of-excellence/signal-not-noise-indias-gccs-in-2026-blog/"}

# People with strong options respond more to the same loss. No usable public size found.
OPTIONS_RESPONSE = {"range": (1.0, 2.0), "kind": "assumption",
                    "how": "strong-options response / weak-options response, drawn evenly from 1x to 2x"}

# What two to three home days are worth. Not used in a forecast; used to sanity-check the voices.
WFH_VALUE = {"pct_of_pay": 5.0, "kind": "published", "how": "average across 27 countries, 2 to 3 home days a week",
             "url": "https://siepr.stanford.edu/publications/working-paper/working-home-around-world"}

# Replacement cost, as a share of yearly pay.
REPLACEMENT = {
    "low": 0.21, "central": 0.40, "high": 0.75, "kind": "published",
    "how": ("21%: median of US case studies outside executives and physicians (Boushey & Glynn 2012). 40%: average in a "
            "2020 review of later studies (Equitable Growth). 75%: upper end of an Indian vendor estimate for mid-level "
            "engineers, 50-75%, including agency fee and productivity ramp-up; weaker source."),
    "url": "https://www.americanprogress.org/article/there-are-significant-business-costs-to-replacing-employees/",
    "url2": "https://equitablegrowth.org/wp-content/uploads/2020/12/122120-turnover-costs-ib.pdf",
    "url3": "https://stratedgeglobal.com/understanding-the-true-cost-of-employment-in-india/"}
