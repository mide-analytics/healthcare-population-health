"""Exploratory analysis and calibration checks against NHS England statistics for the population health dataset.

Outputs: reports/findings.json (every number quoted on the dashboards and in the docs), reports/figures/*.png,
reports/calibration.md.
SYNTHETIC DATA - fictional practices and PCNs.
"""
import json
import os

import matplotlib
import numpy as np
import pandas as pd

import config as C

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

P = lambda n: pd.read_csv(os.path.join(C.PROC, n + ".csv"), parse_dates=["month_start"] if n.startswith("fact") else None)  # noqa: E731
FIG = os.path.join(C.REPORTS, "figures")
os.makedirs(FIG, exist_ok=True)
NHS_BLUE, DARK, LIGHT, GREY, RED, GREEN = "#005EB8", "#003087", "#41B6E6", "#768692", "#DA291C", "#009639"
F = {}


def r(x, d=4):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), d)


LATEST = pd.Timestamp(C.END).to_period("M").to_timestamp()
PY = LATEST - pd.DateOffset(months=12)
R12 = lambda ts: (ts - pd.DateOffset(months=11), ts)  # noqa: E731
F["latest_month"] = LATEST.strftime("%b %Y")
F["py_month"] = PY.strftime("%b %Y")
prac = P("dim_practice")
pcn = P("dim_pcn")
PCN = prac.set_index("practice_code").pcn_short
IMDQ = prac.set_index("practice_code").imd_quintile
SHORT = prac.set_index("practice_code").practice_name


def win(df, ts, n=1):
    return df[(df.month_start > ts - pd.DateOffset(months=n)) & (df.month_start <= ts)]


# ------------------------------------------------------------------ population
pop = P("fact_population")
lst = pop.groupby("month_start").patients.sum()
F["population"] = {"latest": int(lst[LATEST]), "py": int(lst[PY]), "growth": r(lst[LATEST] / lst[PY] - 1),
                   "practices": int(len(prac)), "pcns": int(len(pcn)),
                   "share_65_plus": r(pop[(pop.month_start == LATEST) & pop.age_band.isin(["65-79", "80+"])].patients.sum() / lst[LATEST]),
                   "share_q1": r(pop[(pop.month_start == LATEST) & pop.practice_code.map(IMDQ).eq(1)].patients.sum() / lst[LATEST])}
LS = pop.groupby(["month_start", "practice_code"]).patients.sum()

# ------------------------------------------------------------------ appointments
ap = P("fact_appointments")
bb = P("dim_booking_band").set_index("booking_band")
ap["w2"] = ap.booking_band.map(bb.within_2_weeks) * ap.appointments
ap["o28"] = ap.booking_band.map(bb.over_28_days) * ap.appointments
ap["same"] = (ap.booking_band == "Same day") * ap.appointments
ap["f2f"] = ap.appt_mode.isin(["Face to face", "Home visit"]) * ap.appointments
ap["gp"] = (ap.hcp_type == "GP") * ap.appointments
ap["urg_n"] = ap.urgent * ap.appointments
ap["urg_same"] = ap.urgent * ap.same


def appt_stats(df, lsum):
    s = df[["appointments", "w2", "o28", "same", "f2f", "gp", "dna", "urg_n", "urg_same"]].sum()
    return {"appointments": int(s.appointments), "per_1000": r(s.appointments / lsum * 1000, 1), "same_day": r(s.same / s.appointments),
            "within_2w": r(s.w2 / s.appointments), "over_28": r(s.o28 / s.appointments), "f2f": r(s.f2f / s.appointments),
            "gp_share": r(s.gp / s.appointments), "dna": r(s.dna / s.appointments), "urgent_share": r(s.urg_n / s.appointments),
            "urgent_same_day": r(s.urg_same / s.urg_n)}


F["appts"] = {"latest": appt_stats(ap[ap.month_start == LATEST], lst[LATEST]), "py": appt_stats(ap[ap.month_start == PY], lst[PY])}
for fy, a0, a1 in (("2024/25", "2024-04-01", "2025-03-01"), ("2025/26", "2025-04-01", "2026-03-01")):
    sub = ap[(ap.month_start >= a0) & (ap.month_start <= a1)]
    F["appts"][fy] = appt_stats(sub, lst[(lst.index >= a0) & (lst.index <= a1)].mean() * 12 / 12)
    F["appts"][fy]["per_1000_year"] = r(sub.appointments.sum() / lst[(lst.index >= a0) & (lst.index <= a1)].mean() * 1000, 0)
