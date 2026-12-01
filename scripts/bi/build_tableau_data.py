"""Build the Tableau extract tables (tableau/data/tb_*.csv) from data/processed.

Every table is monthly (or a small snapshot) so the packaged workbook stays light. Monthly tables carry 'Py ...'
columns = the same row's value twelve months earlier, so the KPI tiles can compare the latest month in view with the
same month last year even when the Month range filter excludes last year.
SYNTHETIC DATA - Ashdene & Wolds Health and Care Partnership and its practices are fictional.
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import config as C  # noqa: E402

P = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "tableau", "data")
os.makedirs(OUT, exist_ok=True)


def rd(name, **kw):
    return pd.read_csv(os.path.join(P, name + ".csv"), **kw)


dd = rd("dim_date", parse_dates=["date", "month_start"])
prac = rd("dim_practice")
MONTHS = sorted(dd.month_start.unique())
FY = dict(zip(dd.month_start, dd.financial_year))


def add_py(df, keys, cols):
    """Append 'Py <col>' = value of the same key 12 months earlier (complete grids, so missing = no data)."""
    prev = df[keys + ["Month"] + cols].copy()
    prev["Month"] = prev["Month"] + pd.DateOffset(months=12)
    prev = prev.rename(columns={c: "Py " + c for c in cols})
    out = df.merge(prev, on=keys + ["Month"], how="left")
    first = MONTHS[0] + pd.DateOffset(months=12)
    for c in cols:   # first 12 months: no comparison (blank), later months: 0 where the grid had no activity
        out.loc[out.Month >= first, "Py " + c] = out.loc[out.Month >= first, "Py " + c].fillna(0)
    return out


def grid(**dims):
    idx = pd.MultiIndex.from_product(list(dims.values()), names=list(dims.keys()))
    return idx.to_frame(index=False)


def fy(m):
    m = pd.Timestamp(m)
    y = m.year if m.month >= 4 else m.year - 1
    return f"{y}/{str(y + 1)[2:]}"


def finish(df, name):
    df = df.copy()
    df["Financial Year"] = df.Month.map(fy)
    df["Month"] = df.Month.dt.strftime("%Y-%m-%d")
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].round(4)
            if np.allclose(df[c].dropna() % 1, 0):
                df[c] = df[c].astype("Int64")
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)
    print(f"{name:22s} {len(df):7,d} rows  {len(df.columns):3d} cols")
    return df



LAST = MONTHS[-1]
FY_LAST = fy(LAST)
PCN = dict(zip(prac.practice_code, prac.pcn_short))
IMD = dict(zip(prac.practice_code, prac.imd_label))
PNAME = dict(zip(prac.practice_code, prac.practice_short))
PRACS = prac.practice_code.tolist()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pages as PG  # noqa: E402


def month_col(df, col="month_start"):
    df = df.rename(columns={col: "Month"})
    df["Month"] = pd.to_datetime(df["Month"]).values.astype("datetime64[M]")
    return df


def fill_grid(agg, **dims):
    g = grid(Month=MONTHS, **dims)
    out = g.merge(agg, on=["Month"] + list(dims), how="left")
    num = [c for c in out.columns if c not in ["Month"] + list(dims)]
    out[num] = out[num].fillna(0)
    return out


def org(df):
    df["PCN"] = df.Practice.map(PCN)
    df["IMD Quintile"] = df.Practice.map(IMD)
    df["Practice Name"] = df.Practice.map(PNAME)
    return df


def rolling12(df, keys, cols):
    """R12 <col> = sum over the 12 months ending in the row's month (blank until 12 months exist)."""
    df = df.sort_values(keys + ["Month"]).copy()
    for c in cols:
        r = df.groupby(keys)[c].transform(lambda x: x.rolling(12, min_periods=12).sum())
        df["R12 " + c] = r
    return df


def highlight(df, mask, col, key, values, mode, on, off):
    """Static highlight column (latest month, whole area): the min/max member of `key` -> `on`, others `off`."""
    k = values.idxmin() if mode == "min" else values.idxmax()
    df[col] = np.where(mask, np.where(df[key] == k, on, off), None)
    return k


pop = month_col(rd("fact_population")).groupby(["Month", "practice_code"]).patients.sum().rename("Patients").reset_index()
pop = pop.rename(columns={"practice_code": "Practice"})

