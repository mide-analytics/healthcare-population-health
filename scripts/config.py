"""Shared configuration for the Ashdene & Wolds population health and GP primary care portfolio project (healthcare dashboard C).

SYNTHETIC DATA - Ashdene & Wolds Health and Care Partnership, Ravensmoor Integrated Care Board, its primary care networks (PCNs)
and GP practices are fictional (practice codes use an invented 'X8' prefix). Volumes and rates are calibrated to published
NHS England statistics (see docs/10_data_sources_and_calibration.md). Not NHS data; no real patients.
"""
import os
import sys

SEED = 20261101
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

START, END = "2024-04-01", "2026-10-31"            # FY2024/25, FY2025/26 and FY2026/27 months 1-7
BP_PROGRAMME = "2025-10-01"                         # 'Know Your Numbers' pharmacy BP checks + BP@Home case finding
SAME_DAY_HUB = "2025-10-01"                         # Ashdene Central / Millbeck / Saltmere same-day access hubs (urgent care)
ARRS_GP = "2024-10-01"                              # ARRS funding opened to recently qualified GPs
MMR_CATCH_UP = "2026-01-01"                         # measles: MMR catch-up call and recall (under-5s)
MERGER = ("X80305", "X80304", "2025-04-01")         # Mill Lane Surgery merges into Millbeck Health Centre (codes)
PROJECT_FROM, PROJECT_TO = "2026-11-01", "2027-03-01"  # what-if projections Nov 2026 - Mar 2027

P = {
    "trust": "Ashdene & Wolds Health and Care Partnership",
    "trust_short": "Ashdene & Wolds",
    "icb": "Ravensmoor Integrated Care Board",
    "alliance": "Ashdene & Wolds Primary Care Collaborative",
    "project_slug": "healthcare-population-health",
    "file_stem": "AshdenePopulationHealth",
    "model_title": "Ashdene & Wolds - Population Health & GP Primary Care",
    "theme_file": "NHSAshdene.json",
    "data_to": "31 Oct 2026",
}

# pcn_id, name, short, setting, centre lat, lon, practices, IMD quintiles of its practices, age profile (young / mixed / old)
PCNS = [
    ("P01", "Ashdene Central PCN", "Ashdene Central", "Urban", 54.0840, -0.4330, 6, [1, 1, 1, 2, 2, 3], "young"),
    ("P02", "Ashdene North PCN", "Ashdene North", "Urban", 54.1120, -0.4510, 5, [2, 2, 3, 3, 4], "mixed"),
    ("P03", "Millbeck PCN", "Millbeck", "Urban", 54.0610, -0.4780, 4, [1, 1, 2, 2], "young"),
    ("P04", "Hollinbrook PCN", "Hollinbrook", "Suburban", 54.0390, -0.3920, 4, [3, 3, 4, 4], "mixed"),
    ("P05", "Saltmere Coast PCN", "Saltmere Coast", "Coastal", 54.1530, -0.2380, 5, [1, 1, 2, 2, 3], "old"),
    ("P06", "Wolds Rural PCN", "Wolds Rural", "Rural", 54.0120, -0.6490, 4, [4, 4, 5, 5], "old"),
    ("P07", "Kestrel Vale PCN", "Kestrel Vale", "Suburban", 54.1280, -0.5600, 4, [4, 5, 5, 5], "mixed"),
    ("P08", "Larkhollow PCN", "Larkhollow", "Market town", 53.9850, -0.5050, 4, [2, 3, 3, 4], "old"),
]
PRACTICE_NAMES = [
    "Beckside Surgery", "Elmfield Medical Centre", "Stonegate Health Centre", "Fernhill Surgery", "Orchard Practice",
    "Riverside Medical Practice", "Church View Surgery", "Market Place Surgery", "Westgate Medical Centre", "Priory Health Centre",
    "Station Road Surgery", "Park View Practice", "Greenacre Surgery", "Millbeck Health Centre", "Holly Tree Surgery",
    "Mill Lane Surgery", "Linden Medical Practice", "Oakwood Surgery", "Ashgrove Health Centre", "Moorside Surgery",
    "Harbour Medical Practice", "Cliff Top Surgery", "Sandpiper Health Centre", "Lighthouse Surgery", "Brookfield Practice",
    "Hawthorn Surgery", "Willow Bank Surgery", "Cedar House Practice", "Rowan Tree Surgery", "Field House Medical Centre",
    "Northfield Surgery", "Larch Lane Surgery", "Heather Brae Practice", "Castle Hill Surgery", "Abbey Fields Surgery",
    "Kingfisher Medical Centre", "Southview Surgery",
]
AGE_BANDS = ["0-4", "5-17", "18-39", "40-64", "65-79", "80+"]
AGE_SHARE = {  # share of registered list by age band (England GP register ~ 5% / 15% / 30% / 32% / 13% / 5%)
    "young": [.064, .172, .345, .292, .095, .032], "mixed": [.053, .158, .292, .318, .132, .047],
    "old": [.043, .138, .236, .328, .184, .071]}
MODES = [("Face to face", .600), ("Telephone", .305), ("Online / video", .065), ("Home visit", .006), ("Unknown", .024)]
HCP = [("GP", .444), ("Nurse", .184), ("Other direct patient care", .372)]
BANDS = [  # booking band, order, England share (Sep 2026), clinically urgent share, DNA rate
    ("Same day", 1, .450, .785, .021), ("1 day", 2, .073, .090, .036), ("2 to 7 days", 3, .164, .090, .050),
    ("8 to 14 days", 4, .120, .025, .062), ("15 to 21 days", 5, .075, .006, .071), ("22 to 28 days", 6, .054, .003, .078),
    ("More than 28 days", 7, .063, .001, .088)]
