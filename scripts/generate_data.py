"""Generate the SYNTHETIC population health and GP primary care dataset for the fictional Ashdene & Wolds Health and Care
Partnership (Ravensmoor ICB): 36 GP practices in 8 primary care networks (PCNs), April 2024 - October 2026.

Extracts (data/raw/*.csv.gz), shaped like the public NHS England / UKHSA publications they imitate:
  practice_list_size      registered patients by practice x month x age band       (Patients Registered at a GP Practice)
  gp_appointments         practice x month x mode x HCP type x booking band x urgency x status   (Appointments in General Practice)
  gp_workforce            practice x month x staff group FTE                         (General Practice Workforce + PCN workforce)
  qof_ltc                 practice x month x condition: register, expected, indicator numerator / denominator  (QOF / CVDPREVENT)
  vaccinations            practice x month x programme: eligible cohort, vaccinated  (COVER / seasonal flu uptake)
  screening               practice x month x programme: eligible, adequately screened (cancer screening coverage)
  hospital_use            practice x month x category: ACSC / emergency admissions, A&E attendances  (SUS-style, by GP practice)

Modelled change points: Oct 2024 ARRS GPs; Apr 2025 Mill Lane Surgery merges into Millbeck Health Centre; Oct 2025 'Know Your
Numbers' BP case finding (pharmacy checks + BP@Home) and same-day access hubs in three deprived PCNs; Jan 2026 MMR catch-up.
Deprivation gradients follow the direction and rough size of the published England gaps (Q1 = most deprived).
Data-quality issues are injected on purpose for scripts/clean_transform.py. SYNTHETIC DATA - no real patients or practices.
"""
import os
import zlib

import numpy as np
import pandas as pd

import config as C

rng = np.random.default_rng(C.SEED)
os.makedirs(C.RAW, exist_ok=True)
START, END = pd.Timestamp(C.START), pd.Timestamp(C.END)
MONTHS = pd.date_range(START, END, freq="MS")
BH = set(pd.to_datetime(C.BANK_HOLIDAYS))
OLD, NEW, MERGE_DATE = C.MERGER[0], C.MERGER[1], pd.Timestamp(C.MERGER[2])
BP0, HUB0, ARRS0, MMR0 = map(pd.Timestamp, (C.BP_PROGRAMME, C.SAME_DAY_HUB, C.ARRS_GP, C.MMR_CATCH_UP))
HUB_PCNS = {"P01", "P03", "P05"}


def save(df, name):
    df.to_csv(os.path.join(C.RAW, name + ".csv.gz"), index=False, compression="gzip")
    print(f"  {name}: {len(df):,} rows")


def working_days(m):
    d = pd.date_range(m, m + pd.offsets.MonthEnd(0))
    return int(sum((x.dayofweek < 5) and (x not in BH) for x in d))


def fy(m):
    return m.year if m.month >= 4 else m.year - 1


def ramp(t, t0, months):
    return float(np.clip(((t.year - t0.year) * 12 + t.month - t0.month + 1) / months, 0, 1))


# ------------------------------------------------------------------ practices
names = [n for n in C.PRACTICE_NAMES if n not in ("Millbeck Health Centre", "Mill Lane Surgery")]
prac, it = [], iter(names)
SIZE = {"Urban": 11800, "Suburban": 10200, "Coastal": 9300, "Rural": 6800, "Market town": 9000}
for i, (pid, pname, short, setting, lat, lon, n, imds, prof) in enumerate(C.PCNS, start=1):
    for k in range(n):
        code = f"X80{i}{k + 1:02d}"
        nm = "Millbeck Health Centre" if code == NEW else next(it)
        size = SIZE[setting] * rng.lognormal(0, 0.32)
        prac.append(dict(practice_code=code, practice_name=nm, pcn_id=pid, imd_quintile=imds[k], setting=setting, profile=prof,
                         lat=lat + rng.normal(0, .012), lon=lon + rng.normal(0, .02), list_oct26=size))
prac.append(dict(practice_code=OLD, practice_name="Mill Lane Surgery", pcn_id="P03", imd_quintile=1, setting="Urban", profile="young",
                 lat=54.0580, lon=-0.4840, list_oct26=4300.0))
