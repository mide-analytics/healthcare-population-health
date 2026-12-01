# 10 Data sources and calibration

**All data in this project is synthetic.** Ashdene & Wolds Health and Care Partnership, its 8 primary care networks and
36 GP practices, Ravensmoor Integrated Care Board and the Ashdene & Wolds Primary Care Collaborative are fictional. No real
patient, practice or NHS data is used. `scripts/generate_data.py` simulates each practice month by month (registered list by
age band, appointments, workforce, QOF-style registers and indicators, immunisations, screening and hospital use). Its
parameters were tuned so the area-level results sit close to the published national figures; `scripts/eda_validate.py`
checks the result and writes `reports/calibration.md`.

## Sources


| Publication | Used for | Link |
|---|---|---|
| Appointments in General Practice, September 2026 (NHS England, published 29 Oct 2026) | Appointments per patient, same day, within 2 weeks, over 28 days, face to face, DNA, clinically urgent seen same day | https://digital.nhs.uk/data-and-information/publications/statistical/appointments-in-general-practice/september-2026 |
| General Practice Workforce, 30 September 2026 | Fully qualified GP FTE, direct patient care staff, patients per GP FTE | https://www.gov.uk/government/statistics/general-practice-workforce-30-september-2026 |
| Quality and Outcomes Framework 2025-26 (prevalence and achievement) | Recorded prevalence of hypertension, depression, obesity; 2024-25 for diabetes, asthma, CKD, CHD, AF, COPD, stroke | https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2025-26 |
| CVDPREVENT data explorer (CVDP007HYP) | Hypertension treated to target, all ages | https://data.cvdprevent.nhs.uk/data-explorer |
| COVER programme report, April 2025 to March 2026 (UKHSA) | 6-in-1 at 12 months, MMR1 at 24 months, MMR2 at 5 years | https://www.gov.uk/government/statistics/cover-of-vaccination-evaluated-rapidly-cover-programme-april-2025-to-march-2026/vaccination-coverage-statistics-for-children-aged-up-to-5-years-england-cover-programme-report-april-2025-to-march-2026 |
| Seasonal influenza vaccine uptake in GP patients, winter 2025 to 2026 (UKHSA) | Flu 65 and over (74.5%), WHO 75% ambition | https://www.gov.uk/government/statistics/seasonal-influenza-vaccine-uptake-in-gp-patients-winter-season-2025-to-2026/seasonal-influenza-vaccine-uptake-in-gp-patients-in-england-winter-season-2025-to-2026 |
| Public Health Outcomes Framework (Fingertips) | Cervical, breast and bowel screening coverage | https://fingertips.phe.org.uk/profile/public-health-outcomes-framework |
| Cardiovascular disease modern service framework | 75% of hypertension treated to target within 3 years, 80% ambition | https://www.gov.uk/government/publications/cardiovascular-disease-modern-service-framework |
| Medium term planning framework 2026/27 to 2028/29 | 90% of clinically urgent appointments same day | https://www.england.nhs.uk/long-read/medium-term-planning-framework-delivering-change-together-2026-27-to-2028-29/ |
| NHS Health Check / UCLPartners "Size of the prize" for high blood pressure | Numbers needed to treat over 5 years (1 stroke per 67, 1 heart attack per 100 treated to target) | https://uclpartners.com/size-of-the-prize-for-high-blood-pressure-preventing-heart-attacks-and-strokes-at-scale/ |
| NHS Outcomes Framework indicator 2.3.i | Emergency admissions for chronic ambulatory care sensitive conditions (indicative, about 800 per 100,000) | (indicative, see note below) |
| NHS identity guidelines: colours | Dashboard palette (NHS Blue #005EB8, NHS Dark Blue #003087, Pale Grey #E8EDEE ...) | https://www.england.nhs.uk/nhsidentity/identity-guidelines/colours/ |


## Calibration result

| Metric | Ashdene & Wolds (synthetic) | England reference | Reference |
|---|---:|---:|---|
| Appointments per 1,000 patients (latest month) | 579.3 | 565.9 | Appointments in General Practice Sep 2026: 34.1m practice appointments, 63m registered (scaled to Oct working days) |
| Booked same day | 44.2% | 45.0% | Appointments in General Practice Sep 2026: 45.0% |
| Within 2 weeks of booking | 78.6% | 80.8% | Appointments in General Practice Sep 2026: 80.8% |
| More than 28 days | 7.0% | 6.3% | Appointments in General Practice Sep 2026: 6.3% |
| Face to face | 60.4% | 59.9% | Appointments in General Practice Sep 2026: 59.9% |
| Did not attend | 4.0% | 4.2% | Appointments in General Practice Sep 2026: 4.2% |
| Clinically urgent seen same day | 80.7% | 78.5% | Appointments in General Practice Sep 2026: 78.5% |
| Patients per fully qualified GP FTE | 2,295.0 | 2,143.0 | General Practice Workforce 30 Sep 2026: 2,143 |
| Hypertension recorded prevalence | 17.3% | 15.8% | QOF 2025-26: 15.8% |
| Diabetes recorded prevalence (adults) | 8.6% | 7.9% | QOF 2024-25: 7.9% (17+) |
| Hypertension treated to target | 68.0% | 68.7% | CVDPREVENT to Sep 2025 (CVDP007HYP, all ages): 68.7% |
| 6-in-1 at 12 months (12 months) | 89.3% | 90.5% | COVER 2025-26: 90.5% |
| MMR1 at 24 months (12 months) | 87.0% | 87.9% | COVER 2025-26: 87.9% |
| MMR2 at 5 years (12 months) | 82.6% | 83.8% | COVER 2025-26: 83.8% |
| Flu 65 and over (2025/26 final) | 73.4% | 74.5% | UKHSA seasonal flu uptake 2025-26: 74.5% |
| Cervical screening 25 to 49 | 64.7% | 66.1% | PHOF / Fingertips 2024: 66.1% |
| Breast screening 53 to 70 | 71.8% | 71.7% | PHOF / Fingertips 2025: 71.7% |
| Bowel screening 60 to 74 | 73.3% | 72.9% | PHOF / Fingertips 2025: 72.9% |
| ACSC emergency admissions per 1,000 a year | 9.0 | 8.0 | NHS Outcomes Framework 2.3.i: ~800 per 100,000 (indicative) |

The area is a little older than England (65+ is 18.7% of patients) and runs a hypertension
case-finding programme, so **recorded hypertension prevalence (17.3%) is above England's 15.8%**
on purpose. Patients per GP are higher than England because two PCNs struggle to recruit. **Indicative values:** the ACSC
"England" figure (NHS Outcomes Framework 2.3.i, about 8 per 1,000 a year), the ARRS FTE density, the achievement levels of
the HbA1c, asthma, COPD, CHD and stroke indicators, the AF 95% target (treated here as the QOF upper threshold) and the shape
of the flu uptake curve by month are plausible values rather than single official statistics. Check the latest releases
before quoting.

## Modelled relationships (what the simulator assumes)

* **List size:** practices grow slowly (0.6% a year); Mill Lane Surgery merged into Millbeck Health
  Centre on 1 April 2025 (its history is restated to the successor code, as NHS England does).
* **Appointments:** demand rises with age, deprivation and winter; booking bands, mode and DNA vary by practice. DNA rates rise
  with deprivation and with time from booking. Same-day access hubs (Ashdene Central, Millbeck, Saltmere Coast; October 2025)
  lift the share of clinically urgent patients seen the same day.
* **Workforce:** GP FTE grows slowly, faster after ARRS funding opened to newly qualified GPs (October 2024); ARRS roles grow
  each year (clinical pharmacists largest).
* **Long-term conditions:** registers follow England prevalence adjusted for age and deprivation; indicators peak at the QOF
  year end (March) and dip in April. The BP programme (pharmacy checks and BP@Home, October 2025) raises detection and BP
  control.
* **Prevention:** childhood coverage and screening fall with deprivation; the MMR catch-up (January 2026) lifts MMR1; flu
  uptake builds from September to March.
* **What-if (`fact_whatif`):** from November 2026 to March 2027 the share of hypertension patients treated to target is
  projected with no change and with 1-10 extra points (ramped in), converted to strokes and heart attacks avoided over 5 years
  with the numbers needed to treat above. These are planning estimates, not forecasts.
