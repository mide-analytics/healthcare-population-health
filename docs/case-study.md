# Case study: population health and GP primary care (NHS, synthetic)

**The ask.** A fictional place partnership, Ashdene & Wolds Health and Care Partnership (384,710 patients,
36 practices, 8 PCNs), wanted one dashboard for GP access, workforce, long-term
conditions, prevention and inequalities, with a blood-pressure scenario, in Power BI and Tableau.

**What I built**
* A Python pipeline simulating every practice month by month (list by age, GPAD-style appointments, workforce, QOF-style
  registers and indicators, COVER-style immunisation, flu, screening, hospital use), calibrated to NHS England statistics.
* Realistic data quality problems (a practice merger, duplicates, a missing return, impossible values), then a cleaning step
  with a published DQ report.
* A star schema with 263 DAX measures (stock vs flow logic, rolling 12 months, a what-if slicer) and a 10-extract
  Tableau workbook with the same definitions.
* Six NHS-branded pages: Overview, Access & Appointments, Workforce & Capacity, Long-Term Conditions, Prevention & Screening,
  Scenarios & Inequalities.

**What it shows** (synthetic data)
* 80.7% of urgent patients seen the same day (target 90%); same-day hubs lifted it from 76% to 81%.
* 68.0% of hypertension patients treated to target; 5 extra points would mean 3,106 more patients and about
  77 strokes and heart attacks avoided over 5 years.
* The most deprived practices have 1.58 times the ACSC admission rate of the least deprived and 5.8 points lower BP control.

**Skills:** Python (pandas, NumPy, matplotlib, Pillow), simulation and calibration, data quality, dimensional modelling,
DAX, Power Query, Power BI PBIR / TMDL, Tableau (LODs, filter actions, dashboard design), NHS primary care and population
health metrics (GPAD, QOF, CVDPREVENT, COVER, Core20PLUS5).