PR = pd.DataFrame(prac)
PR.loc[PR.practice_code == NEW, "list_oct26"] = 9800.0
PR["dep_z"] = (3 - PR.imd_quintile) / 2                      # +1 = most deprived quintile, -1 = least deprived
for c, s in [("e_access", .9), ("e_dna", .12), ("e_bp", .022), ("e_vacc", .018), ("e_screen", .022), ("e_gp", .11),
             ("e_appt", .07), ("e_ltc", .06), ("e_hosp", .08)]:
    PR[c] = rng.normal(0, s, len(PR))
PR.loc[PR.practice_code == "X80102", ["e_access", "e_bp"]] = [-1.9, -0.04]    # one struggling practice (single-handed list)
PR.loc[PR.practice_code == "X80703", ["e_access", "e_bp"]] = [1.6, 0.035]     # one exemplar
GROWTH = {"Urban": .009, "Suburban": .006, "Coastal": -.002, "Rural": .003, "Market town": .005}
pd.DataFrame(PR[["practice_code", "practice_name", "pcn_id", "imd_quintile", "setting", "lat", "lon"]]).to_csv(
    os.path.join(C.RAW, "practice_register.csv"), index=False)


def list_size(p, m):
    yrs = (m - pd.Timestamp("2026-10-01")).days / 365.25
    base = p.list_oct26 * (1 + GROWTH[p.setting]) ** yrs
    if p.practice_code == NEW and m < MERGE_DATE:
        base -= 4300.0 * 0.98
    if p.practice_code == OLD:
        base = 4300.0 * (1 - 0.01 * yrs) if m < MERGE_DATE else 0
    return max(base, 0)


ENG65 = .177
lst, appt, wf, ltc, vac, scr, hosp = [], [], [], [], [], [], []
BAND = C.BANDS
b_all = np.array([b[2] for b in BAND]); b_urg = np.array([b[3] for b in BAND]); b_dna = np.array([b[4] for b in BAND])
b_non = (b_all - C.URGENT_SHARE * b_urg) / (1 - C.URGENT_SHARE)
MODE_BY_HCP = {"GP": [.50, .40, .07, .008, .022], "Nurse": [.85, .10, .02, .004, .026], "Other direct patient care": [.57, .31, .09, .006, .024]}
MODE_DNA = np.array([1.18, .52, .62, .25, 1.0])
SEASON = {1: 1.03, 2: 1.02, 3: 1.0, 4: .97, 5: .98, 6: .99, 7: .97, 8: .92, 9: 1.0, 10: 1.04, 11: 1.04, 12: .95}
QOF_SHAPE = {4: -3.0, 5: -3.6, 6: -3.8, 7: -3.0, 8: -2.4, 9: -1.8, 10: -1.2, 11: -0.6, 12: 0.0, 1: 0.9, 2: 2.0, 3: 3.6}
FY_SHIFT = {2024: -2.5, 2025: 0.0, 2026: 1.5}
AGE_W = np.array([1.05, .50, .75, 1.0, 1.65, 2.3])
PCN_ARRS = {p[0]: rng.normal(1, .12) for p in C.PCNS}
PCN_ARRS["P06"] = 0.72                                            # rural PCN struggles to recruit ARRS roles