lap = ap[ap.month_start == LATEST].assign(pcn=lambda x: x.practice_code.map(PCN))
g = lap.groupby("pcn")[["appointments", "w2", "dna", "same"]].sum()
lsp = LS[LATEST].groupby(LS[LATEST].index.map(PCN)).sum()
F["w2_by_pcn"] = {k: r(v) for k, v in (g.w2 / g.appointments).sort_values().items()}
F["per1000_by_pcn"] = {k: r(v, 1) for k, v in (g.appointments / lsp * 1000).sort_values().items()}
F["w2_lowest_pcn"] = min(F["w2_by_pcn"], key=F["w2_by_pcn"].get)
gp_ = lap.groupby("practice_code")[["appointments", "w2"]].sum()
w2p = (gp_.w2 / gp_.appointments).sort_values()
F["w2_practice_range"] = [r(w2p.iloc[0]), r(w2p.iloc[-1])]
F["w2_lowest_practice"] = SHORT[w2p.index[0]]
db = ap[ap.month_start == LATEST].groupby("booking_band")[["dna", "appointments"]].sum()
F["dna_by_band"] = {k: r(v) for k, v in (db.dna / db.appointments).items()}
mode = ap[ap.month_start == LATEST].groupby("appt_mode").appointments.sum()
F["mode_share"] = {k: r(v / mode.sum()) for k, v in mode.items()}
dimd = ap[ap.month_start == LATEST].assign(q=lambda x: x.practice_code.map(IMDQ)).groupby("q")[["dna", "appointments"]].sum()
F["dna_by_imd"] = {int(k): r(v) for k, v in (dimd.dna / dimd.appointments).items()}
hub = ap.assign(hub=ap.practice_code.map(prac.set_index("practice_code").pcn_id).isin(["P01", "P03", "P05"]))
hh = hub.groupby(["hub", hub.month_start >= C.SAME_DAY_HUB])[["urg_same", "urg_n"]].sum()
u = (hh.urg_same / hh.urg_n)
F["hub_effect"] = {"hub_before": r(u[(True, False)]), "hub_after": r(u[(True, True)]), "other_before": r(u[(False, False)]),
                   "other_after": r(u[(False, True)])}

# ------------------------------------------------------------------ workforce
wf = P("fact_workforce")
sg = P("dim_staff_group").set_index("staff_group")
wf["cat"] = wf.staff_group.map(sg.staff_category)


def wf_stats(ts):
    w = wf[wf.month_start == ts]
    c = w.groupby("cat").fte.sum()
    gp = w[w.staff_group == "GP (fully qualified)"].fte.sum()
    return {"gp_fte": r(gp, 1), "gp_per_10k": r(gp / lst[ts] * 1e4, 2), "patients_per_gp": r(lst[ts] / gp, 0),
            "nurse_per_10k": r(c.get("Nurse", 0) / lst[ts] * 1e4, 2), "arrs_fte": r(c.get("ARRS", 0), 1),
            "clinical_fte": r(w[w.staff_group.map(sg.is_clinical) == 1].fte.sum(), 1), "total_fte": r(w.fte.sum(), 1)}


F["workforce"] = {"latest": wf_stats(LATEST), "py": wf_stats(PY), "apr24": wf_stats(pd.Timestamp(C.START))}
w = wf[(wf.month_start == LATEST) & (wf.staff_group == "GP (fully qualified)")].assign(pcn=lambda x: x.practice_code.map(PCN))
ppg = (lsp / w.groupby("pcn").fte.sum()).sort_values(ascending=False)
F["ppg_by_pcn"] = {k: r(v, 0) for k, v in ppg.items()}
F["ppg_highest_pcn"] = ppg.index[0]
roles = wf[(wf.month_start == LATEST) & (wf.cat == "ARRS")].groupby("staff_group").fte.sum().sort_values(ascending=False)
F["arrs_roles"] = {k: r(v, 1) for k, v in roles.items()}
apf = ap[ap.month_start == LATEST].appointments.sum() / F["workforce"]["latest"]["clinical_fte"]
F["appts_per_clinical_fte"] = r(apf, 0)

# ------------------------------------------------------------------ long-term conditions
q = P("fact_ltc")
cond = P("dim_condition").set_index("condition_code")


def ltc_stats(ts):
    x = q[q.month_start == ts].groupby("condition_code")[["list_denominator", "register", "expected_register", "ind_denominator", "ind_numerator"]].sum()
    out = {"prev": {cond.condition[k]: r(v) for k, v in (x.register / x.list_denominator).items()},
           "ind": {cond.condition[k]: r(v) for k, v in (x.ind_numerator / x.ind_denominator).items() if cond.has_indicator[k]}}
    out["hyp_detection"] = r(x.register["HYP"] / x.expected_register["HYP"])
    out["hyp_register"] = int(x.register["HYP"])
    out["hyp_undiagnosed"] = int(x.expected_register["HYP"] - x.register["HYP"])
    return out