# ------------------------------------------------------------------ access (Record: Summary | Mode | Band)
ap = month_col(rd("fact_appointments")).rename(columns={"practice_code": "Practice"})
bb = rd("dim_booking_band").set_index("booking_band")
ap["Band"] = ap.booking_band.map(bb.band_short)
ap["w2"] = ap.booking_band.map(bb.within_2_weeks) * ap.appointments
ap["o28"] = ap.booking_band.map(bb.over_28_days) * ap.appointments
ap["same"] = (ap.booking_band == "Same day") * ap.appointments
ap["f2f"] = ap.appt_mode.isin(["Face to face", "Home visit"]) * ap.appointments
ap["urg"] = ap.urgent * ap.appointments
ap["urg_same"] = ap.urgent * ap.same
sm = ap.groupby(["Month", "Practice"])[["appointments", "same", "w2", "o28", "f2f", "dna", "urg", "urg_same"]].sum().reset_index()
sm.columns = ["Month", "Practice", "Appointments", "Same Day Appts", "Within 2 Weeks Appts", "Over 28 Days Appts", "Face to Face Appts",
              "DNA Appts", "Urgent Appts", "Urgent Same Day Appts"]
sm = fill_grid(sm.merge(pop, on=["Month", "Practice"], how="right"), Practice=PRACS)
SMC = [c for c in sm.columns if c not in ("Month", "Practice")]
sm = add_py(sm, ["Practice"], SMC)
sm["Record"] = "Summary"
md = ap.groupby(["Month", "Practice", "appt_mode", "hcp_type"]).appointments.sum().reset_index()
md.columns = ["Month", "Practice", "Mode", "Staff Type", "Mode Appointments"]
md["Record"] = "Mode"
bd = ap.groupby(["Month", "Practice", "Band"])[["appointments", "dna"]].sum().reset_index()
bd.columns = ["Month", "Practice", "Band", "Band Appointments", "Band DNA"]
bd["Band Order"] = bd.Band.map(dict(zip(bb.band_short, bb.band_order)))
bd["Band Group"] = np.select([bd["Band Order"] == 1, bd["Band Order"] == 7], ["Same day", "More than 28 days"], "Other waits")
bd["Record"] = "Band"
ta = org(pd.concat([sm, md, bd], ignore_index=True))
L_ = sm[sm.Month == LAST].assign(PCN=lambda d: d.Practice.map(PCN)).groupby("PCN")[["Within 2 Weeks Appts", "Appointments"]].sum()
highlight(ta, ta.Record == "Summary", "PCN Highlight", "PCN", L_["Within 2 Weeks Appts"] / L_.Appointments, "min", "Lowest", "Other PCNs")
Lb = bd.groupby("Band")[["Band DNA", "Band Appointments"]].sum()
highlight(ta, ta.Record == "Band", "DNA Highlight", "Band", Lb["Band DNA"] / Lb["Band Appointments"], "max", "Highest", "Other bands")
finish(ta, "tb_access")

# ------------------------------------------------------------------ workforce (Record: Summary | Staff group | Staff type)
wf = month_col(rd("fact_workforce")).rename(columns={"practice_code": "Practice"})
sg = rd("dim_staff_group").set_index("staff_group")
wf["cat"] = wf.staff_group.map(sg.staff_category)
piv = lambda cond: wf[cond].groupby(["Month", "Practice"]).fte.sum()  # noqa: E731
ws = pd.DataFrame({"GP FTE": piv(wf.staff_group == "GP (fully qualified)"), "Nurse FTE": piv(wf.cat == "Nurse"),
                   "ARRS FTE": piv(wf.staff_group.map(sg.arrs_funded) == 1), "Clinical FTE": piv(wf.staff_group.map(sg.is_clinical) == 1),
                   "Total FTE": piv(wf.fte >= 0)}).reset_index()
ws = ws.merge(sm[["Month", "Practice", "Appointments", "Patients"]].rename(columns={"Appointments": "Practice Appointments"}),
              on=["Month", "Practice"], how="left")