for m in MONTHS:
    wd = working_days(m)
    f = fy(m)
    yrs = (m - START).days / 365.25
    for _, p in PR.iterrows():
        L = list_size(p, m)
        if L <= 0:
            continue
        sh = np.array(C.AGE_SHARE[p.profile]) * rng.normal(1, .01, 6)
        sh /= sh.sum()
        pop = L * sh
        for a, v in zip(C.AGE_BANDS, pop):
            lst.append((m, p.practice_code, a, int(round(v))))
        s65 = sh[4] + sh[5]
        age_f = s65 / ENG65
        # ---------------- appointments
        hub = p.pcn_id in HUB_PCNS and m >= HUB0
        rate = 0.0233 * wd * SEASON[m.month] * (1 + .025 * yrs) * (1 + .06 * p.dep_z) * (1 + p.e_appt) * float(AGE_W @ sh) / 0.994
        total = L * rate
        other_shift = .015 * yrs + (.01 if m >= ARRS0 else 0)
        hcp_sh = np.array([.444 * (1 + p.e_gp) - other_shift / 2, .196 - other_shift / 4, 0])
        hcp_sh[2] = 1 - hcp_sh[:2].sum()
        winter = 1.08 if m.month in (11, 12, 1) else 1.0
        urg_same = .760 + .012 * yrs + (.045 * ramp(m, HUB0, 6) if hub else 0) + .02 * np.tanh(p.e_access)
        bu = b_urg.copy(); bu[0] = urg_same; bu[1:] = b_urg[1:] / b_urg[1:].sum() * (1 - urg_same)
        for h_i, (h, _) in enumerate(C.HCP):
            bn = b_non.copy()
            bn[0] *= {"GP": 1.12, "Nurse": .72}.get(h, 1.0)
            bn[4:] *= np.exp(-.32 * p.e_access) * winter * (1 + .10 * p.dep_z)
            bn /= bn.sum()
            ms = np.array(MODE_BY_HCP[h]); ms[0] += .005 * yrs; ms /= ms.sum()
            for u, (ug, bd) in enumerate((("Urgent", bu), ("Non-urgent", bn))):
                share_u = C.URGENT_SHARE * (1.06 if h == "GP" else .92 if h == "Nurse" else 1.0) if u == 0 else None
                share_u = share_u if u == 0 else 1 - C.URGENT_SHARE * (1.06 if h == "GP" else .92 if h == "Nurse" else 1.0)
                lam = total * hcp_sh[h_i] * share_u * np.outer(bd, ms)
                n = rng.poisson(lam)
                pdna = np.clip(np.outer(b_dna, MODE_DNA) * (1 + .28 * p.dep_z) * np.exp(p.e_dna) * .93, 0, .5)
                dna = rng.binomial(n, pdna)
                unk = rng.binomial(n - dna, .064)
                att = n - dna - unk
                for bi in range(7):
                    for mi in range(5):
                        if n[bi, mi] == 0:
                            continue
                        key = (m, p.practice_code, C.MODES[mi][0], h, BAND[bi][0], ug)
                        appt.append(key + ("Attended", int(att[bi, mi])))
                        appt.append(key + ("DNA", int(dna[bi, mi])))
                        if unk[bi, mi]:
                            appt.append(key + ("Unknown", int(unk[bi, mi])))
        # ---------------- workforce (FTE)
        for g, cat, per10k, arrs, gr in C.STAFF:
            yb = (m - pd.Timestamp("2026-10-01")).days / 365.25
            g_eff = gr if m < pd.Timestamp("2026-04-01") else gr * .3
            fte = L / 1e4 * per10k * (1 + g_eff) ** yb
            if g == "GP (fully qualified)":
                fte *= (1 + p.e_gp - .09 * p.dep_z) * (0.985 if m < ARRS0 else 1.0)
            elif arrs:
                fte *= PCN_ARRS[p.pcn_id] * rng.normal(1, .03)
            else:
                fte *= rng.normal(1, .05)
            wf.append((m, p.practice_code, g, round(max(fte * rng.normal(1, .01), 0), 2)))
        # ---------------- long-term conditions (QOF in-year position)
        adults = pop[2:].sum()
        for code, cond, prev, basis, grad, aexp, ind, ach, gap in C.CONDITIONS:
            den = L if basis == "All ages" else adults
            trend = {"DEP": .04, "OB": .035, "DM": .025, "HYP": .022}.get(code, .01)
            pv = prev * age_f ** (.6 * aexp) * (1 + grad * p.dep_z) * (1 + p.e_ltc) * (1 + trend) ** (yrs - 1.9)
            if code == "HYP":
                pv *= 1 + .028 * ramp(m, BP0, 12)
            reg = rng.poisson(den * pv)
            expct = round(den * C.HYP_EXPECTED * age_f ** .6 * (1 + .06 * p.dep_z)) if code == "HYP" else None
            if ind:
                a_ = ach + (FY_SHIFT[f] * (1.0 if code == "HYP" else .5) + QOF_SHAPE[m.month] * (1 if code != "AF" else .35)) / 100
                a_ += -gap / 200 * p.dep_z + (p.e_bp if code in ("HYP", "CHD", "STIA") else p.e_bp * .6)
                if code == "HYP":
                    a_ -= .006 * ramp(m, BP0, 6) * (1 - ramp(m, BP0 + pd.DateOffset(months=6), 6))  # new diagnoses not yet controlled
                dd = int(round(reg * rng.uniform(.90, .94)))
                nn = rng.binomial(dd, float(np.clip(a_, .3, .99)))
            else:
                dd = nn = None
            ltc.append((m, p.practice_code, code, cond, int(den), int(reg), expct, dd, nn))
        # ---------------- vaccinations
        for prog, grp, cov, gap in C.VACCS:
            if grp == "Childhood":
                elig = rng.poisson(max(pop[0] / 60 * (1.0 if "12 months" in prog else .98), .5))
                c_ = cov - gap / 200 * p.dep_z + p.e_vacc
                if prog.startswith("MMR"):
                    c_ += -.003 * yrs + .016 * ramp(m, MMR0, 6)
                vac.append((m, p.practice_code, prog, "", None, int(elig), rng.binomial(elig, float(np.clip(c_, .5, .99)))))
            else:
                if m.month not in C.FLU_CURVE:
                    continue
                season = f"{fy(m)}/{(fy(m) + 1) % 100:02d}" if m.month >= 4 else f"{m.year - 1}/{m.year % 100:02d}"
                sm = (m.month - 9) % 12 + 1
                L9 = list_size(p, pd.Timestamp(year=m.year if m.month >= 9 else m.year - 1, month=9, day=1))
                sh9 = np.array(C.AGE_SHARE[p.profile])
                if prog == "Flu 65 and over":
                    elig = L9 * (sh9[4] + sh9[5]); fin = C.FLU_FINAL[season] - .007
                elif prog == "Flu under 65 at risk":
                    elig = L9 * sh9[1:4].sum() * .165 * (1 + .12 * p.dep_z); fin = cov
                else:
                    elig = L9 * sh9[0] * .40; fin = cov
                rs = np.random.default_rng(zlib.crc32(f"{p.practice_code}|{prog}|{season}".encode()))
                fin_p = fin - gap / 200 * p.dep_z + p.e_vacc + rs.normal(0, .012)
                vac.append((m, p.practice_code, prog, season, sm, int(round(elig)), int(round(elig * fin_p * C.FLU_CURVE[m.month]))))
        # ---------------- screening coverage
        w = .5
        elig_map = {"Cervical 25 to 49": w * (pop[2] * 15 / 22 + pop[3] * 10 / 25), "Cervical 50 to 64": w * pop[3] * 15 / 25,
                    "Breast 53 to 70": w * (pop[3] * 12 / 25 + pop[4] * 6 / 15), "Bowel 60 to 74": pop[3] * 5 / 25 + pop[4] * 10 / 15}
        for prog, grp, cov, gap in C.SCREENS:
            tr = {"Bowel 60 to 74": .006, "Cervical 25 to 49": -.003, "Breast 53 to 70": .004}.get(prog, 0)
            c_ = cov + tr * (yrs - 1.6) - gap / 200 * p.dep_z + p.e_screen - (.02 if p.profile == "young" and grp == "Cervical" else 0)
            e = int(round(elig_map[prog]))
            scr.append((m, p.practice_code, prog, e, rng.binomial(e, float(np.clip(c_, .4, .95)))))
        # ---------------- hospital use
        for cat, r1000, ratio, wup in C.ADMISSIONS:
            seas = 1 + (wup if m.month in (12, 1, 2) else -wup / 2 if m.month in (6, 7, 8) else 0)
            af = age_f ** (1.4 if cat.startswith("ACSC") else .7 if cat.startswith("Emergency") else .15)
            tr = -.025 * max(0, (m - BP0).days / 365.25) if cat.startswith("ACSC") else .02 * yrs
            lam = L * r1000 / 1000 * (m.days_in_month / 365.25) * seas * af * ratio ** (p.dep_z / 2) * (1 + tr) * (1 + p.e_hosp) * .93
            hosp.append((m, p.practice_code, cat, int(rng.poisson(lam))))