F["ltc"] = {"latest": ltc_stats(LATEST), "py": ltc_stats(PY), "mar26": ltc_stats(pd.Timestamp("2026-03-01")),
            "mar25": ltc_stats(pd.Timestamp("2025-03-01"))}
hy = q[(q.condition_code == "HYP") & (q.month_start == LATEST)].assign(q_=lambda x: x.practice_code.map(IMDQ))
bi = hy.groupby("q_")[["ind_numerator", "ind_denominator"]].sum()
F["bp_by_imd"] = {int(k): r(v) for k, v in (bi.ind_numerator / bi.ind_denominator).items()}
F["bp_gap_q5_q1_pts"] = r((F["bp_by_imd"][5] - F["bp_by_imd"][1]) * 100, 1)
bp_p = (hy.set_index("practice_code").ind_numerator / hy.set_index("practice_code").ind_denominator).sort_values()
F["bp_lowest_practice"], F["bp_lowest_value"] = SHORT[bp_p.index[0]], r(bp_p.iloc[0])
F["bp_practices_below_65"] = int((bp_p < .65).sum())
bpt = q[q.condition_code == "HYP"].groupby("month_start")[["ind_numerator", "ind_denominator"]].sum()
bpt = bpt.ind_numerator / bpt.ind_denominator

# ------------------------------------------------------------------ prevention
v = P("fact_vaccination")
ch = v[v.is_flu == 0]


def r12cov(ts):
    x = ch[(ch.month_start > ts - pd.DateOffset(months=12)) & (ch.month_start <= ts)].groupby("programme")[["vaccinated", "eligible"]].sum()
    return {k: r(val) for k, val in (x.vaccinated / x.eligible).items()}


F["childhood_r12"] = {"latest": r12cov(LATEST), "py": r12cov(PY), "fy2025": r12cov(pd.Timestamp("2026-03-01"))}
x = ch[(ch.month_start > LATEST - pd.DateOffset(months=12)) & (ch.programme == "MMR1 at 24 months")].assign(
    q_=lambda d: d.practice_code.map(IMDQ), pcn=lambda d: d.practice_code.map(PCN))
mq = x.groupby("q_")[["vaccinated", "eligible"]].sum()
F["mmr1_by_imd"] = {int(k): r(val) for k, val in (mq.vaccinated / mq.eligible).items()}
mp = x.groupby("pcn")[["vaccinated", "eligible"]].sum()
mp = (mp.vaccinated / mp.eligible).sort_values()
F["mmr1_by_pcn"] = {k: r(val) for k, val in mp.items()}
F["mmr1_lowest_pcn"] = mp.index[0]
fl = v[v.is_flu == 1]


def flu(season, smn, prog="Flu 65 and over"):
    y = fl[(fl.season == season) & (fl.season_month_num == smn) & (fl.programme == prog)][["vaccinated", "eligible"]].sum()
    return r(y.vaccinated / y.eligible) if y.eligible else None


F["flu65"] = {"2024/25 final": flu("2024/25", 7), "2025/26 final": flu("2025/26", 7), "2026/27 to Oct": flu("2026/27", 2),
              "2025/26 to Oct": flu("2025/26", 2), "2024/25 to Oct": flu("2024/25", 2)}
F["flu_other_2025"] = {p_: flu("2025/26", 7, p_) for p_ in ("Flu under 65 at risk", "Flu 2 to 3 years")}
sc = P("fact_screening")


def scr(ts, by=None):
    y = sc[sc.month_start == ts]
    if by:
        y = y.assign(q_=y.practice_code.map(IMDQ)).groupby(["programme", "q_"])[["screened", "eligible"]].sum()
        return {f"{a}|{b}": r(val) for (a, b), val in (y.screened / y.eligible).items()}
    y = y.groupby("programme")[["screened", "eligible"]].sum()
    return {k: r(val) for k, val in (y.screened / y.eligible).items()}


F["screening"] = {"latest": scr(LATEST), "py": scr(PY)}
F["screening_by_imd"] = scr(LATEST, by=True)
F["cervical_gap_pts"] = r((F["screening_by_imd"]["Cervical 25 to 49|5"] - F["screening_by_imd"]["Cervical 25 to 49|1"]) * 100, 1)

# ------------------------------------------------------------------ hospital use
h = P("fact_hospital")