WSC = [c for c in ws.columns if c not in ("Month", "Practice")]
ws = add_py(fill_grid(ws, Practice=PRACS), ["Practice"], WSC)
ws["Record"] = "Summary"
wg = wf.rename(columns={"staff_group": "Staff Group", "fte": "Group FTE"})[["Month", "Practice", "Staff Group", "Group FTE"]]
wg["Staff Category"] = wg["Staff Group"].map(sg.staff_category)
wg["Record"] = "Staff group"
wt = md.groupby(["Month", "Practice", "Staff Type"])["Mode Appointments"].sum().rename("Type Appointments").reset_index()
wt["Record"] = "Staff type"
tw = org(pd.concat([ws, wg, wt], ignore_index=True))
ar = wg[(wg.Month == LAST) & (wg["Staff Category"] == "ARRS")].groupby("Staff Group")["Group FTE"].sum()
highlight(tw, (tw.Record == "Staff group") & (tw["Staff Category"] == "ARRS"), "Role Highlight", "Staff Group", ar, "max", "Largest", "Other roles")
L_ = ws[ws.Month == LAST].assign(PCN=lambda d: d.Practice.map(PCN)).groupby("PCN")[["Patients", "GP FTE"]].sum()
highlight(tw, tw.Record == "Summary", "PCN Highlight", "PCN", L_.Patients / L_["GP FTE"], "max", "Highest", "Other PCNs")
finish(tw, "tb_workforce")

# ------------------------------------------------------------------ long-term conditions (month x practice x condition)
cond = rd("dim_condition")
q = month_col(rd("fact_ltc")).rename(columns={"practice_code": "Practice"})
q = q.merge(cond[["condition_code", "condition", "indicator_label"]], on="condition_code")
q = q.rename(columns={"condition_code": "Condition Code", "condition": "Condition", "indicator_label": "Indicator", "list_denominator": "List",
                      "register": "Register", "expected_register": "Expected Register", "ind_denominator": "Ind Den", "ind_numerator": "Ind Num"})
q["Indicator"] = q.Indicator.fillna("")
QC = ["List", "Register", "Expected Register", "Ind Den", "Ind Num"]
q = add_py(q, ["Practice", "Condition Code"], QC)
q = org(q)
lq = q[q.Month == LAST].groupby("Condition")[["Register", "List"]].sum()
highlight(q, q.Month.notna(), "Condition Highlight", "Condition", lq.Register / lq.List, "max", "Largest", "Other conditions")
li = q[(q.Month == LAST) & (q["Ind Den"] > 0)].groupby("Indicator")[["Ind Num", "Ind Den"]].sum()
highlight(q, q["Indicator"] != "", "Indicator Highlight", "Indicator", li["Ind Num"] / li["Ind Den"], "min", "Lowest", "Other indicators")
lp = q[(q.Month == LAST) & (q["Condition Code"] == "HYP")].groupby("Practice Name")[["Ind Num", "Ind Den"]].sum()
highlight(q, q["Condition Code"] == "HYP", "Practice Highlight", "Practice Name", lp["Ind Num"] / lp["Ind Den"], "min", "Lowest", "Other practices")
finish(q, "tb_ltc")
# BP trend vs ambition (long, overview)
bt = q[q["Condition Code"] == "HYP"].groupby("Month")[["Ind Num", "Ind Den"]].sum().reset_index()
parts = [pd.DataFrame({"Month": bt.Month, "Series": "Treated to target", "Num": bt["Ind Num"], "Den": bt["Ind Den"]}),
         pd.DataFrame({"Month": bt.Month, "Series": "80% ambition", "Num": 800, "Den": 1000}),
         pd.DataFrame({"Month": bt.Month, "Series": "75% (3 years)", "Num": 750, "Den": 1000})]
finish(pd.concat(parts, ignore_index=True), "tb_bp_trend")

# ------------------------------------------------------------------ prevention (Record: Childhood | Flu | Screening)
v = month_col(rd("fact_vaccination")).rename(columns={"practice_code": "Practice", "programme": "Programme"})
ch = v[v.is_flu == 0][["Month", "Practice", "Programme", "eligible", "vaccinated"]].rename(columns={"eligible": "Eligible", "vaccinated": "Vaccinated"})
ch = rolling12(ch, ["Practice", "Programme"], ["Eligible", "Vaccinated"])
ch = add_py(ch, ["Practice", "Programme"], ["R12 Eligible", "R12 Vaccinated"])
ch["Record"] = "Childhood"
fl = v[v.is_flu == 1].rename(columns={"eligible": "Flu Eligible", "vaccinated": "Flu Vaccinated", "season": "Season",
                                       "season_month": "Season Month", "season_month_num": "Season Month Num"})