# ------------------------------------------------------------------ raw extracts with injected data-quality issues
ds = lambda s: pd.Series(s).dt.strftime("%Y-%m-%d") if not isinstance(s, str) else s  # noqa: E731
lst = pd.DataFrame(lst, columns=["EXTRACT_DATE", "PRACTICE_CODE", "AGE_BAND", "NUMBER_OF_PATIENTS"])
save(lst.assign(EXTRACT_DATE=lst.EXTRACT_DATE.dt.strftime("%Y-%m-%d")), "practice_list_size")

ap = pd.DataFrame(appt, columns=["APPOINTMENT_MONTH", "GP_CODE", "APPT_MODE", "HCP_TYPE", "TIME_BETWEEN_BOOK_AND_APPT", "URGENCY",
                                 "APPT_STATUS", "COUNT_OF_APPOINTMENTS"])
ap["APPOINTMENT_MONTH"] = ap.APPOINTMENT_MONTH.dt.strftime("%b%Y").str.upper()        # e.g. OCT2026, as in the NHS files
stale = ap[(ap.GP_CODE == NEW) & (ap.APPOINTMENT_MONTH.isin(["APR2025", "MAY2025"]))].sample(frac=.3, random_state=1).index
ap.loc[stale, "GP_CODE"] = OLD                                                       # rows still submitted under the retired code
ali = ap.sample(frac=.05, random_state=2).index
ap.loc[ali, "APPT_MODE"] = ap.loc[ali, "APPT_MODE"].replace({"Online / video": "Video Conference/Online", "Face to face": "Face-to-Face"})
ali = ap.sample(frac=.04, random_state=3).index
ap.loc[ali, "TIME_BETWEEN_BOOK_AND_APPT"] = ap.loc[ali, "TIME_BETWEEN_BOOK_AND_APPT"].str.replace("days", "Days").str.replace("day", "Day")
dup = ap[(ap.GP_CODE == "X80402") & (ap.APPOINTMENT_MONTH == "JAN2026")]
ap = pd.concat([ap, dup], ignore_index=True)                                       # practice resubmitted January 2026
save(ap, "gp_appointments")