def h_rate(ts, cat, q_=None):
    y = h[(h.month_start > ts - pd.DateOffset(months=12)) & (h.month_start <= ts) & (h.category == cat)]
    ls = LS[(LS.index.get_level_values(0) > ts - pd.DateOffset(months=12)) & (LS.index.get_level_values(0) <= ts)]
    if q_:
        y = y[y.practice_code.map(IMDQ) == q_]
        ls = ls[ls.index.get_level_values(1).map(IMDQ) == q_]
    return r(y.events.sum() / (ls.sum() / 12) * 1000, 2)


F["hospital"] = {c: {"latest_r12": h_rate(LATEST, c), "py_r12": h_rate(PY, c), "q1": h_rate(LATEST, c, 1), "q5": h_rate(LATEST, c, 5)}
                 for c, *_ in C.ADMISSIONS}
F["acsc_ratio_q1_q5"] = r(F["hospital"]["ACSC emergency admissions"]["q1"] / F["hospital"]["ACSC emergency admissions"]["q5"], 2)
F["acsc_by_imd"] = {qq: h_rate(LATEST, "ACSC emergency admissions", qq) for qq in range(1, 6)}

# ------------------------------------------------------------------ what-if
wi = P("fact_whatif")
m27 = wi[wi.month_start == "2027-03-01"].groupby("bp_uplift")[["hyp_denominator", "treated_baseline", "treated_scenario", "extra_treated",
                                                              "strokes_avoided_5y", "mi_avoided_5y"]].sum()
m27["bp"] = m27.treated_scenario / m27.hyp_denominator
F["whatif"] = {f"{k:g}": {"bp_mar27": r(row.bp), "extra": int(round(row.extra_treated)), "strokes": r(row.strokes_avoided_5y, 1),
                          "mis": r(row.mi_avoided_5y, 1), "events": r(row.strokes_avoided_5y + row.mi_avoided_5y, 1)} for k, row in m27.iterrows()}
F["bp_mar27_no_change"] = F["whatif"]["0"]["bp_mar27"]
ok75 = m27[m27.bp >= .75]
F["uplift_for_75"] = r(ok75.index.min(), 1) if len(ok75) else None
ok80 = m27[m27.bp >= .80]
F["uplift_for_80"] = r(ok80.index.min(), 1) if len(ok80) else None

# ------------------------------------------------------------------ calibration vs England (published)
la, lt = F["appts"]["latest"], F["ltc"]["latest"]
s_lat = F["screening"]["latest"]
CAL = [
    ("Appointments per 1,000 patients (latest month)", la["per_1000"], 34.1e6 / 63.0e6 * 1000 * 23 / 22,
     "Appointments in General Practice Sep 2026: 34.1m practice appointments, 63m registered (scaled to Oct working days)"),
    ("Booked same day", la["same_day"], .450, "Appointments in General Practice Sep 2026: 45.0%"),
    ("Within 2 weeks of booking", la["within_2w"], .808, "Appointments in General Practice Sep 2026: 80.8%"),
    ("More than 28 days", la["over_28"], .063, "Appointments in General Practice Sep 2026: 6.3%"),
    ("Face to face", la["f2f"], .599, "Appointments in General Practice Sep 2026: 59.9%"),
    ("Did not attend", la["dna"], .042, "Appointments in General Practice Sep 2026: 4.2%"),
    ("Clinically urgent seen same day", la["urgent_same_day"], .785, "Appointments in General Practice Sep 2026: 78.5%"),
    ("Patients per fully qualified GP FTE", F["workforce"]["latest"]["patients_per_gp"], 2143.0, "General Practice Workforce 30 Sep 2026: 2,143"),
    ("Hypertension recorded prevalence", lt["prev"]["Hypertension"], .158, "QOF 2025-26: 15.8%"),
    ("Diabetes recorded prevalence (adults)", lt["prev"]["Diabetes"], .079, "QOF 2024-25: 7.9% (17+)"),
    ("Hypertension treated to target", lt["ind"]["Hypertension"], .6866, "CVDPREVENT to Sep 2025 (CVDP007HYP, all ages): 68.7%"),
    ("6-in-1 at 12 months (12 months)", F["childhood_r12"]["fy2025"]["6-in-1 at 12 months"], .905, "COVER 2025-26: 90.5%"),
    ("MMR1 at 24 months (12 months)", F["childhood_r12"]["fy2025"]["MMR1 at 24 months"], .879, "COVER 2025-26: 87.9%"),
    ("MMR2 at 5 years (12 months)", F["childhood_r12"]["fy2025"]["MMR2 at 5 years"], .838, "COVER 2025-26: 83.8%"),
    ("Flu 65 and over (2025/26 final)", F["flu65"]["2025/26 final"], .745, "UKHSA seasonal flu uptake 2025-26: 74.5%"),
    ("Cervical screening 25 to 49", s_lat["Cervical 25 to 49"], .661, "PHOF / Fingertips 2024: 66.1%"),
    ("Breast screening 53 to 70", s_lat["Breast 53 to 70"], .717, "PHOF / Fingertips 2025: 71.7%"),
    ("Bowel screening 60 to 74", s_lat["Bowel 60 to 74"], .729, "PHOF / Fingertips 2025: 72.9%"),
    ("ACSC emergency admissions per 1,000 a year", F["hospital"]["ACSC emergency admissions"]["latest_r12"], 8.0,
     "NHS Outcomes Framework 2.3.i: ~800 per 100,000 (indicative)"),
]
F["calibration"] = [{"metric": m, "trust": r(a), "england": r(b), "source": s_} for m, a, b, s_ in CAL]
L = ["| Metric | Ashdene & Wolds (synthetic) | England (published) | Source |", "|---|---:|---:|---|"]
for m, a, b_, s_ in CAL:
    fa = (lambda v: f"{v:,.1f}") if b_ > 1 else (lambda v: f"{v * 100:.1f}%")
    L.append(f"| {m} | {fa(a)} | {fa(b_)} | {s_} |")