fl = fl[["Month", "Practice", "Programme", "Season", "Season Month", "Season Month Num", "Flu Eligible", "Flu Vaccinated"]]
fl = add_py(fl, ["Practice", "Programme"], ["Flu Eligible", "Flu Vaccinated"])
fl.loc[fl["Py Flu Eligible"] == 0, ["Py Flu Eligible", "Py Flu Vaccinated"]] = np.nan
fl["Record"] = "Flu"
sc = month_col(rd("fact_screening")).rename(columns={"practice_code": "Practice", "programme": "Programme", "eligible": "Screening Eligible",
                                                     "screened": "Screened"})
sc = add_py(sc, ["Practice", "Programme"], ["Screening Eligible", "Screened"])
sc["Record"] = "Screening"
tp = org(pd.concat([ch, fl, sc], ignore_index=True))
x = ch[(ch.Month == LAST) & (ch.Programme == "MMR1 at 24 months")].assign(PCN=lambda d: d.Practice.map(PCN)).groupby("PCN")[["R12 Vaccinated", "R12 Eligible"]].sum()
highlight(tp, (tp.Record == "Childhood"), "PCN Highlight", "PCN", x["R12 Vaccinated"] / x["R12 Eligible"], "min", "Lowest", "Other PCNs")
x = sc[sc.Month == LAST].groupby("Programme")[["Screened", "Screening Eligible"]].sum()
highlight(tp, tp.Record == "Screening", "Screening Highlight", "Programme", x.Screened / x["Screening Eligible"], "min", "Lowest", "Other programmes")
finish(tp, "tb_prevention")

# ------------------------------------------------------------------ inequalities (month x practice): BP, ACSC (R12), MMR1 (R12)
h = month_col(rd("fact_hospital")).rename(columns={"practice_code": "Practice"})
ac = h[h.category == "ACSC emergency admissions"].groupby(["Month", "Practice"]).events.sum().rename("ACSC").reset_index()
eq = fill_grid(ac.merge(pop, on=["Month", "Practice"], how="right"), Practice=PRACS)
eq = rolling12(eq, ["Practice"], ["ACSC", "Patients"]).rename(columns={"R12 Patients": "R12 Patient Months"})
hy = q[q["Condition Code"] == "HYP"][["Month", "Practice", "Ind Num", "Ind Den"]].rename(columns={"Ind Num": "BP Num", "Ind Den": "BP Den"})
mm = ch[ch.Programme == "MMR1 at 24 months"][["Month", "Practice", "R12 Vaccinated", "R12 Eligible"]].rename(
    columns={"R12 Vaccinated": "MMR1 R12 Vaccinated", "R12 Eligible": "MMR1 R12 Eligible"})
eq = eq.merge(hy, on=["Month", "Practice"], how="left").merge(mm, on=["Month", "Practice"], how="left")
EQC = ["R12 ACSC", "R12 Patient Months", "BP Num", "BP Den", "MMR1 R12 Vaccinated", "MMR1 R12 Eligible"]
eq = add_py(eq[["Month", "Practice", "ACSC", "Patients"] + EQC], ["Practice"], EQC)
eq = org(eq)
x = eq[eq.Month == LAST].groupby("IMD Quintile")[["BP Num", "BP Den", "R12 ACSC", "R12 Patient Months"]].sum()
highlight(eq, eq.Month.notna(), "IMD Highlight", "IMD Quintile", x["BP Num"] / x["BP Den"], "min", "Lowest", "Other quintiles")
highlight(eq, eq.Month.notna(), "ACSC Highlight", "IMD Quintile", x["R12 ACSC"] / x["R12 Patient Months"], "max", "Highest", "Other quintiles")
finish(eq, "tb_equity")

