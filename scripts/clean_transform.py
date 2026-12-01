"""Clean the raw extracts (data/raw) into the star schema used by Power BI and Tableau (data/processed).

Every data-quality rule below is counted and written to docs/05_data_quality_report.md:
  All sources   retired practice code (Mill Lane Surgery, merged Apr 2025) restated to the successor practice
  Appointments  month text (OCT2026) -> date | appointment mode and booking band labels in inconsistent forms | resubmitted rows
  Workforce     negative FTE (sign keyed wrongly) | missing monthly return (carried forward, flagged as estimated)
  QOF           indicator numerator larger than denominator (capped and flagged)
  Hospital use  activity not matched to a registered practice (excluded)
SYNTHETIC DATA - fictional practices and PCNs.
"""
import os

import numpy as np
import pandas as pd

import config as C

os.makedirs(C.PROC, exist_ok=True)
R = lambda n: os.path.join(C.RAW, n + ".csv.gz")  # noqa: E731
DQ = []
OLD, NEW = C.MERGER[0], C.MERGER[1]


def dq(source, rule, n, action):
    DQ.append((source, rule, int(n), action))


def out(df, name):
    df.to_csv(os.path.join(C.PROC, name + ".csv"), index=False)
    print(f"  {name}: {len(df):,} rows x {df.shape[1]}")


def merge_code(df, col, source):
    n = int((df[col] == OLD).sum())
    df[col] = df[col].replace({OLD: NEW})
    dq(source, f"Rows under retired practice code {OLD} (Mill Lane Surgery, merged into {NEW} Millbeck Health Centre on 1 Apr 2025)",
       n, "Restated to the successor practice for all months, as NHS England does for merged practices")
    return df


START, END = pd.Timestamp(C.START), pd.Timestamp(C.END)

