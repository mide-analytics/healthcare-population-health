"""Shared page catalogue for both tools: page names, banner text, KPI tiles, card titles/positions and narratives.

design.py draws the backgrounds from this, build_report.py (Power BI) and build_tableau.py (Tableau) place the live visuals
on top using the same rectangles, so the two dashboards read the same.  Card grid = 12 columns x 2 rows.
SYNTHETIC DATA - Ashdene & Wolds Health and Care Partnership and its practices are fictional.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
F = json.load(open(os.path.join(ROOT, "reports", "findings.json")))


def pc(x, d=1):
    return f"{x * 100:.{d}f}%"


TRUST = "Ashdene & Wolds Health and Care Partnership"
EYEBROW = "ASHDENE & WOLDS HEALTH AND CARE PARTNERSHIP  \u00b7  POPULATION HEALTH & GP PRIMARY CARE"
FOOTER = ("Synthetic data calibrated to NHS England / UKHSA published statistics (GP appointments, workforce, QOF, CVDPREVENT, COVER, flu, "
          "screening). Ashdene & Wolds, Ravensmoor ICB, its PCNs and practices are fictional.")
SCEN_TAB = 5   # Tableau what-if tiles show this uplift (percentage points); Power BI: slicer, default 5

# key, nav label, icon, banner title, banner subtitle
PAGES = [
    ("overview", "Overview", "home", "Population health overview",
     "36 GP practices in 8 primary care networks  \u00b7  access, long-term conditions, prevention and hospital use  \u00b7  latest month vs last year"),
    ("access", "Access", "calendar", "Access & appointments",
     "GP practice appointments by mode, staff type, time from booking and urgency (Appointments in General Practice)"),
    ("workforce", "Workforce", "people", "Workforce & capacity",
     "Full-time equivalent staff by group, ARRS roles employed by primary care networks, and patients per GP"),
    ("ltc", "Conditions", "heartpulse", "Long-term conditions",
     "QOF registers and in-year achievement: hypertension detection and control, diabetes, AF and respiratory reviews"),
    ("prevention", "Prevention", "shield", "Prevention & screening",
     "Childhood immunisations (COVER), seasonal flu uptake and cancer screening coverage by programme and network"),
    ("scenarios", "Scenarios", "sliders", "Scenarios & inequalities",
     "What-if: more hypertensive patients treated to target by March 2027  \u00b7  inequalities by practice deprivation"),
]
PAGE_NAMES = {"overview": "Overview", "access": "Access & Appointments", "workforce": "Workforce & Capacity",
              "ltc": "Long-Term Conditions", "prevention": "Prevention & Screening", "scenarios": "Scenarios & Inequalities"}

# KPI tiles: key, label (upper-case pill), icon, footnote
TILES = {
    "overview": [("ov_pop", "REGISTERED PATIENTS", "people", "36 practices \u00b7 8 PCNs"),
                 ("ov_appt", "APPOINTMENTS PER 1,000", "calendar", "In month \u00b7 practice appointments"),
                 ("ov_urg", "URGENT SEEN SAME DAY", "clock", "Clinically urgent \u00b7 target 90%"),
                 ("ov_bp", "BP TREATED TO TARGET", "heartpulse", "Hypertension \u00b7 ambition 80%"),
                 ("ov_mmr", "MMR1 AT 24 MONTHS", "syringe", "Rolling 12 months \u00b7 target 95%"),
                 ("ov_acsc", "ACSC ADMISSIONS", "hospital", "Per 1,000 a year \u00b7 lower is better")],
    "access": [("ac_appts", "APPOINTMENTS", "calendar", "In month \u00b7 all practice staff"),
               ("ac_same", "BOOKED SAME DAY", "clock", "Share of appointments"),
               ("ac_w2", "WITHIN 2 WEEKS", "week", "Of booking \u00b7 England 80.8%"),
               ("ac_urg", "URGENT SEEN SAME DAY", "stopwatch", "Clinically urgent \u00b7 target 90%"),
               ("ac_f2f", "FACE TO FACE", "stethoscope", "Including home visits"),
               ("ac_dna", "DID NOT ATTEND", "exit", "Local ambition 4% \u00b7 lower is better")],
    "workforce": [("wf_gp", "GP FTE PER 10,000", "stethoscope", "Fully qualified GPs"),
                  ("wf_ppg", "PATIENTS PER GP", "people", "Per GP FTE \u00b7 lower is better"),
                  ("wf_arrs", "ARRS ROLES", "pill", "FTE employed by PCNs"),
                  ("wf_nurse", "NURSE FTE PER 10,000", "plus", "Practice nurses"),
                  ("wf_apf", "APPOINTMENTS PER FTE", "gauge", "In month \u00b7 clinical staff"),
                  ("wf_total", "TOTAL WORKFORCE", "list", "FTE \u00b7 clinical and admin")],
    "ltc": [("lt_hyp", "HYPERTENSION PREVALENCE", "heartpulse", "Recorded \u00b7 all ages"),
            ("lt_det", "HYPERTENSION DETECTION", "percent", "Recorded vs expected"),
            ("lt_bp", "BP TREATED TO TARGET", "gauge", "Ambition 80% \u00b7 QOF in-year"),
            ("lt_dm", "DIABETES HBA1C 58 OR LESS", "drop", "mmol/mol \u00b7 QOF in-year"),
            ("lt_af", "AF ANTICOAGULATED", "pulse", "CHA2DS2-VASc 2+ \u00b7 target 95%"),
            ("lt_copd", "COPD REVIEWED", "clipboard", "Annual review \u00b7 QOF in-year")],
    "prevention": [("pv_6in1", "6-IN-1 AT 12 MONTHS", "child", "Rolling 12 months \u00b7 95%"),
                   ("pv_mmr1", "MMR1 AT 24 MONTHS", "syringe", "Rolling 12 months \u00b7 95%"),
                   ("pv_mmr2", "MMR2 AT 5 YEARS", "syringe", "Rolling 12 months \u00b7 95%"),
                   ("pv_flu", "FLU 65+ SEASON TO DATE", "shield", "Cumulative \u00b7 75% by March"),
                   ("pv_cerv", "CERVICAL 25 TO 49", "ribbon", "Coverage \u00b7 standard 80%"),
                   ("pv_bowel", "BOWEL 60 TO 74", "check", "Coverage \u00b7 benchmark 60%")],
    "scenarios": [("wi_bp", "BP TO TARGET \u00b7 MAR-27", "sliders", "Scenario vs no change"),
                  ("wi_extra", "EXTRA PATIENTS TO TARGET", "people", "By March 2027 \u00b7 scenario"),
                  ("wi_events", "STROKES & HEART ATTACKS", "heartpulse", "Avoided over 5 years \u00b7 NNT"),
                  ("eq_bp", "BP CONTROL GAP", "scales", "Q5 minus Q1, pts \u00b7 lower is better"),
                  ("eq_acsc", "ACSC RATIO Q1 TO Q5", "hospital", "Admission rates \u00b7 lower is better"),
                  ("eq_mmr", "MMR1 \u00b7 MOST DEPRIVED", "child", "IMD Q1 practices \u00b7 rolling 12m")],
}
TILE_FOOT_TABLEAU = {"wi_bp": f"{SCEN_TAB}-pt uplift vs no change", "wi_extra": f"{SCEN_TAB}-pt uplift by March 2027",
                     "wi_events": f"{SCEN_TAB}-pt uplift \u00b7 over 5 years"}

# cards: key, title, subtitle, (col, colspan, row, rowspan)
CARDS = {
    "overview": [("ov_trend", "Hypertension treated to target BP", "Monthly QOF in-year position  \u00b7  80% ambition, 75% in 3 years", (0, 7, 0, 1)),
                 ("ov_score", "Population health scorecard", "Latest month in view vs national standards", (7, 5, 0, 1)),
                 ("ov_appt", "Appointments per 1,000 patients", "Monthly  \u00b7  latest month highlighted", (0, 4, 1, 1)),
                 ("ov_imd", "ACSC admissions by deprivation", "Per 1,000 a year, 12 months to latest month  \u00b7  IMD quintile, highest highlighted", (4, 4, 1, 1)),
                 ("ov_story", "What the data says", "", (8, 4, 1, 1))],
    "access": [("ac_mode", "Appointments by mode", "Monthly  \u00b7  face to face, telephone, online / video, home visit", (0, 5, 0, 1)),
               ("ac_band", "Time from booking to appointment", "Selected period  \u00b7  share of appointments, 28+ days in red", (5, 4, 0, 1)),
               ("ac_pcn", "Booked within 2 weeks by PCN", "Latest month in view  \u00b7  lowest highlighted", (9, 3, 0, 2)),
               ("ac_dna", "Did not attend by time from booking", "Selected period  \u00b7  highest highlighted", (0, 5, 1, 1)),
               ("ac_story", "What the data says", "", (5, 4, 1, 1))],
    "workforce": [("wf_trend", "Clinical workforce by staff category", "Monthly FTE  \u00b7  GP, nurse, ARRS and other direct patient care", (0, 5, 0, 1)),
                  ("wf_role", "ARRS roles in primary care networks", "Latest month in view  \u00b7  FTE by role, largest highlighted", (5, 4, 0, 1)),
                  ("wf_pcn", "Patients per GP FTE by PCN", "Latest month in view  \u00b7  highest highlighted", (9, 3, 0, 2)),
                  ("wf_hcp", "Appointments by staff type", "Monthly  \u00b7  GP, nurse and other direct patient care", (0, 5, 1, 1)),
                  ("wf_story", "What the data says", "", (5, 4, 1, 1))],
    "ltc": [("lt_prev", "Recorded prevalence by condition", "Latest month in view  \u00b7  QOF register / list, largest highlighted", (0, 5, 0, 1)),
            ("lt_ind", "In-year achievement by indicator", "Latest month in view  \u00b7  QOF-style, lowest highlighted", (5, 4, 0, 1)),
            ("lt_prac", "BP treated to target by practice", "Latest month in view  \u00b7  12 lowest, lowest highlighted", (9, 3, 0, 2)),
            ("lt_det", "Hypertension detection", "Monthly  \u00b7  recorded / expected prevalence, BP case finding from Oct-25", (0, 5, 1, 1)),
            ("lt_story", "What the data says", "", (5, 4, 1, 1))],
    "prevention": [("pv_child", "Childhood immunisations", "Rolling 12 months of cohorts  \u00b7  target 95%", (0, 5, 0, 1)),
                   ("pv_flu", "Flu 65 and over, season to date", "Cumulative uptake by month of season  \u00b7  75% target", (5, 4, 0, 1)),
                   ("pv_pcn", "MMR1 at 24 months by PCN", "Rolling 12 months  \u00b7  lowest highlighted", (9, 3, 0, 2)),
                   ("pv_screen", "Cancer screening coverage", "Latest month in view  \u00b7  by programme, lowest highlighted", (0, 5, 1, 1)),
                   ("pv_story", "What the data says", "", (5, 4, 1, 1))],
    "scenarios": [("wi_curve", "Strokes and heart attacks avoided", "Modelled over 5 years  \u00b7  by extra pts treated to target by Mar-27", (0, 5, 0, 1)),
                  ("wi_path", "Projected BP control to March 2027", "Actual to Oct-26, then modelled  \u00b7  no change vs scenario", (5, 4, 0, 1)),
                  ("wi_table", "Scenario summary, March 2027", "Modelled  \u00b7  selected scenario highlighted", (9, 3, 0, 2)),
                  ("eq_imd", "BP treated to target by deprivation", "Latest month in view  \u00b7  practice IMD quintile, lowest highlighted", (0, 5, 1, 1)),
                  ("wi_story", "What the data says", "", (5, 4, 1, 1))],
}

AL, AP = F["appts"]["latest"], F["appts"]["py"]
LT, LP, L26 = F["ltc"]["latest"], F["ltc"]["py"], F["ltc"]["mar26"]
WL, WP, W0 = F["workforce"]["latest"], F["workforce"]["py"], F["workforce"]["apr24"]
CH, CP = F["childhood_r12"]["latest"], F["childhood_r12"]["py"]
SC = F["screening"]["latest"]
HO = F["hospital"]["ACSC emergency admissions"]
WI0, WIS, WI10 = F["whatif"]["0"], F["whatif"][str(SCEN_TAB)], F["whatif"]["10"]
HE = F["hub_effect"]
_top_role = next(iter(F["arrs_roles"]))
STORY = {
    "overview": [
        ("Blood pressure", f"{pc(LT['ind']['Hypertension'])} of {LT['hyp_register']:,} patients with hypertension are treated to target "
                           f"(England 68.7%). March 2026 reached {pc(L26['ind']['Hypertension'])}; the ambition is 80%."),
        ("Access", f"{pc(AL['urgent_same_day'])} of clinically urgent appointments were same day in {F['latest_month']}, up from "
                   f"{pc(AP['urgent_same_day'])} a year ago, but short of 90%."),
        ("Inequality", f"Practices in the most deprived fifth have {F['acsc_ratio_q1_q5']:.1f} times the ACSC admission rate of the "
                       f"least deprived, and {F['bp_gap_q5_q1_pts']:.0f} pts lower BP control."),
    ],
    "access": [
        ("Demand", f"{AL['appointments']:,} appointments in {F['latest_month']}, {AL['per_1000']:.0f} per 1,000 patients; "
                   f"{pc(AL['same_day'], 0)} were booked for the same day and {pc(AL['f2f'], 0)} were face to face."),
        ("Same-day hubs", f"In the three hub PCNs urgent same-day rose from {pc(HE['hub_before'], 0)} to {pc(HE['hub_after'], 0)} "
                          f"after Oct-25, against {pc(HE['other_before'], 0)} to {pc(HE['other_after'], 0)} elsewhere."),
        ("Waits and DNAs", f"{F['w2_lowest_pcn']} books the fewest within 2 weeks ({pc(F['w2_by_pcn'][F['w2_lowest_pcn']], 0)}). "
                           f"DNAs rise from {pc(F['dna_by_band']['Same day'])} same day to {pc(F['dna_by_band']['More than 28 days'])} at 28+ days."),
    ],
    "workforce": [
        ("GPs", f"{WL['gp_fte']:.0f} fully qualified GP FTE: {WL['patients_per_gp']:,.0f} patients each, down from "
                f"{W0['patients_per_gp']:,.0f} in Apr-24 (England 2,143)."),
        ("ARRS", f"PCNs employ {WL['arrs_fte']:.0f} FTE in ARRS roles, led by {_top_role.lower()}s "
                 f"({F['arrs_roles'][_top_role]:.0f} FTE). Physician associate numbers are falling."),
        ("Pressure points", f"{F['ppg_highest_pcn']} has the most patients per GP ({F['ppg_by_pcn'][F['ppg_highest_pcn']]:,.0f}). "
                            f"Each clinical FTE delivered about {F['appts_per_clinical_fte']:.0f} appointments in the month."),
    ],
    "ltc": [
        ("Finding hypertension", f"Recorded prevalence is {pc(LT['prev']['Hypertension'])}; about {pc(LT['hyp_detection'], 0)} of expected cases "
                                 f"are diagnosed, up from {pc(LP['hyp_detection'], 0)} after BP case finding began in Oct-25."),
        ("Control", f"BP to target {pc(LT['ind']['Hypertension'])} ({F['bp_practices_below_65']} practices under 65%); diabetes HbA1c "
                    f"{pc(LT['ind']['Diabetes'])}; AF anticoagulation {pc(LT['ind']['Atrial fibrillation'])}."),
        ("QOF cycle", "Achievement climbs to a March peak and resets in April, so compare a month with the same month last year."),
    ],
    "prevention": [
        ("Childhood", f"MMR1 at 24 months is {pc(CH['MMR1 at 24 months'])} and MMR2 at 5 years {pc(CH['MMR2 at 5 years'])}, both short of "
                      f"95%. {F['mmr1_lowest_pcn']} is lowest on MMR1 ({pc(F['mmr1_by_pcn'][F['mmr1_lowest_pcn']], 0)})."),
        ("Flu", f"{pc(F['flu65']['2026/27 to Oct'])} of over-65s were vaccinated by end of October, in line with last season "
                f"({pc(F['flu65']['2025/26 to Oct'])}); 2025/26 ended at {pc(F['flu65']['2025/26 final'])}."),
        ("Screening", f"Cervical 25-49 coverage {pc(SC['Cervical 25 to 49'])} vs the 80% standard; the gap between least and most "
                      f"deprived practices is {F['cervical_gap_pts']:.0f} pts."),
    ],
    "scenarios": [
        ("No change", f"On current trends BP control reaches {pc(WI0['bp_mar27'])} at the March 2027 QOF peak: short of the 75% "
                      f"three-year target ({F['uplift_for_75']:.0f} pts needed) and the 80% ambition."),
        ("Scenario", f"{SCEN_TAB} more pts treated to target ({WIS['extra']:,} patients) gives {pc(WIS['bp_mar27'])} and avoids about "
                     f"{WIS['events']:.0f} strokes and heart attacks over 5 years. 80% needs {F['uplift_for_80']:.0f} pts."),
        ("Inequalities", f"BP control is {F['bp_gap_q5_q1_pts']:.0f} pts lower in the most deprived practices, and MMR1 is "
                         f"{pc(F['mmr1_by_imd']['1'], 0)} there vs {pc(F['mmr1_by_imd']['5'], 0)} in the least deprived."),
    ],
}

# ---------------------------------------------------------------------------- layout (pixels)
LAYOUT = {
    "pbi": dict(W=1920, H=1080, rail=104, x0=124, x1=1896, banner=(16, 140), filters=(152, 214), tiles=(226, 376), grid=(392, 1042),
                gap=16, footer=1050, nav_y0=124, nav_h=100, emblem=56, title_px=36, sub_px=17, eyebrow_px=13,
                pill_px=12, tile_foot_px=12, card_title_px=17, card_sub_px=12.5, card_head=56, radius=14),
    "tab": dict(W=1600, H=1000, rail=96, x0=112, x1=1588, banner=(12, 108), filters=(118, 172), tiles=(182, 314), grid=(326, 966),
                gap=12, footer=972, nav_y0=104, nav_h=90, emblem=48, title_px=28, sub_px=14, eyebrow_px=11,
                pill_px=10.5, tile_foot_px=10.5, card_title_px=14.5, card_sub_px=11, card_head=46, radius=12),
}


def tile_rects(tool, n=6):
    L = LAYOUT[tool]
    w = (L["x1"] - L["x0"] - (n - 1) * L["gap"]) / n
    y0, y1 = L["tiles"]
    return [(round(L["x0"] + i * (w + L["gap"])), y0, round(L["x0"] + i * (w + L["gap"]) + w), y1) for i in range(n)]


def card_rect(tool, pos):
    L = LAYOUT[tool]
    c, cs, r, rs = pos
    gx, gy = L["gap"], L["gap"]
    cw = (L["x1"] - L["x0"] - 11 * gx) / 12
    y0, y1 = L["grid"]
    rh = (y1 - y0 - gy) / 2
    x = L["x0"] + c * (cw + gx)
    w = cs * cw + (cs - 1) * gx
    y = y0 + r * (rh + gy)
    h = rs * rh + (rs - 1) * gy
    return round(x), round(y), round(x + w), round(y + h)


def card_body(tool, pos, pad=10):
    """Area inside a card below its baked title/subtitle, for the live visual."""
    L = LAYOUT[tool]
    x0, y0, x1, y1 = card_rect(tool, pos)
    return x0 + pad, y0 + L["card_head"], x1 - pad, y1 - pad // 2 - 4


def tile_slots(tool, rect):
    """value box and delta box inside a KPI tile (pill + icon + footnote are baked into the background)."""
    x0, y0, x1, y1 = rect
    if tool == "pbi":
        return (x0 + 12, y0 + 46, x1 - 70, y0 + 100), (x0 + 12, y0 + 100, x1 - 8, y0 + 124)
    return (x0 + 8, y0 + 34, x1 - 52, y0 + 106), None


def nav_rects(tool):
    L = LAYOUT[tool]
    return [(0, L["nav_y0"] + i * L["nav_h"], L["rail"], L["nav_y0"] + (i + 1) * L["nav_h"]) for i in range(len(PAGES))]


def filter_rect(tool):
    L = LAYOUT[tool]
    return L["x0"], L["filters"][0], L["x1"], L["filters"][1]


# Tableau-specific card subtitles (Tableau highlights are static; what-if fixed scenario)
TAB_SUBTITLE = {
    "wi_path": f"Actual to Oct-26, then modelled  \u00b7  no change vs {SCEN_TAB}-pt uplift",
    "wi_table": f"Modelled  \u00b7  {SCEN_TAB}-pt scenario highlighted",
}