wf = pd.DataFrame(wf, columns=["MONTH", "PRACTICE_CODE", "STAFF_GROUP", "FTE"])
gap_rows = (wf.PRACTICE_CODE == "X80602") & (wf.MONTH == pd.Timestamp("2025-06-01"))
wf = wf[~gap_rows]                                                                  # missing June 2025 workforce return
neg = wf.sample(n=12, random_state=4).index
wf.loc[neg, "FTE"] = -wf.loc[neg, "FTE"]                                            # sign keyed wrongly
save(wf.assign(MONTH=wf.MONTH.dt.strftime("%Y-%m-%d")), "gp_workforce")

ltc = pd.DataFrame(ltc, columns=["MONTH", "PRACTICE_CODE", "CONDITION_CODE", "CONDITION", "LIST_DENOMINATOR", "REGISTER",
                                 "EXPECTED_PREVALENCE", "INDICATOR_DENOMINATOR", "INDICATOR_NUMERATOR"])
bad = ltc[ltc.INDICATOR_DENOMINATOR.notna()].sample(n=9, random_state=5).index
ltc.loc[bad, "INDICATOR_NUMERATOR"] = ltc.loc[bad, "INDICATOR_DENOMINATOR"] + 7                # numerator > denominator
save(ltc.assign(MONTH=ltc.MONTH.dt.strftime("%Y-%m-%d")), "qof_ltc")

vac = pd.DataFrame(vac, columns=["MONTH", "PRACTICE_CODE", "PROGRAMME", "SEASON", "SEASON_MONTH", "ELIGIBLE", "VACCINATED"])
save(vac.assign(MONTH=vac.MONTH.dt.strftime("%Y-%m-%d")), "vaccinations")
scr = pd.DataFrame(scr, columns=["MONTH", "PRACTICE_CODE", "PROGRAMME", "ELIGIBLE", "SCREENED"])
save(scr.assign(MONTH=scr.MONTH.dt.strftime("%Y-%m-%d")), "screening")
hosp = pd.DataFrame(hosp, columns=["MONTH", "PRACTICE_CODE", "CATEGORY", "COUNT"])
hosp.loc[hosp.sample(n=6, random_state=6).index, "PRACTICE_CODE"] = "UNKNOWN"                     # unregistered / unmatched patients
save(hosp.assign(MONTH=hosp.MONTH.dt.strftime("%Y-%m-%d")), "hospital_use")
