"""Single source of truth for every DAX measure in the Ashdene & Wolds population health semantic model.

Each entry: (display_folder, name, DAX expression, format_string or None, description).
Used by build_semantic_model.py (TMDL _Measures table) and exported to powerbi/Model.dax.
KPI tiles use the 'latest month in view' convention of NHS board reports: the last month inside the current date
filter, compared with the same month a year earlier (helpers lm() / py() below). List sizes, workforce, QOF registers and
achievement, screening coverage and flu uptake are month-end positions (stocks), so their base measures take the last month
in the filter context. Childhood immunisations and hospital admission rates use the 12 months ending in that month (r12).
SYNTHETIC DATA - fictional practices and PCNs.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C  # noqa: E402
from palette import (NHS_GREEN, NHS_RED, NHS_WARM_YELLOW, NHS_MID_GREY, NHS_BLUE, GREY_BAR, NHS_DARK_BLUE, WHITE, TEXT,  # noqa: E402
                     NHS_DARK_GREY, TINT_BLUE)

PCT1 = "0.0%"
INT = "#,0"
DEC1 = "#,0.0"
DEC2 = "#,0.00"
M = []
SCEN_DEFAULT = 5
MAR27 = "DATE ( 2027, 3, 1 )"


def m(folder, name, dax, fmt=None, desc=""):
    M.append((folder, name, dax.strip("\n"), fmt, desc))


def lm(expr):
    return f"""
VAR e = EOMONTH ( MAX ( dim_date[date] ), 0 )
VAR s = EOMONTH ( e, -1 ) + 1
RETURN CALCULATE ( {expr}, REMOVEFILTERS ( dim_date ), dim_date[date] >= s, dim_date[date] <= e )"""


def py(expr):
    return f"""
VAR e = EOMONTH ( MAX ( dim_date[date] ), -12 )
VAR s = EOMONTH ( e, -1 ) + 1
RETURN CALCULATE ( {expr}, REMOVEFILTERS ( dim_date ), dim_date[date] >= s, dim_date[date] <= e )"""


def kpi(folder, name, base, fmt, kind, higher_is_better, unit=""):
    """Latest-month KPI + same month last year + delta label (arrow, pts/%/units) + better/worse colour."""
    m(folder, f"{name} (LM)", lm(f"[{base}]"), fmt, f"{base} in the latest month in view")
    m(folder, f"{name} (PY)", py(f"[{base}]"), fmt, f"{base} in the same month a year earlier")
    if kind == "pts":
        dlt, dfmt, suf = f"( [{name} (LM)] - [{name} (PY)] ) * 100", "0.0", " pts"
    elif kind == "pct":
        dlt, dfmt, suf = f"DIVIDE ( [{name} (LM)] - [{name} (PY)], [{name} (PY)] )", "0.0%", ""
    else:
        dlt, dfmt, suf = f"[{name} (LM)] - [{name} (PY)]", "#,0.0" if unit != " " else "#,0.00", unit
    m(folder, f"{name} Delta", f"IF ( ISBLANK ( [{name} (PY)] ) || ISBLANK ( [{name} (LM)] ), BLANK (), {dlt} )", None)
    good = ">= 0" if higher_is_better else "<= 0"
    m(folder, f"{name} Delta Label", f"""
VAR x = [{name} Delta]
RETURN IF ( ISBLANK ( x ), "no comparison", IF ( x >= 0, "\u25b2 ", "\u25bc " ) & FORMAT ( ABS ( x ), "{dfmt}" ) & "{suf} vs " & [PY Month Label] )""")
    m(folder, f"{name} Delta Colour", f"""
VAR x = [{name} Delta]
RETURN IF ( ISBLANK ( x ), "{NHS_MID_GREY}", IF ( x {good}, "{NHS_GREEN}", "{NHS_RED}" ) )""")


def stock(table, col, extra=""):
    """Month-end stock: value at the last month in the current filter context."""
    flt = f", {extra}" if extra else ""
    return f"""
VAR mx = CALCULATE ( MAX ( {table}[month_start] ) )
RETURN CALCULATE ( SUM ( {table}[{col}] ), {table}[month_start] = mx{flt} )"""




def r12(expr, table):
    """The 12 months ending in the last month in view (blank until 12 months of data exist)."""
    return f"""