open(os.path.join(C.REPORTS, "calibration.md"), "w").write("\n".join(L) + "\n")
json.dump(F, open(os.path.join(C.REPORTS, "findings.json"), "w"), indent=1)

# ------------------------------------------------------------------ figures
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.plot(bpt.index, bpt.values * 100, color=NHS_BLUE, lw=2.4, label="Treated to target")
ax.axhline(80, color=GREY, ls="--", lw=1, label="80% ambition"); ax.axhline(75, color=GREY, ls=":", lw=1, label="75% (CVD MSF, 3 years)")
ax.set_ylabel("%"); ax.set_title("Hypertension: patients treated to target BP (QOF in-year position)", loc="left", color=DARK); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_bp_to_target.png"), dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.2))
bands = [b[0] for b in C.BANDS]
sh = ap[ap.month_start == LATEST].groupby("booking_band").appointments.sum().reindex(bands)
ax.bar(range(7), sh.values / sh.sum() * 100, color=[NHS_BLUE if i == 0 else (RED if i == 6 else "#AEB7BD") for i in range(7)])
ax.set_xticks(range(7)); ax.set_xticklabels([b.replace(" days", "d").replace(" to ", "-") for b in bands])
ax.set_title(f"Appointments by time from booking, {F['latest_month']}", loc="left", color=DARK); ax.set_ylabel("%")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_booking_bands.png"), dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.2))
qs = [1, 2, 3, 4, 5]
ax.bar([f"Q{k}" for k in qs], [F["acsc_by_imd"][k] for k in qs], color=[NHS_BLUE if k == 1 else "#AEB7BD" for k in qs])
ax.set_title("ACSC emergency admissions per 1,000 patients a year, by practice deprivation quintile (Q1 most deprived)", loc="left", color=DARK, fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig3_acsc_by_imd.png"), dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.2))
ks = list(F["whatif"].keys())
ax.bar(ks, [F["whatif"][k]["events"] for k in ks], color=[GREY if k == "0" else NHS_BLUE for k in ks])
ax.set_xlabel("Extra percentage points of hypertensive patients treated to target by March 2027")
ax.set_title("Strokes and heart attacks avoided over 5 years (Size of the Prize NNT, modelled)", loc="left", color=DARK)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig4_whatif.png"), dpi=150); plt.close(fig)
for k in ("population", "appts", "workforce", "hub_effect", "flu65", "childhood_r12", "screening", "hospital", "acsc_ratio_q1_q5",
          "bp_by_imd", "bp_gap_q5_q1_pts", "cervical_gap_pts", "mmr1_by_imd", "w2_by_pcn", "ppg_by_pcn", "mmr1_by_pcn",
          "w2_practice_range", "bp_lowest_practice", "bp_lowest_value", "bp_practices_below_65", "uplift_for_75", "uplift_for_80"):
    print(k, json.dumps(F[k]))
print("ltc latest", F["ltc"]["latest"]); print("ltc py", F["ltc"]["py"]["ind"], F["ltc"]["py"]["hyp_detection"]); print("mar26", F["ltc"]["mar26"]["ind"])
print("whatif", {k: (v["bp_mar27"], v["events"]) for k, v in F["whatif"].items()})
print(open(os.path.join(C.REPORTS, "calibration.md")).read())