URGENT_SHARE = 0.20                                  # clinically urgent: 6.8m of 34.1m practice appointments (Sep 2026)
# staff group, category, FTE per 10,000 patients (Oct 2026), ARRS-funded (PCN employed), annual growth
STAFF = [
    ("GP (fully qualified)", "GP", 4.30, 0, .020), ("GP in training", "GP in training", 0.95, 0, .03),
    ("Practice nurse", "Nurse", 2.60, 0, .005), ("Healthcare assistant / phlebotomist", "Direct patient care", 2.05, 0, .01),
    ("Clinical pharmacist", "ARRS", 1.25, 1, .05), ("Pharmacy technician", "ARRS", 0.48, 1, .06),
    ("Care coordinator", "ARRS", 0.92, 1, .05), ("Social prescribing link worker", "ARRS", 0.52, 1, .03),
    ("First contact physiotherapist", "ARRS", 0.31, 1, .03), ("Paramedic", "ARRS", 0.24, 1, .01),
    ("Mental health practitioner", "ARRS", 0.33, 1, .08), ("Physician associate", "ARRS", 0.22, 1, -.15),
    ("Admin / non-clinical", "Admin / non-clinical", 11.6, 0, .01)]
# code, condition, England recorded prevalence (QOF 2025-26 / 2024-25), denominator, deprivation gradient (Q1 vs average),
# age weighting exponent, indicator name, England-like achievement, IMD gap (Q1 vs Q5, pts)
CONDITIONS = [
    ("HYP", "Hypertension", .158, "All ages", .04, 1.0, "Treated to target BP", .685, 5.0),
    ("DEP", "Depression", .149, "18+", .22, 0.0, None, None, None),
    ("OB", "Obesity", .143, "18+", .30, 0.1, None, None, None),
    ("DM", "Diabetes", .079, "18+", .28, 0.8, "HbA1c 58 mmol/mol or less", .645, 4.5),
    ("AST", "Asthma", .063, "All ages", .10, -0.1, "Annual asthma review", .705, 6.0),
    ("CKD", "Chronic kidney disease", .038, "18+", .08, 1.6, None, None, None),
    ("CHD", "Coronary heart disease", .030, "All ages", .20, 1.5, "BP 140/90 or less", .795, 3.5),
    ("AF", "Atrial fibrillation", .023, "All ages", -.05, 1.9, "Anticoagulated (CHA2DS2-VASc 2+)", .905, 2.5),
    ("COPD", "COPD", .019, "All ages", .55, 1.6, "Annual COPD review", .730, 5.0),
    ("STIA", "Stroke and TIA", .019, "All ages", .12, 1.7, "BP 140/90 or less", .765, 3.0),
]
HYP_EXPECTED = 0.226       # modelled all-age expected hypertension prevalence -> detection ~ 75%
# programme, group, age band of eligible cohort, England-like coverage, Q1 vs Q5 gap (pts)
VACCS = [("6-in-1 at 12 months", "Childhood", .905, 6.0), ("MMR1 at 24 months", "Childhood", .879, 7.5),
         ("MMR2 at 5 years", "Childhood", .838, 9.5), ("Flu 65 and over", "Seasonal flu", .745, 8.0),
         ("Flu under 65 at risk", "Seasonal flu", .405, 9.0), ("Flu 2 to 3 years", "Seasonal flu", .425, 14.0)]
FLU_CURVE = {9: .03, 10: .78, 11: .92, 12: .965, 1: .985, 2: .995, 3: 1.0}  # share of final season uptake reached by month end
FLU_FINAL = {"2024/25": .749, "2025/26": .745, "2026/27": .748}          # England 65+ final uptake (2026/27 assumed)
SCREENS = [("Cervical 25 to 49", "Cervical", .661, 10.0), ("Cervical 50 to 64", "Cervical", .745, 6.0),
           ("Breast 53 to 70", "Breast", .717, 9.0), ("Bowel 60 to 74", "Bowel", .729, 9.0)]
# category, England-like annual rate per 1,000 registered patients, Q1 vs Q5 ratio, winter uplift
ADMISSIONS = [("ACSC emergency admissions", 8.2, 2.1, .25), ("Emergency admissions", 108.0, 1.45, .12),
              ("A&E attendances", 298.0, 1.55, .06)]
BP_UPLIFTS = list(range(0, 11))     # extra percentage points of hypertensive patients treated to target by March 2027
WI_DEFAULT = 5
NNT_STROKE, NNT_MI = 67, 100                     # Size of the Prize: 5 years of treatment prevents 1 stroke per 67, 1 MI per 100
TARGETS = {
    "bp": 0.80, "bp_msf": 0.75, "urgent_same_day": 0.90, "mmr1": 0.95, "six_in_one": 0.95, "mmr2": 0.95, "flu65": 0.75,
    "cervical": 0.80, "breast": 0.70, "bowel": 0.60, "af": 0.95, "dna_local": 0.04,
}
BANK_HOLIDAYS = ["2024-05-06", "2024-05-27", "2024-08-26", "2024-12-25", "2024-12-26", "2025-01-01", "2025-04-18",
                 "2025-04-21", "2025-05-05", "2025-05-26", "2025-08-25", "2025-12-25", "2025-12-26", "2026-01-01",
                 "2026-04-03", "2026-04-06", "2026-05-04", "2026-05-25", "2026-08-31"]

RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
SAMPLE = os.path.join(ROOT, "data", "sample")
DOCS = os.path.join(ROOT, "docs")
REPORTS = os.path.join(ROOT, "reports")