VAR e = EOMONTH ( MAX ( dim_date[date] ), 0 )
VAR s = EOMONTH ( e, -12 ) + 1
VAR n = CALCULATE ( DISTINCTCOUNT ( {table}[month_start] ), REMOVEFILTERS ( dim_date ), dim_date[date] >= s, dim_date[date] <= e )
RETURN IF ( n = 12, CALCULATE ( {expr}, REMOVEFILTERS ( dim_date ), dim_date[date] >= s, dim_date[date] <= e ) )"""


def ratio_stock(table, num_col, den_col, extra=""):
    flt = f", {extra}" if extra else ""
    return f"""
VAR mx = CALCULATE ( MAX ( {table}[month_start] ){flt} )
RETURN DIVIDE ( CALCULATE ( SUM ( {table}[{num_col}] ), {table}[month_start] = mx{flt} ),
                CALCULATE ( SUM ( {table}[{den_col}] ), {table}[month_start] = mx{flt} ) )"""


# ---------------------------------------------------------------- 0 Context
F = "0 Context"
m(F, "Latest Month Label", 'FORMAT ( EOMONTH ( MAX ( dim_date[date] ), 0 ), "mmm yyyy" )', None, "Last month inside the date filter")
m(F, "PY Month Label", 'FORMAT ( EOMONTH ( MAX ( dim_date[date] ), -12 ), "mmm yy" )')
m(F, "Months in View", "DISTINCTCOUNT ( dim_date[month_start] )", INT)
m(F, "Data As At", '"Data to " & FORMAT ( MAX ( dim_date[date] ), "d mmm yyyy" ) & "  |  latest month " & [Latest Month Label]')

# ---------------------------------------------------------------- 1 Population & access
F = "1 Population & access"
A = "fact_appointments"
m(F, "Registered Patients", stock("fact_population", "patients"), INT, "Registered list at the last month in view")
m(F, "Patient Months", "SUM ( fact_population[patients] )", INT, "Registered list summed over the months in view (rate denominator)")
m(F, "Appointments", f"SUM ( {A}[appointments] )", INT, "Practice appointments (attended, DNA and unknown status)")
m(F, "Appointments per 1,000", "DIVIDE ( [Appointments], [Patient Months] ) * 1000", DEC1,
  "Appointments per 1,000 registered patients per month")
m(F, "Same Day %", f'DIVIDE ( CALCULATE ( [Appointments], dim_booking_band[booking_band] = "Same day" ), [Appointments] )', PCT1,
  "Booked and seen on the same day")
m(F, "Within 2 Weeks %", "DIVIDE ( CALCULATE ( [Appointments], dim_booking_band[within_2_weeks] = 1 ), [Appointments] )", PCT1,
  "Seen within 14 days of booking")
m(F, "Over 28 Days %", "DIVIDE ( CALCULATE ( [Appointments], dim_booking_band[over_28_days] = 1 ), [Appointments] )", PCT1)
m(F, "Face to Face %", "DIVIDE ( CALCULATE ( [Appointments], dim_appt_mode[is_face_to_face] = 1 ), [Appointments] )", PCT1,
  "Face-to-face and home-visit appointments")
m(F, "DNA Rate", f"DIVIDE ( SUM ( {A}[dna] ), [Appointments] )", PCT1, "Did not attend / all appointments")
m(F, "Urgent Same Day %", f'DIVIDE ( CALCULATE ( [Appointments], {A}[urgent] = 1, dim_booking_band[booking_band] = "Same day" ), '
  f"CALCULATE ( [Appointments], {A}[urgent] = 1 ) )", PCT1, "Clinically urgent appointments seen the same day (90% in 2026/27)")
m(F, "Appointment Share", "DIVIDE ( [Appointments], CALCULATE ( [Appointments], ALLSELECTED ( dim_booking_band ) ) )", PCT1,
  "Share of appointments in the selection (by booking band)")
m(F, "Urgent Same Day Target", "0.90", PCT1)
kpi(F, "Patients", "Registered Patients", INT, "pct", True)
kpi(F, "Appts", "Appointments", INT, "pct", True)
kpi(F, "Appts per 1000", "Appointments per 1,000", DEC1, "abs", True, " ")
kpi(F, "Same Day", "Same Day %", PCT1, "pts", True)
kpi(F, "Within 2w", "Within 2 Weeks %", PCT1, "pts", True)
kpi(F, "Urgent Same Day", "Urgent Same Day %", PCT1, "pts", True)
kpi(F, "F2F", "Face to Face %", PCT1, "pts", True)
kpi(F, "DNA", "DNA Rate", PCT1, "pts", False)

# ---------------------------------------------------------------- 2 Workforce
F = "2 Workforce"
WF = "fact_workforce"
m(F, "FTE", stock(WF, "fte"), DEC1, "Full-time equivalent staff at the last month in view")
m(F, "GP FTE", 'CALCULATE ( [FTE], dim_staff_group[staff_group] = "GP (fully qualified)" )', DEC1, "Fully qualified GPs (excludes GPs in training)")
m(F, "Nurse FTE", 'CALCULATE ( [FTE], dim_staff_group[staff_category] = "Nurse" )', DEC1)
m(F, "ARRS FTE", "CALCULATE ( [FTE], dim_staff_group[arrs_funded] = 1 )", DEC1, "Additional Roles Reimbursement Scheme staff employed by PCNs")
m(F, "Clinical FTE", "CALCULATE ( [FTE], dim_staff_group[is_clinical] = 1 )", DEC1)
m(F, "GP FTE per 10,000", "DIVIDE ( [GP FTE], [Registered Patients] ) * 10000", DEC2)
m(F, "Patients per GP FTE", "DIVIDE ( [Registered Patients], [GP FTE] )", INT, "Registered patients per fully qualified GP FTE")
m(F, "Nurse FTE per 10,000", "DIVIDE ( [Nurse FTE], [Registered Patients] ) * 10000", DEC2)
m(F, "Appointments per Clinical FTE", f"DIVIDE ( DIVIDE ( [Appointments], DISTINCTCOUNT ( {A}[month_start] ) ), [Clinical FTE] )", DEC1,
  "Appointments a month per clinical FTE (latest FTE)")
kpi(F, "GP per 10k", "GP FTE per 10,000", DEC2, "abs", True, " ")
kpi(F, "Patients per GP", "Patients per GP FTE", INT, "pct", False)
kpi(F, "ARRS", "ARRS FTE", DEC1, "pct", True)
kpi(F, "Nurse per 10k", "Nurse FTE per 10,000", DEC2, "abs", True, " ")
kpi(F, "Appts per FTE", "Appointments per Clinical FTE", DEC1, "pct", True)
kpi(F, "Total FTE", "FTE", DEC1, "pct", True)

# ---------------------------------------------------------------- 3 Long-term conditions
F = "3 Long-term conditions"
Q = "fact_ltc"
m(F, "Register", stock(Q, "register"), INT, "Patients on the QOF register at the last month in view")
m(F, "Recorded Prevalence", ratio_stock(Q, "register", "list_denominator"), "0.00%", "Register / relevant list (all ages or 18+)")
m(F, "Indicator Achievement", ratio_stock(Q, "ind_numerator", "ind_denominator"), PCT1, "QOF-style in-year indicator: numerator / denominator")
m(F, "HYP Prevalence", 'CALCULATE ( [Recorded Prevalence], dim_condition[condition_code] = "HYP" )', "0.00%")
m(F, "HYP Register", 'CALCULATE ( [Register], dim_condition[condition_code] = "HYP" )', INT)
m(F, "HYP Expected Prevalence", 'CALCULATE ( ' + ratio_stock(Q, "expected_register", "list_denominator").strip() + ', dim_condition[condition_code] = "HYP" )',
  "0.00%", "Modelled expected prevalence of hypertension")
m(F, "HYP Detection", 'CALCULATE ( ' + ratio_stock(Q, "register", "expected_register").strip() + ', dim_condition[condition_code] = "HYP" )', PCT1,
  "Recorded / expected hypertension prevalence")
m(F, "BP to Target %", 'CALCULATE ( [Indicator Achievement], dim_condition[condition_code] = "HYP" )', PCT1,
  "Hypertension: treated to target BP (140/90 under 80; 150/90 aged 80+)")
m(F, "Diabetes HbA1c %", 'CALCULATE ( [Indicator Achievement], dim_condition[condition_code] = "DM" )', PCT1, "Diabetes: HbA1c 58 mmol/mol or less")
m(F, "AF Anticoagulated %", 'CALCULATE ( [Indicator Achievement], dim_condition[condition_code] = "AF" )', PCT1,
  "Atrial fibrillation, CHA2DS2-VASc 2+: on anticoagulation")
m(F, "COPD Review %", 'CALCULATE ( [Indicator Achievement], dim_condition[condition_code] = "COPD" )', PCT1)
m(F, "BP Ambition", "0.80", PCT1)
m(F, "BP MSF Target", "0.75", PCT1)
m(F, "BP to Target (12 lowest)", """
VAR v = [BP to Target %]
VAR rk = RANKX ( ALLSELECTED ( dim_practice[practice_short] ), [BP to Target %], , ASC, SKIP )
RETURN IF ( NOT ISBLANK ( v ) && rk <= 12, v )""", PCT1, "BP to target for the 12 lowest practices in the selection")
kpi(F, "HYP Prev", "HYP Prevalence", "0.00%", "pts", True)
kpi(F, "HYP Detect", "HYP Detection", PCT1, "pts", True)
kpi(F, "BP", "BP to Target %", PCT1, "pts", True)
kpi(F, "HbA1c", "Diabetes HbA1c %", PCT1, "pts", True)
kpi(F, "AF", "AF Anticoagulated %", PCT1, "pts", True)
kpi(F, "COPD", "COPD Review %", PCT1, "pts", True)

# ---------------------------------------------------------------- 4 Prevention
F = "4 Prevention"
VX = "fact_vaccination"
SC_ = "fact_screening"
m(F, "Childhood Coverage %", f"DIVIDE ( CALCULATE ( SUM ( {VX}[vaccinated] ), {VX}[is_flu] = 0 ), CALCULATE ( SUM ( {VX}[eligible] ), {VX}[is_flu] = 0 ) )",
  PCT1, "Children in the cohorts reaching the age who were vaccinated (COVER-style)")
m(F, "Childhood Coverage R12", r12("[Childhood Coverage %]", VX), PCT1, "Childhood coverage over the 12 months of cohorts ending in the month")
for nm, prog in (("6-in-1 R12", "6-in-1 at 12 months"), ("MMR1 R12", "MMR1 at 24 months"), ("MMR2 R12", "MMR2 at 5 years")):
    m(F, nm, f'CALCULATE ( [Childhood Coverage R12], dim_programme[programme] = "{prog}" )', PCT1, f"{prog}, rolling 12 months")
m(F, "Flu Uptake %", f"DIVIDE ( SUM ( {VX}[vaccinated] ), SUM ( {VX}[eligible] ) )", PCT1, "Cumulative season-to-date uptake (use with season month)")
m(F, "Flu 65 Uptake %", 'CALCULATE ( [Flu Uptake %], dim_programme[programme] = "Flu 65 and over" )', PCT1,
  "Flu 65 and over: cumulative uptake (by season and month of season)")
m(F, "Flu 65 Season to Date", 'CALCULATE ( ' + ratio_stock(VX, "vaccinated", "eligible").strip() + ', dim_programme[programme] = "Flu 65 and over" )',
  PCT1, "Flu 65 and over: cumulative uptake at the last month in view")
m(F, "Flu 65 Final 2025/26", f'CALCULATE ( [Flu Uptake %], REMOVEFILTERS ( dim_date ), dim_programme[programme] = "Flu 65 and over", '
  f'{VX}[season] = "2025/26", {VX}[season_month_num] = 7 )', PCT1, "End-of-season uptake, 2025/26")
m(F, "Screening Coverage %", ratio_stock(SC_, "screened", "eligible"), PCT1, "Adequately screened within the programme interval / eligible")
for nm, prog in (("Cervical 25-49 %", "Cervical 25 to 49"), ("Breast 53-70 %", "Breast 53 to 70"), ("Bowel 60-74 %", "Bowel 60 to 74")):
    m(F, nm, f'CALCULATE ( [Screening Coverage %], dim_programme[programme] = "{prog}" )', PCT1)
m(F, "Vaccination Target", "0.95", PCT1)
m(F, "Flu Target", "0.75", PCT1)
kpi(F, "6in1", "6-in-1 R12", PCT1, "pts", True)
kpi(F, "MMR1", "MMR1 R12", PCT1, "pts", True)
kpi(F, "MMR2", "MMR2 R12", PCT1, "pts", True)
kpi(F, "Flu65", "Flu 65 Season to Date", PCT1, "pts", True)
kpi(F, "Cervical", "Cervical 25-49 %", PCT1, "pts", True)
kpi(F, "Breast", "Breast 53-70 %", PCT1, "pts", True)
kpi(F, "Bowel", "Bowel 60-74 %", PCT1, "pts", True)

# ---------------------------------------------------------------- 5 Hospital use
F = "5 Hospital use"
HS = "fact_hospital"
m(F, "Hospital Events", f"SUM ( {HS}[events] )", INT)
m(F, "ACSC Admissions", f'CALCULATE ( [Hospital Events], {HS}[category] = "ACSC emergency admissions" )', INT,
  "Emergency admissions for chronic ambulatory care sensitive conditions")
m(F, "ACSC per 1,000", "DIVIDE ( [ACSC Admissions], [Patient Months] ) * 1000 * 12", DEC2, "ACSC admissions per 1,000 patients a year (annualised)")
m(F, "Emergency per 1,000", f'DIVIDE ( CALCULATE ( [Hospital Events], {HS}[category] = "Emergency admissions" ), [Patient Months] ) * 1000 * 12', DEC1)
m(F, "A&E per 1,000", f'DIVIDE ( CALCULATE ( [Hospital Events], {HS}[category] = "A&E attendances" ), [Patient Months] ) * 1000 * 12', DEC1)
m(F, "ACSC per 1,000 R12", r12("[ACSC per 1,000]", HS), DEC2, "ACSC admissions per 1,000 a year, 12 months ending in the month")
kpi(F, "ACSC", "ACSC per 1,000 R12", DEC2, "abs", False, " ")

# ---------------------------------------------------------------- 6 Scenarios & inequalities
F = "6 Scenarios & inequalities"
WI = "fact_whatif"
m(F, "BP Uplift Value", f"SELECTEDVALUE ( 'BP Uplift'[BP Uplift (pts)], {SCEN_DEFAULT} )", DEC1,
  "What-if: extra percentage points of hypertensive patients treated to target by March 2027")
for nm, k in (("scenario", "[BP Uplift Value]"), ("no change", "0")):
    m(F, f"WI BP Mar-27 ({nm})", f"VAR k = {k} RETURN CALCULATE ( DIVIDE ( SUM ( {WI}[treated_scenario] ), SUM ( {WI}[hyp_denominator] ) ), "
      f"{WI}[bp_uplift] = k, {WI}[month_start] = {MAR27} )", PCT1)
    m(F, f"WI Path BP ({nm})", f"VAR k = {k} RETURN CALCULATE ( DIVIDE ( SUM ( {WI}[treated_scenario] ), SUM ( {WI}[hyp_denominator] ) ), {WI}[bp_uplift] = k )", PCT1)
m(F, "WI Extra Patients (scenario)", f"VAR k = [BP Uplift Value] RETURN CALCULATE ( SUM ( {WI}[extra_treated] ), {WI}[bp_uplift] = k, {WI}[month_start] = {MAR27} )", INT,
  "Extra patients treated to target in March 2027 vs no change")
m(F, "WI Events Avoided (scenario)", f"VAR k = [BP Uplift Value] RETURN CALCULATE ( SUM ( {WI}[strokes_avoided_5y] ) + SUM ( {WI}[mi_avoided_5y] ), {WI}[bp_uplift] = k, "
  f"{WI}[month_start] = {MAR27} )", DEC1, "Strokes (1 per 67 treated) and heart attacks (1 per 100) avoided over 5 years")
m(F, "WI Curve Events", f"CALCULATE ( SUM ( {WI}[strokes_avoided_5y] ) + SUM ( {WI}[mi_avoided_5y] ), {WI}[month_start] = {MAR27} )", DEC1)
m(F, "WI Curve Strokes", f"CALCULATE ( SUM ( {WI}[strokes_avoided_5y] ), {WI}[month_start] = {MAR27} )", DEC1)
m(F, "WI Curve MIs", f"CALCULATE ( SUM ( {WI}[mi_avoided_5y] ), {WI}[month_start] = {MAR27} )", DEC1)
m(F, "WI Curve BP %", f"CALCULATE ( DIVIDE ( SUM ( {WI}[treated_scenario] ), SUM ( {WI}[hyp_denominator] ) ), {WI}[month_start] = {MAR27} )", PCT1)
m(F, "WI Curve Extra", f"CALCULATE ( SUM ( {WI}[extra_treated] ), {WI}[month_start] = {MAR27} )", INT)
m(F, "WI BP Change Label", """
VAR x = ( [WI BP Mar-27 (scenario)] - [WI BP Mar-27 (no change)] ) * 100
RETURN IF ( ISBLANK ( x ), BLANK (), "\u25b2 " & FORMAT ( x, "0.0" ) & " pts vs no change (" & FORMAT ( [WI BP Mar-27 (no change)], "0.0%" ) & ")" )""")
m(F, "WI Extra Change Label", '"\u25b2 at " & FORMAT ( [BP Uplift Value], "0" ) & " pts uplift vs no change"')
m(F, "WI Strokes (scenario)", f"VAR k = [BP Uplift Value] RETURN CALCULATE ( SUM ( {WI}[strokes_avoided_5y] ), {WI}[bp_uplift] = k, {WI}[month_start] = {MAR27} )", DEC1)
m(F, "WI MIs (scenario)", f"VAR k = [BP Uplift Value] RETURN CALCULATE ( SUM ( {WI}[mi_avoided_5y] ), {WI}[bp_uplift] = k, {WI}[month_start] = {MAR27} )", DEC1)
m(F, "WI Events Change Label", 'FORMAT ( [WI Strokes (scenario)], "0" ) & " strokes + " & FORMAT ( [WI MIs (scenario)], "0" ) & " heart attacks"')
for nm in ("WI BP", "WI Extra", "WI Events"):
    m(F, f"{nm} Change Colour", f'IF ( [BP Uplift Value] > 0, "{NHS_GREEN}", "{NHS_MID_GREY}" )')
m(F, "EQ BP Q1", "CALCULATE ( [BP to Target %], dim_practice[imd_quintile] = 1 )", PCT1)
m(F, "EQ BP Q5", "CALCULATE ( [BP to Target %], dim_practice[imd_quintile] = 5 )", PCT1)
m(F, "EQ BP Gap (pts)", "( [EQ BP Q5] - [EQ BP Q1] ) * 100", DEC1, "BP to target: least minus most deprived quintile, percentage points")
m(F, "EQ ACSC Ratio", "DIVIDE ( CALCULATE ( [ACSC per 1,000 R12], dim_practice[imd_quintile] = 1 ), CALCULATE ( [ACSC per 1,000 R12], dim_practice[imd_quintile] = 5 ) )",
  DEC2, "ACSC admission rate in the most deprived quintile / least deprived")
m(F, "EQ MMR1 Q1", "CALCULATE ( [MMR1 R12], dim_practice[imd_quintile] = 1 )", PCT1, "MMR1 at 24 months in the most deprived quintile")
kpi(F, "EQ BP Gap", "EQ BP Gap (pts)", DEC1, "abs", False, " pts")
kpi(F, "EQ ACSC", "EQ ACSC Ratio", DEC2, "abs", False, " ")
kpi(F, "EQ MMR1", "EQ MMR1 Q1", PCT1, "pts", True)

# ---------------------------------------------------------------- 7 Scorecard
F = "7 Scorecard"
m(F, "Scorecard Actual Value", """
SWITCH ( SELECTEDVALUE ( ref_targets[kpi_order] ),
    1, [BP (LM)], 2, [Urgent Same Day (LM)], 3, [6in1 (LM)], 4, [MMR1 (LM)], 5, [MMR2 (LM)],
    6, [Flu 65 Final 2025/26], 7, [Cervical (LM)], 8, [Breast (LM)], 9, [Bowel (LM)], 10, [AF (LM)] )""", None)
m(F, "Scorecard Actual", 'VAR x = [Scorecard Actual Value] RETURN IF ( ISBLANK ( x ), BLANK (), FORMAT ( x, "0.0%" ) )')
m(F, "Scorecard Target", 'FORMAT ( SELECTEDVALUE ( ref_targets[target] ), "0%" )')
m(F, "Scorecard Gap", """
VAR x = [Scorecard Actual Value]
VAR t = SELECTEDVALUE ( ref_targets[target] )
VAR hib = SELECTEDVALUE ( ref_targets[polarity] ) = "Higher"
RETURN IF ( ISBLANK ( x ), BLANK (), IF ( hib, x - t, t - x ) * 100 )""", "+0.0;-0.0", "Better (+) or worse (-) than target, percentage points")
m(F, "Scorecard Status", """
VAR g = [Scorecard Gap]
RETURN IF ( ISBLANK ( g ), BLANK (), IF ( g >= 0, "On target", IF ( g >= -3, "Close", "Off target" ) ) )""",
  None, "On target; Close = within 3 pts; Off target")
m(F, "Scorecard Colour", f"""
SWITCH ( [Scorecard Status], "On target", "{NHS_GREEN}", "Close", "{NHS_WARM_YELLOW}", "Off target", "{NHS_RED}", "{WHITE}" )""")
m(F, "Scorecard Font Colour", f'IF ( [Scorecard Status] = "Close", "{TEXT}", "{WHITE}" )')

# ---------------------------------------------------------------- 8 Formatting helpers
F = "8 Formatting"


def hi_lo(name, measure, column, mode, desc=""):
    agg = "MINX" if mode == "min" else "MAXX"
    m(F, name, f"""