# ------------------------------------------------------------------ what-if scenarios (March 2027 snapshot + path)
SC = PG.SCEN_TAB
wi = rd("fact_whatif", parse_dates=["month_start"])
m27 = wi[wi.month_start == wi.month_start.max()].groupby("bp_uplift")[["hyp_denominator", "treated_scenario", "extra_treated",
                                                                        "strokes_avoided_5y", "mi_avoided_5y"]].sum().reset_index()
w = pd.DataFrame({"BP Uplift": m27.bp_uplift,
                  "Scenario": m27.bp_uplift.map(lambda k: f"+{k} pts" if k else "No change"),
                  "Scenario Type": np.where(m27.bp_uplift == 0, "No change", np.where(m27.bp_uplift == SC, "Shown scenario", "Other")),
                  "WI BP Share": m27.treated_scenario / m27.hyp_denominator, "WI Extra": m27.extra_treated.round(0),
                  "WI Strokes": m27.strokes_avoided_5y, "WI MIs": m27.mi_avoided_5y,
                  "WI Events": m27.strokes_avoided_5y + m27.mi_avoided_5y})
w["Month"] = wi.month_start.max()
finish(w, "tb_whatif")
rows = []
for _, r in w.iterrows():
    for i, (lab, col, kind) in enumerate([("BP to target", "WI BP Share", "p"), ("Extra patients", "WI Extra", "n"),
                                          ("Events avoided", "WI Events", "n")]):
        val = r[col]
        rows.append({"BP Uplift": r["BP Uplift"], "Scenario Type": r["Scenario Type"], "Metric": lab, "Metric Order": i + 1,
                     "Value Label": f"{val * 100:.1f}%" if kind == "p" else f"{val:,.0f}", "Month": r.Month})
finish(pd.DataFrame(rows), "tb_whatif_long")
pth = wi[wi.bp_uplift.isin([0, SC])].groupby(["bp_uplift", "month_start"])[["treated_scenario", "hyp_denominator"]].sum().reset_index()
pth = pd.DataFrame({"Month": pth.month_start, "Series": np.where(pth.bp_uplift == 0, "No change", f"+{SC} pts treated to target"),
                    "Num": pth.treated_scenario, "Den": pth.hyp_denominator})
finish(pth, "tb_whatif_path")

# ------------------------------------------------------------------ scorecard snapshot (latest month) - from Python so both tools agree
tg = rd("ref_targets")
QL = q[q.Month == LAST]
ind = lambda c: QL[QL["Condition Code"] == c]["Ind Num"].sum() / QL[QL["Condition Code"] == c]["Ind Den"].sum()  # noqa: E731
CL = ch[ch.Month == LAST]
cov = lambda p: CL[CL.Programme == p]["R12 Vaccinated"].sum() / CL[CL.Programme == p]["R12 Eligible"].sum()  # noqa: E731
SL = sc[sc.Month == LAST]
scr = lambda p: SL[SL.Programme == p].Screened.sum() / SL[SL.Programme == p]["Screening Eligible"].sum()  # noqa: E731
F65 = fl[(fl.Programme == "Flu 65 and over") & (fl.Season == "2025/26") & (fl["Season Month Num"] == 7)]
SML = sm[sm.Month == LAST]
act = {1: ind("HYP"), 2: SML["Urgent Same Day Appts"].sum() / SML["Urgent Appts"].sum(), 3: cov("6-in-1 at 12 months"),
       4: cov("MMR1 at 24 months"), 5: cov("MMR2 at 5 years"), 6: F65["Flu Vaccinated"].sum() / F65["Flu Eligible"].sum(),
       7: scr("Cervical 25 to 49"), 8: scr("Breast 53 to 70"), 9: scr("Bowel 60 to 74"), 10: ind("AF")}
rows = []
for _, r in tg.iterrows():
    k = int(r.kpi_order)
    a, t = act[k], r.target
    gap = (a - t if r.polarity == "Higher" else t - a) * 100
    status = "On target" if gap >= 0 else ("Close" if gap >= -3 else "Off target")   # same rule as DAX [Scorecard Status]
    rows.append({"KPI Order": k, "KPI": r.kpi, "Actual": f"{a * 100:.1f}%", "Target": f"{t * 100:.0f}%", "Status": status,
                 "Gap": round(gap, 1), "Month": LAST})
finish(pd.DataFrame(rows), "tb_scorecard")
