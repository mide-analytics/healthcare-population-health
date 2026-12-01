# 02 Scenario and data generation

Run `python scripts/generate_data.py` (seed fixed in `scripts/config.py`, so results repeat). It simulates
1 April 2024 to 31 October 2026 (FY2024/25, FY2025/26 and months 1-7 of FY2026/27) for 37 practice codes (36 after the merger).

| Raw extract (`data/raw/`) | Shape | Notes |
|---|---|---|
| `practice_register` | One row per practice code | Name, PCN, IMD quintile, setting, lat / long (includes the retired code) |
| `practice_list_size` | Month x practice x age band | Registered patients |
| `gp_appointments` | Month x practice x mode x professional x booking band x urgency x status | GPAD-style counts |
| `gp_workforce` | Month x practice x staff group | FTE |
| `qof_ltc` | Month x practice x condition | List, register, expected register, indicator numerator / denominator |
| `vaccinations` | Month x practice x programme | Eligible, vaccinated (childhood monthly cohorts; flu season to date) |
| `screening` | Month x practice x programme | Eligible, screened within the interval |
| `hospital_use` | Month x practice x category | Emergency admissions, ACSC admissions, A&E attendances |

**Events built into the timeline**
* Oct 2024: ARRS funding opens to recently qualified GPs.
* Apr 2025: Mill Lane Surgery merges into Millbeck Health Centre.
* Oct 2025: BP programme (pharmacy "Know Your Numbers" checks, BP@Home) and same-day access hubs in three PCNs.
* Jan 2026: MMR catch-up call and recall for under-5s.
* QOF year end every March; winter demand peaks; bank holidays reduce working days.

**Data quality issues injected on purpose** (retired practice code, mode aliases, booking bands in mixed case, a duplicate
practice submission, a missing workforce return, negative FTE, numerators above denominators, unmatched hospital activity)
are fixed or flagged by `scripts/clean_transform.py`; see [05 Data quality report](05_data_quality_report.md).