VAR t = [{measure}]
VAR x = {agg} ( ALLSELECTED ( {column} ), [{measure}] )
RETURN IF ( t = x, "{NHS_BLUE}", "{GREY_BAR}" )""", None, desc)


m(F, "Latest Month Colour", f"""
VAR mth = MAX ( dim_date[month_start] )
VAR lmx = CALCULATE ( MAX ( dim_date[month_start] ), ALLSELECTED ( dim_date ) )
RETURN IF ( mth = lmx, "{NHS_BLUE}", "{GREY_BAR}" )""", None, "Latest month in view NHS Blue, other months grey")
m(F, "Band Colour", f"""
VAR o = MIN ( dim_booking_band[band_order] )
RETURN IF ( o = 1, "{NHS_BLUE}", IF ( o = 7, "{NHS_RED}", "{GREY_BAR}" ) )""", None, "Same day NHS Blue, more than 28 days red (long wait)")
hi_lo("IMD ACSC Colour", "ACSC per 1,000 R12", "dim_practice[imd_label]", "max", "Highest ACSC admission rate")
hi_lo("PCN Within 2w Colour", "Within 2 Weeks %", "dim_pcn[pcn_short]", "min", "Lowest PCN")
hi_lo("Band DNA Colour", "DNA Rate", "dim_booking_band[band_short]", "max", "Highest DNA rate")
hi_lo("Role Colour", "ARRS FTE", "dim_staff_group[staff_group]", "max", "Largest ARRS role")
hi_lo("PCN PPG Colour", "Patients per GP FTE", "dim_pcn[pcn_short]", "max", "Most patients per GP")
hi_lo("Condition Prev Colour", "Recorded Prevalence", "dim_condition[condition]", "max", "Highest recorded prevalence")
hi_lo("Indicator Colour", "Indicator Achievement", "dim_condition[indicator_label]", "min", "Lowest achievement")
hi_lo("Practice BP Colour", "BP to Target (12 lowest)", "dim_practice[practice_short]", "min", "Lowest practice")
hi_lo("PCN MMR1 Colour", "MMR1 R12", "dim_pcn[pcn_short]", "min", "Lowest PCN")
hi_lo("Screening Colour", "Screening Coverage %", "dim_programme[programme]", "min", "Lowest coverage")
hi_lo("IMD BP Colour", "BP to Target %", "dim_practice[imd_label]", "min", "Lowest quintile")
m(F, "WI Curve Colour", f"""
VAR k = MAX ( {WI}[bp_uplift] )
RETURN IF ( k = [BP Uplift Value], "{NHS_BLUE}", IF ( k = 0, "{NHS_DARK_GREY}", "{GREY_BAR}" ) )""", None,
  "Selected scenario NHS Blue, no change dark grey, other scenarios grey")
m(F, "WI Row Colour", f'IF ( MAX ( {WI}[bp_uplift] ) = [BP Uplift Value], "{TINT_BLUE}", "{WHITE}" )')
m(F, "Scorecard Gap Colour", f'IF ( [Scorecard Gap] >= 0, "{NHS_GREEN}", "{NHS_RED}" )')

if __name__ == "__main__":
    print(len(M), "measures")
