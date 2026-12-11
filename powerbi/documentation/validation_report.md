# Validation report

Release cutoff June 30, 2026. Desktop acceptance used Power BI Desktop 2.160.1233.0.

## Source and model results

| Check | Status | Evidence |
| --- | --- | --- |
| CSV types, keys, allowed values, cutoff and integrity | Passed | 1,593 source checks and 68 joins audited with zero failures |
| Source reconciliation | Passed | 302 independent reconciliation checks across the release, including historical and July targets |
| SQL-style join/cardinality audit | Passed | No orphan rows or fanout in the audited joins |
| PBIR JSON and Microsoft schemas | Passed | 463 schema and project checks with zero failures |
| TMDL metadata and DAX | Passed | Desktop opened the semantic model and evaluated all 111 explicit measures |
| Runtime baseline | Passed | 62 numerical DAX checks in the Desktop engine with zero failures |
| Business unit and historical date isolation | Passed | Desktop slicers changed appropriate results and July forecast remained anchored to the operational snapshot |
| Source filter scope | Passed | Job boards raised displayed early attrition to 13.0%, with hiring attainment staying at 84.0% and balanced forecast at 31 |
| Baseline reset | Passed | Reset restored January through June 2026 and all business units |
| Desktop open, refresh, save and reopen | Passed | CSV refresh completed, the project saved, and reopening reproduced baseline results |

## Expected and observed

| Metric | Expected | Observed in Desktop |
| --- | ---: | ---: |
| H1 approved planned starts | 200 | 200 |
| H1 actual employee starts | 168 | 168 |
| H1 attainment and variance | 84%, −32 | 84%, −32 |
| Valid acceptance time to fill | 38 days | 38 days |
| Closed cohort, screened and interviewed | 1,600 / 640 / 320 | 1,600 / 640 / 320 |
| Decided / accepted / declined offers | 220 / 180 / 40 | 220 / 180 / 40 |
| Offer acceptance / application conversion | 81.8182% / 11.25% | 81.8182% / 11.25% |
| Eligible 60-day starts and early exits | 107 / 8 | 107 / 8 |
| First 60-day attrition | 7.4766% | 7.4766% |
| July due / eligible candidates | 40 / 62 | 40 / 62 |
| July coverage / seats at risk | 1.55× / 14 | 1.55× / 14 |
| July pipeline-based estimate | 31 | 31 |
| Active WIP / assignment points / effective points | 70 / 107 / 120 | 70 / 107 / 120 |
| Team utilization | 89.1667% | 89.1667% |
| Current / balanced overload points | 19 / 0 | 19 / 0 |
| Current / balanced July forecast | 29 / 31 | 29 / 31 |
| July forecast uplift / remaining gap | +2 / 9 | +2 / 9 |
| H2 balanced-start estimate / remaining gap | 177.52 / 32.48 | 177.52 / 32.48 |

Selections were checked in Desktop. Sales produced current and balanced forecast estimates of 8 and 10 while team utilization stayed 89.2%. Adding January 2025 changed historical delivery from 168 of 200 to 184 of 220, while July estimates stayed at 29 and 31. Reset restored 168 of 200 and all-unit July estimates. The live reconciliation also tests source attribution, scenario isolation, future-month blanks and the fixed snapshot.

## Reproduce

- Run **py -B powerbi/scripts/validate_sources.py** to repeat the independent CSV audit. [Data reconciliation](../validation/data_reconciliation.csv)
- Run **uv run --no-project --with jsonschema python -B powerbi/scripts/validate_project.py** from the workspace root to verify published JSON schemas, relationships, field references, layout and resource links. [Schema validation details](../validation/schema_validation_report.json)
- Open and refresh the project in Desktop, then run the [DAX reconciliation](../validation/measure_validation_queries.dax) in DAX Query View. On the Store installation, the PowerShell runner also exports [live baseline rows](../validation/desktop_dax_baseline.csv) and [measure execution results](../validation/desktop_dax_measure_execution.csv).

## Limitations and unexecuted tests

The original mockups and workbook were absent. The workbook scenarios were checked against the validated Excel-mapping inputs and mart results. Direct workbook comparison was unexecuted. Refresh verification covers this Windows workspace and the local CSV source. Cross-machine refresh and publishing to the Power BI Service were outside the acceptance run.

The July scenario uses normalized time to fill, planning throughput and assumed yields. H2 extends those estimates with aggregate base inputs. Retention values depend on complete 60-day observation and cohort size.