# ------------------------------------------------------------------ dimensions
d = pd.DataFrame({"date": pd.date_range(START, END)})
d["fy_start_year"] = np.where(d.date.dt.month >= 4, d.date.dt.year, d.date.dt.year - 1)
d["financial_year"] = d.fy_start_year.astype(str) + "/" + ((d.fy_start_year + 1) % 100).astype(str).str.zfill(2)
d["fy_month_num"] = (d.date.dt.month - 4) % 12 + 1
d["fy_quarter"] = "Q" + ((d.fy_month_num - 1) // 3 + 1).astype(str)
d["fy_year_quarter"] = d.financial_year + " " + d.fy_quarter
d["month_start"] = d.date.dt.to_period("M").dt.start_time
d["year_month"] = d.date.dt.strftime("%Y-%m")
d["month_label"] = d.date.dt.strftime("%b-%y")
d["month_name"] = d.date.dt.strftime("%b")
d["year"] = d.date.dt.year
d["day_of_week"] = d.date.dt.strftime("%a")
d["day_of_week_num"] = d.date.dt.dayofweek + 1
d["is_bank_holiday"] = d.date.isin(pd.to_datetime(C.BANK_HOLIDAYS)).astype(int)
d["is_weekend"] = (d.date.dt.dayofweek >= 5).astype(int)
d["is_working_day"] = ((d.is_weekend == 0) & (d.is_bank_holiday == 0)).astype(int)
d["month_index"] = (d.date.dt.year - START.year) * 12 + d.date.dt.month - START.month + 1
for c in ("date", "month_start"):
    d[c] = d[c].dt.date
out(d, "dim_date")

pcn = pd.DataFrame([p[:6] for p in C.PCNS], columns=["pcn_id", "pcn_name", "pcn_short", "setting", "latitude", "longitude"])
pcn["pcn_order"] = range(1, len(pcn) + 1)
pcn["same_day_hub"] = pcn.pcn_id.isin(["P01", "P03", "P05"]).astype(int)
out(pcn, "dim_pcn")

reg = pd.read_csv(os.path.join(C.RAW, "practice_register.csv"))
reg = reg[reg.practice_code != OLD].rename(columns={"lat": "latitude", "lon": "longitude"})
IMD = {1: "Q1 most deprived", 2: "Q2", 3: "Q3", 4: "Q4", 5: "Q5 least deprived"}
reg["imd_label"] = reg.imd_quintile.map(IMD)
reg["core20"] = (reg.imd_quintile == 1).astype(int)
reg = reg.merge(pcn[["pcn_id", "pcn_short", "pcn_order"]], on="pcn_id")
reg["practice_short"] = reg.practice_name.str.replace(" Medical Centre", " MC").str.replace(" Health Centre", " HC").str.replace(
    " Medical Practice", "").str.replace(" Surgery", "").str.replace(" Practice", "")
reg = reg.sort_values(["pcn_order", "practice_code"])
reg["practice_order"] = range(1, len(reg) + 1)
for c in ("latitude", "longitude"):
    reg[c] = reg[c].round(4)

ls = pd.read_csv(R("practice_list_size"))
ls = merge_code(ls, "PRACTICE_CODE", "List size")
ls["month_start"] = pd.to_datetime(ls.EXTRACT_DATE).dt.date
pop = ls.groupby(["month_start", "PRACTICE_CODE", "AGE_BAND"], as_index=False).NUMBER_OF_PATIENTS.sum()
pop.columns = ["month_start", "practice_code", "age_band", "patients"]
latest = pop[pop.month_start == pop.month_start.max()].groupby("practice_code").patients.sum()
reg["list_size_latest"] = reg.practice_code.map(latest).astype(int)
out(reg[["practice_code", "practice_name", "practice_short", "pcn_id", "pcn_short", "imd_quintile", "imd_label", "core20", "setting",
         "latitude", "longitude", "list_size_latest", "practice_order"]], "dim_practice")
out(pd.DataFrame({"age_band": C.AGE_BANDS, "age_order": range(1, 7),
                  "age_group": ["Children 0-17", "Children 0-17", "Adults 18-64", "Adults 18-64", "65 and over", "65 and over"]}), "dim_age_band")
out(pd.DataFrame({"appt_mode": [m for m, _ in C.MODES], "mode_order": range(1, 6), "is_face_to_face": [1, 0, 0, 1, 0]}), "dim_appt_mode")
out(pd.DataFrame({"hcp_type": [h for h, _ in C.HCP], "hcp_order": range(1, 4)}), "dim_hcp_type")
out(pd.DataFrame({"booking_band": [b[0] for b in C.BANDS], "band_order": [b[1] for b in C.BANDS],
                  "within_2_weeks": [1, 1, 1, 1, 0, 0, 0], "over_28_days": [0, 0, 0, 0, 0, 0, 1],
                  "band_short": ["Same day", "1 day", "2-7 days", "8-14 days", "15-21 days", "22-28 days", "28+ days"]}), "dim_booking_band")
sg = pd.DataFrame([s[:4] for s in C.STAFF], columns=["staff_group", "staff_category", "per10k", "arrs_funded"]).drop(columns="per10k")
sg["staff_order"] = range(1, len(sg) + 1)
sg["is_clinical"] = (~sg.staff_category.isin(["Admin / non-clinical"])).astype(int)
out(sg, "dim_staff_group")
cond = pd.DataFrame([(c[0], c[1], c[3], c[6] or "") for c in C.CONDITIONS], columns=["condition_code", "condition", "denominator_basis", "indicator"])
cond["condition_order"] = range(1, len(cond) + 1)
cond["has_indicator"] = (cond.indicator != "").astype(int)
cond["indicator_label"] = np.where(cond.has_indicator == 1, cond.condition + ": " + cond.indicator, "")
out(cond, "dim_condition")
TGT = {"6-in-1 at 12 months": .95, "MMR1 at 24 months": .95, "MMR2 at 5 years": .95, "Flu 65 and over": .75,
       "Flu under 65 at risk": .55, "Flu 2 to 3 years": .50, "Cervical 25 to 49": .80, "Cervical 50 to 64": .80,
       "Breast 53 to 70": .70, "Bowel 60 to 74": .60}
prog = [(v[0], "Vaccination", v[1]) for v in C.VACCS] + [(s[0], "Screening", s[1] + " screening") for s in C.SCREENS]
prog = pd.DataFrame(prog, columns=["programme", "programme_type", "programme_group"])
prog["programme_order"] = range(1, len(prog) + 1)
prog["target"] = prog.programme.map(TGT)
out(prog, "dim_programme")
out(pop, "fact_population")

# ------------------------------------------------------------------ appointments
ap = pd.read_csv(R("gp_appointments"))
ap = merge_code(ap, "GP_CODE", "Appointments")
n = len(ap)
ap["month_start"] = pd.to_datetime(ap.APPOINTMENT_MONTH, format="%b%Y").dt.date
dq("Appointments", "APPOINTMENT_MONTH held as text (e.g. OCT2026)", n, "Parsed to the first day of the month")
m_alias = {"Video Conference/Online": "Online / video", "Face-to-Face": "Face to face"}
dq("Appointments", "Appointment mode under local aliases ('Face-to-Face', 'Video Conference/Online')", ap.APPT_MODE.isin(m_alias).sum(),
   "Mapped to the national categories")
ap["APPT_MODE"] = ap.APPT_MODE.replace(m_alias)
canon = {b[0].lower(): b[0] for b in C.BANDS}
bad = ~ap.TIME_BETWEEN_BOOK_AND_APPT.isin(canon.values())
dq("Appointments", "Booking-to-appointment band in inconsistent case ('2 to 7 Days')", bad.sum(), "Normalised to the published band labels")
ap["TIME_BETWEEN_BOOK_AND_APPT"] = ap.TIME_BETWEEN_BOOK_AND_APPT.str.lower().map(canon)
keys = ["month_start", "GP_CODE", "APPT_MODE", "HCP_TYPE", "TIME_BETWEEN_BOOK_AND_APPT", "URGENCY", "APPT_STATUS"]
dups = ap.duplicated(keep="first") & (ap.GP_CODE == "X80402")
dq("Appointments", "Rows resubmitted in full by one practice (X80402, January 2026)", dups.sum(), "Exact duplicates dropped")
ap = ap[~dups]
a = ap.pivot_table(index=keys[:-1], columns="APPT_STATUS", values="COUNT_OF_APPOINTMENTS", aggfunc="sum", fill_value=0).reset_index()
a.columns.name = None
a = a.rename(columns={"GP_CODE": "practice_code", "APPT_MODE": "appt_mode", "HCP_TYPE": "hcp_type", "TIME_BETWEEN_BOOK_AND_APPT": "booking_band",
                      "URGENCY": "urgency", "Attended": "attended", "DNA": "dna", "Unknown": "unknown_status"})
a["appointments"] = a.attended + a.dna + a.unknown_status
a["urgent"] = (a.urgency == "Urgent").astype(int)
out(a[["month_start", "practice_code", "appt_mode", "hcp_type", "booking_band", "urgency", "urgent", "appointments", "attended", "dna",
       "unknown_status"]], "fact_appointments")

# ------------------------------------------------------------------ workforce
wf = pd.read_csv(R("gp_workforce"))
wf = merge_code(wf, "PRACTICE_CODE", "Workforce")
neg = wf.FTE < 0
dq("Workforce", "Negative FTE (sign keyed wrongly)", neg.sum(), "Absolute value taken")
wf["FTE"] = wf.FTE.abs()
wf["month_start"] = pd.to_datetime(wf.MONTH).dt.date
wf = wf.groupby(["month_start", "PRACTICE_CODE", "STAFF_GROUP"], as_index=False).FTE.sum()
grid = pd.MultiIndex.from_product([sorted(wf.month_start.unique()), reg.practice_code, sg.staff_group],
                                  names=["month_start", "PRACTICE_CODE", "STAFF_GROUP"]).to_frame(index=False)
wf = grid.merge(wf, how="left")
miss = wf.FTE.isna()
dq("Workforce", "Monthly workforce return missing (X80602, June 2025)", miss.sum(), "Previous month carried forward; is_estimated = 1")
wf = wf.sort_values(["PRACTICE_CODE", "STAFF_GROUP", "month_start"])
wf["is_estimated"] = miss.astype(int)
wf["FTE"] = wf.groupby(["PRACTICE_CODE", "STAFF_GROUP"]).FTE.ffill()
wf.columns = ["month_start", "practice_code", "staff_group", "fte", "is_estimated"]
out(wf, "fact_workforce")

# ------------------------------------------------------------------ long-term conditions
q = pd.read_csv(R("qof_ltc"))
q = merge_code(q, "PRACTICE_CODE", "QOF / LTC")
over = q.INDICATOR_NUMERATOR > q.INDICATOR_DENOMINATOR
dq("QOF / LTC", "Indicator numerator larger than its denominator", over.sum(), "Capped at the denominator; reported to the practice")
q.loc[over, "INDICATOR_NUMERATOR"] = q.loc[over, "INDICATOR_DENOMINATOR"]
q["month_start"] = pd.to_datetime(q.MONTH).dt.date
q = q.groupby(["month_start", "PRACTICE_CODE", "CONDITION_CODE"], as_index=False)[
    ["LIST_DENOMINATOR", "REGISTER", "EXPECTED_PREVALENCE", "INDICATOR_DENOMINATOR", "INDICATOR_NUMERATOR"]].sum(min_count=1)
q.columns = ["month_start", "practice_code", "condition_code", "list_denominator", "register", "expected_register", "ind_denominator",
             "ind_numerator"]
out(q, "fact_ltc")

# ------------------------------------------------------------------ vaccinations and screening
v = pd.read_csv(R("vaccinations"))
v = merge_code(v, "PRACTICE_CODE", "Vaccinations")
v["month_start"] = pd.to_datetime(v.MONTH).dt.date
v = v.groupby(["month_start", "PRACTICE_CODE", "PROGRAMME"], as_index=False).agg(
    season=("SEASON", "first"), season_month_num=("SEASON_MONTH", "first"), eligible=("ELIGIBLE", "sum"), vaccinated=("VACCINATED", "sum"))
v["season_month"] = v.season_month_num.map({1: "Sep", 2: "Oct", 3: "Nov", 4: "Dec", 5: "Jan", 6: "Feb", 7: "Mar"})
v["is_flu"] = v.season.notna().astype(int)
v.columns = [c.lower() for c in v.columns]
v = v.rename(columns={"practice_code": "practice_code"})
out(v[["month_start", "practice_code", "programme", "is_flu", "season", "season_month_num", "season_month", "eligible", "vaccinated"]],
    "fact_vaccination")
s = pd.read_csv(R("screening"))
s = merge_code(s, "PRACTICE_CODE", "Screening")
s["month_start"] = pd.to_datetime(s.MONTH).dt.date
s = s.groupby(["month_start", "PRACTICE_CODE", "PROGRAMME"], as_index=False)[["ELIGIBLE", "SCREENED"]].sum()
s.columns = ["month_start", "practice_code", "programme", "eligible", "screened"]
out(s, "fact_screening")

# ------------------------------------------------------------------ hospital use
h = pd.read_csv(R("hospital_use"))
h = merge_code(h, "PRACTICE_CODE", "Hospital use")
unk = h.PRACTICE_CODE == "UNKNOWN"
dq("Hospital use", "Activity not matched to a registered practice (PRACTICE_CODE = UNKNOWN)", unk.sum(),
   "Excluded from practice rates (counted here)")
h = h[~unk]
h["month_start"] = pd.to_datetime(h.MONTH).dt.date
h = h.groupby(["month_start", "PRACTICE_CODE", "CATEGORY"], as_index=False)["COUNT"].sum()
h.columns = ["month_start", "practice_code", "category", "events"]
out(h, "fact_hospital")

# ------------------------------------------------------------------ what-if: BP treated to target uplift (Nov-26 to Mar-27)
QOF_SHAPE = {4: -3.0, 5: -3.6, 6: -3.8, 7: -3.0, 8: -2.4, 9: -1.8, 10: -1.2, 11: -0.6, 12: 0.0, 1: 0.9, 2: 2.0, 3: 3.6}
hyp = q[(q.condition_code == "HYP") & (pd.to_datetime(q.month_start) >= pd.Timestamp("2026-04-01"))].merge(
    reg[["practice_code", "pcn_id"]], on="practice_code")
hyp = hyp.groupby(["month_start", "pcn_id"], as_index=False)[["ind_denominator", "ind_numerator"]].sum()
last = hyp[hyp.month_start == hyp.month_start.max()].set_index("pcn_id")
rows = []
for u in C.BP_UPLIFTS:
    for _, r in hyp.iterrows():
        rows.append((u, r.month_start, r.pcn_id, 0, r.ind_denominator, r.ind_numerator, r.ind_numerator))
    for k, mth in enumerate(pd.date_range(C.PROJECT_FROM, C.PROJECT_TO, freq="MS"), start=1):
        for pid, r in last.iterrows():
            den = r.ind_denominator * (1 + .0018 * k)
            base = r.ind_numerator / r.ind_denominator + (QOF_SHAPE[mth.month] - QOF_SHAPE[10]) / 100
            sc = base + u / 100 * k / 5
            rows.append((u, mth.date(), pid, 1, den, den * base, den * sc))
wi = pd.DataFrame(rows, columns=["bp_uplift", "month_start", "pcn_id", "is_projection", "hyp_denominator", "treated_baseline", "treated_scenario"])
wi["extra_treated"] = wi.treated_scenario - wi.treated_baseline
wi["strokes_avoided_5y"] = wi.extra_treated / C.NNT_STROKE
wi["mi_avoided_5y"] = wi.extra_treated / C.NNT_MI
for c in ["hyp_denominator", "treated_baseline", "treated_scenario", "extra_treated", "strokes_avoided_5y", "mi_avoided_5y"]:
    wi[c] = wi[c].round(2)
wi["month_label"] = pd.to_datetime(wi.month_start).dt.strftime("%b-%y")
wi["month_order"] = pd.to_datetime(wi.month_start).dt.year * 12 + pd.to_datetime(wi.month_start).dt.month
out(wi[["bp_uplift", "month_start", "month_label", "month_order", "pcn_id", "is_projection", "hyp_denominator", "treated_baseline",
        "treated_scenario", "extra_treated", "strokes_avoided_5y", "mi_avoided_5y"]], "fact_whatif")

# ------------------------------------------------------------------ references
T = C.TARGETS
ref = [
    (1, "Hypertension treated to target BP", "Higher", T["bp"], "80% national ambition; CVD Modern Service Framework three-year target 75%"),
    (2, "Clinically urgent appointments same day", "Higher", T["urgent_same_day"], "90% (Medium Term Planning Framework 2026/27)"),
    (3, "6-in-1 at 12 months", "Higher", T["six_in_one"], "95% (WHO / UKHSA)"),
    (4, "MMR1 at 24 months", "Higher", T["mmr1"], "95% (WHO / UKHSA)"),
    (5, "MMR2 at 5 years", "Higher", T["mmr2"], "95% (WHO / UKHSA)"),
    (6, "Flu 65 and over (2025/26 season)", "Higher", T["flu65"], "75% (WHO / UKHSA, end of season)"),
    (7, "Cervical screening 25 to 49", "Higher", T["cervical"], "80% national standard"),
    (8, "Breast screening 53 to 70", "Higher", T["breast"], "70% acceptable (80% achievable)"),
    (9, "Bowel screening 60 to 74", "Higher", T["bowel"], "60% (PHOF benchmark)"),
    (10, "AF patients anticoagulated", "Higher", T["af"], "95% (QOF upper threshold, indicative)"),
]
out(pd.DataFrame(ref, columns=["kpi_order", "kpi", "polarity", "target", "standard"]), "ref_targets")

# ------------------------------------------------------------------ data-quality report
L = ["# 05 Data quality report", "",
     "Generated by `scripts/clean_transform.py` from the raw extracts in `data/raw/`. The issues were injected on purpose by "
     "`scripts/generate_data.py` to mirror the problems seen in real GP appointment, workforce, QOF and SUS-by-practice extracts.", "",
     "| Source | Rule | Rows affected | Action |", "|---|---|---:|---|"]
L += [f"| {s_} | {r} | {n:,} | {a_} |" for s_, r, n, a_ in DQ]
L += ["", f"After cleaning: {reg.shape[0]} practices in {pcn.shape[0]} PCNs; {len(a):,} appointment rows "
          f"({a.appointments.sum():,.0f} appointments); {len(wf):,} workforce rows; {len(q):,} condition rows.", "",
      "Rates use the registered list of the same month as the denominator. Annualised rates (per 1,000 patients a year) scale "
      "the months in view to 12."]
with open(os.path.join(C.DOCS, "05_data_quality_report.md"), "w") as fh:
    fh.write("\n".join(L) + "\n")
print("DQ rules:", len(DQ))
