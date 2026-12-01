# 08 Dashboard specification

Six pages, identical in Power BI (1920 x 1080) and Tableau (1600 x 1000). Each page: left navigation rail, NHS Blue banner,
filter strip, six KPI tiles (icon, value, change vs same month last year, footnote), four chart cards and a "What the data
says" card.

| Page | KPI tiles | Charts |
|---|---|---|
| **Overview** | Registered patients, appointments per 1,000, urgent seen same day, BP treated to target, MMR1 at 24 months, ACSC admissions | BP to target vs 75% / 80%, scorecard, appointments per 1,000 by month, ACSC admissions by deprivation |
| **Access & Appointments** | Appointments, booked same day, within 2 weeks, urgent same day, face to face, DNA | Appointments by mode, time from booking (28+ days in red), within 2 weeks by PCN, DNA by booking band |
| **Workforce & Capacity** | GPs per 10,000, patients per GP, ARRS FTE, nurses per 10,000, appointments per clinical FTE, total FTE | FTE by staff category, ARRS roles, patients per GP by PCN, appointments by staff type |
| **Long-Term Conditions** | Hypertension prevalence and detection, BP to target, diabetes HbA1c, AF anticoagulated, COPD reviewed | Prevalence by condition, achievement by indicator, 12 lowest practices on BP control, detection trend |
| **Prevention & Screening** | 6-in-1, MMR1, MMR2 (rolling 12 months), flu 65+ season to date, cervical, bowel | Childhood coverage trend, flu season curves, MMR1 by PCN, screening by programme |
| **Scenarios & Inequalities** | BP to target, extra patients and events avoided at March 2027 (scenario vs no change), BP gap Q5-Q1, ACSC ratio Q1/Q5, MMR1 in Q1 | Events avoided by uplift, projected BP path, scenario table, BP to target by deprivation |

**Design rules:** NHS identity colours (NHS Blue #005EB8, Dark Blue #003087, Bright Blue #0072CE, Light Blue #41B6E6,
Aqua Green #00A499, Pale Grey #E8EDEE background, text #212B32). Red (#DA291C) only for breaches (28+ day waits for an
appointment, off-target status) and worse-than-last-year changes; green (#009639) for better. One bar highlighted (lowest /
highest / largest category), others grey. Frutiger is the NHS font; the reports use Segoe UI as the fallback. No NHS logo (the
partnership is fictional); icons are drawn in code (`scripts/bi/design.py`).

**Interaction:** Power BI: synced slicers (financial year, month, PCN) plus professional type on Access and IMD quintile on
Long-Term Conditions and Prevention; every visual cross-filters; Power BI navigation buttons and Reset filters. The Scenarios page has
a single-select **Extra pts treated to target (what-if)** slicer (0-10, default 5); the scenario visuals use their own month axis
(Nov-26 to Mar-27) and follow the PCN slicer. Tableau: month range, PCN and IMD quintile quick filters on pages 2-6 (one data
source per page; the scenario sheets are area-level and are not filtered), filter actions on the PCN, practice and IMD bars
(click again to clear), page navigation by the dashboard tabs (the rail shows the page captions). The Tableau scenario tiles show the 5-point scenario. See
`tableau/interactivity_report.txt`.
