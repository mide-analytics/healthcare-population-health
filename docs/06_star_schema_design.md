# 06 Star schema design

Power BI model (`powerbi/Model.dax`, `powerbi/queries/*.pq`): 21 tables (19 CSV tables, the disconnected `BP Uplift`
what-if table and `_Measures`), 24 single-direction many-to-one relationships, 263 measures.

| Facts | Grain | Dimensions |
|---|---|---|
| `fact_population` | Month x practice x age band | date (month start), practice, age band |
| `fact_appointments` | Month x practice x mode x professional x booking band x urgency | date, practice, appointment mode, professional type, booking band |
| `fact_workforce` | Month x practice x staff group | date, practice, staff group |
| `fact_ltc` | Month x practice x condition | date, practice, condition |
| `fact_vaccination` | Month x practice x programme | date, practice, programme |
| `fact_screening` | Month x practice x programme | date, practice, programme |
| `fact_hospital` | Month x practice x category | date, practice |
| `fact_whatif` | BP uplift (0-10) x month (Nov-26 to Mar-27) x PCN | PCN; `BP Uplift` (disconnected, 0-10, default 5) |

`dim_practice` sits under `dim_pcn` (snowflake), so PCN and IMD slicers filter every practice-level fact. Reference table:
`ref_targets` (10 scorecard KPIs with target and polarity).

**Stock vs flow.** List size, workforce, registers, indicator achievement, screening coverage and flu season-to-date are
snapshots, so their measures take the latest month in the filter context instead of adding months; appointments and
admissions are summed. Childhood immunisation and ACSC admissions use rolling 12 months (blank until 12 months exist).
`fact_whatif` is not related to `dim_date` because its months run beyond the data range.

`dim_date` carries the NHS financial year (April-March) hierarchy **Financial Year > Quarter > Month > Day**, with sort-by
columns so months sort April first and booking bands by time. KPI tiles compare the latest month in view with the same month
a year earlier.

Tableau uses 10 pre-aggregated extracts in `tableau/data/` (built by `scripts/bi/build_tableau_data.py`) with the same
definitions; last-year values are precomputed as `Py ...` columns and highlight flags at the latest month, so the workbook
needs no table calculations or parameters. Access, workforce and prevention pages each read one extract that stacks record
types (`Record` = Summary / Mode / Band, Summary / Staff group / Staff type, Childhood / Flu / Screening), so every quick
filter reaches every chart on those pages.
