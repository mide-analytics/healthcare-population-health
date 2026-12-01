# Population health & GP primary care (NHS, synthetic data)

Repository: [https://github.com/mide-analytics/healthcare-population-health](https://github.com/mide-analytics/healthcare-population-health)

An NHS board-style dashboard for a fictional place partnership, **Ashdene & Wolds Health and Care Partnership**, built in
**Power BI** and **Tableau** from a Python pipeline. It covers GP access (same day, within 2 weeks, urgent same day, mode,
DNA), the primary care workforce (GPs, nurses, ARRS roles), long-term conditions (prevalence, hypertension detection, QOF-style
indicators), prevention (childhood immunisation, flu, screening), a blood-pressure scenario to March 2027 and inequalities by
practice deprivation.

> **Synthetic data.** The partnership, its PCNs and practices, Ravensmoor ICB and the primary care collaborative are
> fictional. Volumes and performance are calibrated to published NHS England statistics
> ([sources](docs/10_data_sources_and_calibration.md)). No real patient data.

## Headlines (Oct 2026)

| Measure | Latest | Target / England |
|---|---:|---:|
| Registered patients | 384,710 | |
| Clinically urgent seen same day | 80.7% | 90% |
| Appointments within 2 weeks | 78.6% | England 80.8% |
| Patients per GP FTE | 2,295 | England 2,143 |
| Hypertension treated to target | 68.0% | 75% (3 years), 80% ambition |
| MMR1 at 24 months (rolling 12 months) | 87.4% | 95% |
| Flu 65+ (2025/26 final) | 73.4% | 75% |
| Cervical screening 25-49 | 64.7% | 80% |
| ACSC admissions per 1,000 a year | 9.02 | |

5 extra points of hypertension patients treated to target lift modelled BP control in March 2027 from 72.8%
to 77.8%. See [insights](docs/09_insights_and_recommendations.md).

## Dashboard pages
1. **Overview**: six KPI tiles vs same month last year, BP control vs ambition, scorecard, appointments, ACSC by deprivation.
2. **Access & Appointments**: appointments by mode, time from booking, 2-week access by PCN, DNA by booking band.
3. **Workforce & Capacity**: FTE by staff category, ARRS roles, patients per GP by PCN, appointments by staff type.
4. **Long-Term Conditions**: prevalence, indicator achievement, 12 lowest practices on BP control, detection trend.
5. **Prevention & Screening**: childhood immunisation, flu season curves, MMR1 by PCN, screening coverage.
6. **Scenarios & Inequalities**: BP scenarios to March 2027 and gaps by deprivation.

NHS identity colours throughout (NHS Blue #005EB8 and Dark Blue #003087 on Pale Grey #E8EDEE); red is used only for breaches.

![BP treated to target](reports/figures/fig1_bp_to_target.png)

## What is in this repository
| Folder | Contents |
|---|---|
| `scripts/` | Python: data generation, cleaning, validation, and the generators for the Power BI project and Tableau workbook |
| `data/sample/` | 500-row sample of every model table |
| `docs/` | Case study, business problem, data dictionary, DQ report, star schema, KPI catalogue, dashboard spec, insights, sources |
| `reports/` | Findings, calibration and EDA figures |
| `powerbi/` | All DAX (`Model.dax`), Power Query (`queries/*.pq`), theme, README |
| `tableau/` | README, palettes (`nhs_Preferences.tps`), interactivity and label-density reports |

The Power BI project and Tableau workbook files themselves are not in this repository. Rebuild them locally with `scripts/run_all.sh` (`scripts/run_all.ps1` on Windows).

## Rebuild
```bash
python -m pip install -r requirements.txt
bash scripts/run_all.sh
```

Case study: [docs/case-study.md](docs/case-study.md). Windows setup: [docs/11_windows_setup.md](docs/11_windows_setup.md).
