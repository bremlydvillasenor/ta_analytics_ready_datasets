# Dataset completion report

The synthetic dataset uses seed 42 and the June 30, 2026 cutoff. Its targets are illustrative and its forecasts have not been validated against actual organizational outcomes.

## Dataset architecture and independent quality results

The model separates conformed dimensions, transactional Finance, ATS, HRIS and TA Operations facts, and derived analytics marts. Finance plans and actual ATS events link through seats. Candidate, application, offer, and employment keys preserve distinct grains. Scenario ownership is independent of actual assignments.

The independent validator passed 1,593 of 1,593 checks, including 302 expected-versus-observed reconciliation results. There were zero primary-key, foreign-key, or actual-date cutoff violations. The 68 audited joins had zero orphans and zero fan-out rows. Regeneration in an empty directory produced identical SHA-256 hashes for all 33 analytical CSVs and again passed the independent validator.

[Validation results](../validation/validation_report.csv) · [Reconciliation results](../validation/reconciliation_summary.csv) · [Join audit](../validation/join_audit.csv) · [Manifest](../validation/generation_manifest.json)

## H1 dashboard reconciliation

| Metric | Expected | Observed |
| --- | --- | --- |
| H1 plan | 200 | 200 |
| H1 actual starts | 168 | 168 |
| H1 variance | -32 | -32 |
| H1 attainment | 0.84 | 0.84 |
| H1 valid acceptance mean calendar days | 38 | 38 |
| Closed H1 application cohort closed applications | 1600 | 1600 |
| Closed H1 application cohort accepted offers | 180 | 180 |
| Closed H1 application cohort acceptance rate | 0.8181818181818181818181818182 | 0.8181818181818181818181818182 |

H1 early attrition was 8 of 107 mature starts (7.5% displayed). The observed 38-day mean time to fill compares with the illustrative 35-day business target. The 180 accepted offers include 12 rescissions or pre-start withdrawals. See the complete reconciliation below for the source-level and monthly results.

## July capacity and H2 workforce plan

The approved H2 plan has 210 seats, with 70 already active and 140 future planned on June 30. The 40 active July seats have 62 eligible candidates, giving 1.55 coverage, and 14 are at risk. July active work across all target months totals 70 seats and 107 points against 120 effective capacity points. Moving SAL-B from Recruiter 1 to Recruiter 6 reduces overload from 19 points to zero. The candidate pool supports 31 expected starts. The current allocation yields 29 constrained expected starts and the balanced allocation yields 31, leaving a nine-start July gap.

The scenarios are alternatives for the same July demand. Each H2 total combines one July scenario with all five later base-plan months. A displayed pipeline projection can equal demand because the measure caps it at demand. The binding label identifies the actual minimum among raw pool conversion, demand and capacity.

| Period | Allocation | Demand | Expected starts | Gap |
| --- | --- | --- | --- | --- |
| 2026-07 | balanced_allocation | 40 | 31.00 | 9.00 |
| 2026-07 | current_allocation | 40 | 29.00 | 11.00 |
| 2026-08 | h2_base_plan | 32 | 28.40 | 3.60 |
| 2026-09 | h2_base_plan | 36 | 30.82 | 5.18 |
| 2026-10 | h2_base_plan | 38 | 31.96 | 6.04 |
| 2026-11 | h2_base_plan | 34 | 29.80 | 4.20 |
| 2026-12 | h2_base_plan | 30 | 25.54 | 4.46 |
| H2 total | current_allocation | 210 | 175.52 | 34.48 |
| H2 total | balanced_allocation | 210 | 177.52 | 32.48 |

## Embedded stories

1. The hiring delivery gap grows from one start in January to 32 in June. Track baseline plan and actual start dates independently.
2. Team utilization masks Recruiter 1’s overload. Compare July allocation scenarios and test the compatible SAL-B transfer.
3. July risk differs by business unit. Sales and Customer Success face thin pipelines. Two Engineering seats have late-stage delays near their targets.
4. The closed application cohort contains 40 declines. Compare compensation mismatch, competing offers, process length and other reasons by role and business unit.
5. Compare source contribution and hiring speed with mature-cohort retention. Show sample sizes and interpret the patterns as associations.

See [data stories](data_stories.md) for the model views and interpretation.

## Import and regeneration

In Power BI, import the UTF-8 CSVs and apply the field types and date roles in the [Power BI mapping](power_bi_mapping.md). In Excel, use Power Query and the workbook worksheet instructions in the [Excel model mapping](excel_model_mapping.md). For local regeneration from the package root, run `python scripts/generate_synthetic_data.py` and then `python scripts/validate_data.py`. Both commands support `--root PATH` for an isolated output directory. See the [README](README.md) for details.

## Analytical table inventory

| File | Grain | Rows |
| --- | --- | --- |
| data/dimensions/dim_date.csv | One row per calendar date from January 1, 2025 through December 31, 2026 | 730 |
| data/dimensions/dim_business_unit.csv | One row per effective-dated business unit version | 5 |
| data/dimensions/dim_location.csv | One row per recruitment location | 3 |
| data/dimensions/dim_role.csv | One row per standardized job profile | 11 |
| data/dimensions/dim_recruiter.csv | One row per recruiter | 6 |
| data/dimensions/dim_recruiter_skill.csv | One row per recruiter and business-unit specialization | 24 |
| data/dimensions/dim_source.csv | One row per candidate acquisition source | 4 |
| data/dimensions/dim_candidate.csv | One row per unique candidate | 4416 |
| data/dimensions/dim_stage.csv | One row per recruitment stage | 7 |
| data/dimensions/dim_workload_group.csv | One row per workload group | 8 |
| data/facts/fct_hiring_plan.csv | One approved or forecasted staffing requirement per hiring seat | 742 |
| data/facts/fct_requisition.csv | One row per requisition | 458 |
| data/facts/fct_hiring_seat.csv | One row per individual hiring seat | 742 |
| data/facts/fct_seat_status_event.csv | One recorded lifecycle change per hiring seat | 2355 |
| data/facts/fct_recruiter_assignment.csv | One actual recruiter ownership interval per hiring seat | 720 |
| data/facts/fct_application.csv | One candidate application to one seat | 4710 |
| data/facts/fct_application_stage_event.csv | One observed entry into a recruitment stage per application | 10326 |
| data/facts/fct_interview.csv | One interview appointment per application | 2977 |
| data/facts/fct_offer.csv | One offer record per application | 656 |
| data/facts/fct_employment.csv | One actual employment spell | 450 |
| data/facts/fct_recruiter_capacity.csv | One recruiter capacity record per calendar month | 144 |
| data/facts/fct_scenario_allocation.csv | One scenario-specific assignment per active workload group | 16 |
| data/facts/fct_planning_assumption.csv | One planning assumption per parameter and forecast period | 9 |
| data/facts/fct_future_forecast_input.csv | One future planning estimate per business unit and month from August through December 2026 | 20 |
| data/marts/mart_hiring_delivery_monthly.csv | One month × business unit | 96 |
| data/marts/mart_seat_snapshot.csv | One hiring seat × June 30 operational snapshot | 742 |
| data/marts/mart_pipeline_snapshot.csv | One active application at the cutoff | 186 |
| data/marts/mart_funnel_cohort_monthly.csv | One application submission month × business unit × source × cohort scope | 568 |
| data/marts/mart_source_quality_monthly.csv | One actual start month × business unit × recruitment source | 222 |
| data/marts/mart_recruiter_daily_workload.csv | One actual calendar date × recruiter × business unit | 13104 |
| data/marts/mart_capacity_workload_group.csv | One active workload group at the June 30 snapshot | 8 |
| data/marts/mart_recruiter_capacity_scenario.csv | One recruiter × allocation scenario × forecast month | 12 |
| data/marts/mart_hiring_forecast_monthly.csv | One forecast month × business unit × scenario | 28 |

## Complete package inventory

- `config/generation_config.json`
- `config/quotas.json`
- `config/schema_contract.json`
- `data/dimensions/dim_business_unit.csv`
- `data/dimensions/dim_candidate.csv`
- `data/dimensions/dim_date.csv`
- `data/dimensions/dim_location.csv`
- `data/dimensions/dim_recruiter.csv`
- `data/dimensions/dim_recruiter_skill.csv`
- `data/dimensions/dim_role.csv`
- `data/dimensions/dim_source.csv`
- `data/dimensions/dim_stage.csv`
- `data/dimensions/dim_workload_group.csv`
- `data/facts/fct_application.csv`
- `data/facts/fct_application_stage_event.csv`
- `data/facts/fct_employment.csv`
- `data/facts/fct_future_forecast_input.csv`
- `data/facts/fct_hiring_plan.csv`
- `data/facts/fct_hiring_seat.csv`
- `data/facts/fct_interview.csv`
- `data/facts/fct_offer.csv`
- `data/facts/fct_planning_assumption.csv`
- `data/facts/fct_recruiter_assignment.csv`
- `data/facts/fct_recruiter_capacity.csv`
- `data/facts/fct_requisition.csv`
- `data/facts/fct_scenario_allocation.csv`
- `data/facts/fct_seat_status_event.csv`
- `data/marts/mart_capacity_workload_group.csv`
- `data/marts/mart_funnel_cohort_monthly.csv`
- `data/marts/mart_hiring_delivery_monthly.csv`
- `data/marts/mart_hiring_forecast_monthly.csv`
- `data/marts/mart_pipeline_snapshot.csv`
- `data/marts/mart_recruiter_capacity_scenario.csv`
- `data/marts/mart_recruiter_daily_workload.csv`
- `data/marts/mart_seat_snapshot.csv`
- `data/marts/mart_source_quality_monthly.csv`
- `documentation/completion_report.md`
- `documentation/data_dictionary.csv`
- `documentation/data_stories.md`
- `documentation/excel_model_mapping.md`
- `documentation/metric_definitions.csv`
- `documentation/power_bi_mapping.md`
- `documentation/README.md`
- `documentation/table_relationships.csv`
- `scripts/active.py`
- `scripts/audit_integrity.py`
- `scripts/audit_marts.py`
- `scripts/audit_reconciliation.py`
- `scripts/audit_schema.json`
- `scripts/delivery_marts.py`
- `scripts/future.py`
- `scripts/generate_synthetic_data.py`
- `scripts/historical.py`
- `scripts/operations_marts.py`
- `scripts/reference_dimensions.py`
- `scripts/requirements.txt`
- `scripts/validate_data.py`
- `validation/generation_manifest.json`
- `validation/join_audit.csv`
- `validation/reconciliation_summary.csv`
- `validation/validation_report.csv`

## Sample records

The samples show five exported rows from each selected table. The full columns appear in the source CSVs.

### fct_hiring_plan

| plan_seat_id | business_unit_id | baseline_planned_start_date | plan_status |
| --- | --- | --- | --- |
| HIST-PLAN-000001 | SAL | 2025-01-13 | approved |
| HIST-PLAN-000002 | SAL | 2025-01-13 | approved |
| HIST-PLAN-000003 | SAL | 2025-01-24 | approved |
| HIST-PLAN-000004 | SAL | 2025-01-25 | approved |
| HIST-PLAN-000005 | SAL | 2025-01-23 | approved |

### fct_hiring_seat

| seat_id | requisition_id | business_unit_id | seat_status_as_of | current_target_start_date |
| --- | --- | --- | --- | --- |
| HIST-SEAT-000001 | HIST-REQ-000001 | SAL | filled | 2025-01-13 |
| HIST-SEAT-000002 | HIST-REQ-000001 | SAL | filled | 2025-01-13 |
| HIST-SEAT-000003 | HIST-REQ-000002 | SAL | filled | 2025-01-24 |
| HIST-SEAT-000004 | HIST-REQ-000003 | SAL | filled | 2025-01-25 |
| HIST-SEAT-000005 | HIST-REQ-000003 | SAL | cancelled | 2025-01-23 |

### fct_employment

| employment_id | seat_id | source_id | actual_start_date | actual_exit_date |
| --- | --- | --- | --- | --- |
| HIST-EMPLOY-000001 | HIST-SEAT-000001 | direct_sourcing | 2025-01-25 | 2025-03-15 |
| HIST-EMPLOY-000002 | HIST-SEAT-000002 | job_boards | 2025-01-29 |  |
| HIST-EMPLOY-000003 | HIST-SEAT-000003 | employee_referral | 2025-01-27 |  |
| HIST-EMPLOY-000004 | HIST-SEAT-000004 | job_boards | 2025-01-31 | 2025-02-21 |
| HIST-EMPLOY-000005 | HIST-SEAT-000006 | agency | 2025-01-29 | 2025-02-27 |

### mart_hiring_delivery_monthly

| month_start | business_unit_id | approved_planned_starts | actual_starts | hiring_variance |
| --- | --- | --- | --- | --- |
| 2026-01-01 | SAL | 9 | 8 | -1 |
| 2026-01-01 | CS | 6 | 6 | 0 |
| 2026-01-01 | ENG | 6 | 6 | 0 |
| 2026-01-01 | OPS | 4 | 4 | 0 |
| 2026-02-01 | SAL | 11 | 9 | -2 |

### mart_funnel_cohort_monthly

| cohort_month | business_unit_id | source_id | applications | decided_offers |
| --- | --- | --- | --- | --- |
| 2025-01-01 | CS | agency | 7 | 0 |
| 2025-01-01 | CS | agency | 7 | 0 |
| 2025-01-01 | CS | direct_sourcing | 34 | 6 |
| 2025-01-01 | CS | direct_sourcing | 34 | 6 |
| 2025-01-01 | CS | employee_referral | 29 | 3 |

### mart_source_quality_monthly

| start_cohort_month | source_id | total_starts | eligible_60d_starts | early_exits_60d |
| --- | --- | --- | --- | --- |
| 2025-01-01 | direct_sourcing | 2 | 2 | 0 |
| 2025-01-01 | job_boards | 2 | 2 | 0 |
| 2025-01-01 | direct_sourcing | 4 | 4 | 0 |
| 2025-01-01 | agency | 1 | 1 | 0 |
| 2025-01-01 | direct_sourcing | 1 | 1 | 0 |

### mart_seat_snapshot

| seat_id | seat_status | july_due_flag | eligible_late_stage_candidates | primary_risk_reason |
| --- | --- | --- | --- | --- |
| ACT-SEAT-0001 | in_progress | 1 | 2 | on_track |
| ACT-SEAT-0002 | in_progress | 1 | 2 | on_track |
| ACT-SEAT-0003 | in_progress | 1 | 3 | on_track |
| ACT-SEAT-0004 | in_progress | 1 | 2 | on_track |
| ACT-SEAT-0005 | in_progress | 1 | 1 | thin_pipeline |

### mart_capacity_workload_group

| workload_group_id | active_wip_seats | at_risk_seats | demand_points | proposed_recruiter_id |
| --- | --- | --- | --- | --- |
| SAL-A | 13 | 4 | 19.5 | R01 |
| SAL-B | 13 | 4 | 19.5 | R06 |
| CS-A | 9 | 2 | 9.0 | R02 |
| CS-B | 9 | 2 | 9.0 | R02 |
| ENG-A | 8 | 1 | 20.0 | R03 |

### mart_hiring_forecast_monthly

| forecast_month | business_unit_id | scenario_id | approved_hiring_demand | constrained_expected_starts |
| --- | --- | --- | --- | --- |
| 2026-07-01 | SAL | current_allocation | 16 | 7.999999999999999 |
| 2026-07-01 | CS | current_allocation | 10 | 7.0 |
| 2026-07-01 | ENG | current_allocation | 8 | 8 |
| 2026-07-01 | OPS | current_allocation | 6 | 6 |
| 2026-07-01 | SAL | balanced_allocation | 16 | 10.0 |

## All mandatory reconciliation results

| Test | Expected | Observed | Result |
| --- | --- | --- | --- |
| calendar.730 | 730 | 730 | PASS |
| calendar.first | 2025-01-01 | 2025-01-01 | PASS |
| calendar.last | 2026-12-31 | 2026-12-31 | PASS |
| units.exact | ['Customer Success', 'Engineering', 'Operations', 'Sales'] | ['Customer Success', 'Engineering', 'Operations', 'Sales'] | PASS |
| locations.count | True | True | PASS |
| sources.exact | ['agency', 'direct sourcing', 'employee referral', 'job boards'] | ['agency', 'direct sourcing', 'employee referral', 'job boards'] | PASS |
| recruiters.active | ['Recruiter 1', 'Recruiter 2', 'Recruiter 3', 'Recruiter 4', 'Recruiter 5', 'Recruiter 6'] | ['Recruiter 1', 'Recruiter 2', 'Recruiter 3', 'Recruiter 4', 'Recruiter 5', 'Recruiter 6'] | PASS |
| stages.contract | {'applied': (1, 5, '0'), 'screened': (2, 7, '0'), 'interviewed': (3, 7, '0'), 'final_interview': (4, 7, '1'), 'offer_preparation': (5, 5, '1'), 'offer_extended': (6, 5, '1'), 'offer_accepted': (7, 0, '0')} | {'applied': (1, 5, '0'), 'screened': (2, 7, '0'), 'interviewed': (3, 7, '0'), 'final_interview': (4, 7, '1'), 'offer_preparation': (5, 5, '1'), 'offer_extended': (6, 5, '1'), 'offer_accepted': (7, 0, '0')} | PASS |
| h1.2026-01.approved_plan | 25 | 25 | PASS |
| h1.2026-01.starts | 24 | 24 | PASS |
| h1.2026-01.cumulative_plan | 25 | 25 | PASS |
| h1.2026-01.cumulative_actual | 24 | 24 | PASS |
| h1.2026-02.approved_plan | 30 | 30 | PASS |
| h1.2026-02.starts | 27 | 27 | PASS |
| h1.2026-02.cumulative_plan | 55 | 55 | PASS |
| h1.2026-02.cumulative_actual | 51 | 51 | PASS |
| h1.2026-03.approved_plan | 30 | 30 | PASS |
| h1.2026-03.starts | 27 | 27 | PASS |
| h1.2026-03.cumulative_plan | 85 | 85 | PASS |
| h1.2026-03.cumulative_actual | 78 | 78 | PASS |
| h1.2026-04.approved_plan | 35 | 35 | PASS |
| h1.2026-04.starts | 29 | 29 | PASS |
| h1.2026-04.cumulative_plan | 120 | 120 | PASS |
| h1.2026-04.cumulative_actual | 107 | 107 | PASS |
| h1.2026-05.approved_plan | 40 | 40 | PASS |
| h1.2026-05.starts | 32 | 32 | PASS |
| h1.2026-05.cumulative_plan | 160 | 160 | PASS |
| h1.2026-05.cumulative_actual | 139 | 139 | PASS |
| h1.2026-06.approved_plan | 40 | 40 | PASS |
| h1.2026-06.starts | 29 | 29 | PASS |
| h1.2026-06.cumulative_plan | 200 | 200 | PASS |
| h1.2026-06.cumulative_actual | 168 | 168 | PASS |
| h1.plan | 200 | 200 | PASS |
| h1.actual_starts | 168 | 168 | PASS |
| h1.variance | -32 | -32 | PASS |
| h1.attainment | 0.84 | 0.84 | PASS |
| h1.unfilled_state | 32 | 32 | PASS |
| funnel.h1.closed_applications | 1600 | 1600 | PASS |
| funnel.h1.screened | 640 | 640 | PASS |
| funnel.h1.interviewed | 320 | 320 | PASS |
| funnel.h1.decided_offers | 220 | 220 | PASS |
| funnel.h1.accepted_offers | 180 | 180 | PASS |
| funnel.h1.declined_offers | 40 | 40 | PASS |
| funnel.h1.screening_rate | 0.40 | 0.4 | PASS |
| funnel.h1.interview_rate | 0.50 | 0.5 | PASS |
| funnel.h1.offer_rate | 0.6875 | 0.6875 | PASS |
| funnel.h1.acceptance_rate | 0.8181818181818181818181818182 | 0.8181818181818181818181818182 | PASS |
| funnel.h1.overall_conversion | 0.1125 | 0.1125 | PASS |
| funnel.h1.decline.compensation_mismatch | 16 | 16 | PASS |
| funnel.h1.decline.competing_offer | 12 | 12 | PASS |
| funnel.h1.decline.lengthy_process | 8 | 8 | PASS |
| funnel.h1.decline.other | 4 | 4 | PASS |
| h1.unfulfilled_acceptance | 12 | 12 | PASS |
| ttf.valid_population | 168 | 168 | PASS |
| ttf.valid_mean | 38 | 38 | PASS |
| ttf.observed_varied | True | True | PASS |
| ttf.failed_mean | 38 | 38 | PASS |
| ttf.gross_mean | 38 | 38 | PASS |
| source.h1.direct_sourcing.starts | 66 | 66 | PASS |
| source.h1.direct_sourcing.eligible | 40 | 40 | PASS |
| source.h1.direct_sourcing.early_exits | 3 | 3 | PASS |
| source.h1.direct_sourcing.retained | 37 | 37 | PASS |
| source.h1.direct_sourcing.early_attrition | 0.075 | 0.075 | PASS |
| source.h1.employee_referral.starts | 48 | 48 | PASS |
| source.h1.employee_referral.eligible | 32 | 32 | PASS |
| source.h1.employee_referral.early_exits | 1 | 1 | PASS |
| source.h1.employee_referral.retained | 31 | 31 | PASS |
| source.h1.employee_referral.early_attrition | 0.03125 | 0.03125 | PASS |
| source.h1.job_boards.starts | 36 | 36 | PASS |
| source.h1.job_boards.eligible | 23 | 23 | PASS |
| source.h1.job_boards.early_exits | 3 | 3 | PASS |
| source.h1.job_boards.retained | 20 | 20 | PASS |
| source.h1.job_boards.early_attrition | 0.1304347826086956521739130435 | 0.1304347826086956521739130435 | PASS |
| source.h1.agency.starts | 18 | 18 | PASS |
| source.h1.agency.eligible | 12 | 12 | PASS |
| source.h1.agency.early_exits | 1 | 1 | PASS |
| source.h1.agency.retained | 11 | 11 | PASS |
| source.h1.agency.early_attrition | 0.08333333333333333333333333333 | 0.08333333333333333333333333333 | PASS |
| source.h1.all_sources.starts | 168 | 168 | PASS |
| source.h1.all_sources.eligible | 107 | 107 | PASS |
| source.h1.all_sources.early_exits | 8 | 8 | PASS |
| source.h1.all_sources.retained | 99 | 99 | PASS |
| source.h1.all_sources.early_attrition | 0.07476635514018691588785046729 | 0.07476635514018691588785046729 | PASS |
| source.h1.immature | 61 | 61 | PASS |
| july.active_wip | 70 | 70 | PASS |
| july.due_seats | 40 | 40 | PASS |
| july.config.planning_horizon_days | 30 | 30 | PASS |
| july.config.late_stage_start_probability | 0.5 | 0.5 | PASS |
| july.config.offer_to_start_yield | 0.9 | 0.9 | PASS |
| july.config.pipeline_coverage_target | 2 | 2.0 | PASS |
| july.config.time_to_fill_target_days | 35 | 35 | PASS |
| july.config.offer_acceptance_target | 0.85 | 0.85 | PASS |
| july.config.early_attrition_target | 0.05 | 0.05 | PASS |
| july.config.hiring_attainment_target | 1 | 1.0 | PASS |
| july.config.urgent_risk_days_remaining | 14 | 14 | PASS |
| july.eligible_late_candidates | 62 | 62 | PASS |
| july.risk_count | 14 | 14 | PASS |
| july.coverage | 1.55 | 1.55 | PASS |
| july.risk_rate | 0.35 | 0.35 | PASS |
| july.risk_reason.Sales | {'thin_pipeline': 8, 'on_track': 8} | {'thin_pipeline': 8, 'on_track': 8} | PASS |
| july.risk_reason.Customer Success | {'thin_pipeline': 4, 'on_track': 6} | {'on_track': 6, 'thin_pipeline': 4} | PASS |
| july.risk_reason.Engineering | {'stage_delay': 2, 'on_track': 6} | {'stage_delay': 2, 'on_track': 6} | PASS |
| july.risk_reason.Operations | {'on_track': 6} | {'on_track': 6} | PASS |
| h2.approved | 210 | 210 | PASS |
| h2.active | 70 | 70 | PASS |
| h2.planned | 140 | 140 | PASS |
| h2.2026-07.approved | 40 | 40 | PASS |
| h2.2026-07.active | 40 | 40 | PASS |
| h2.2026-08.approved | 32 | 32 | PASS |
| h2.2026-08.active | 20 | 20 | PASS |
| h2.2026-09.approved | 36 | 36 | PASS |
| h2.2026-09.active | 10 | 10 | PASS |
| h2.2026-10.approved | 38 | 38 | PASS |
| h2.2026-10.active | 0 | 0 | PASS |
| h2.2026-11.approved | 34 | 34 | PASS |
| h2.2026-11.active | 0 | 0 | PASS |
| h2.2026-12.approved | 30 | 30 | PASS |
| h2.2026-12.active | 0 | 0 | PASS |
| july.groups | ['CS-A', 'CS-B', 'ENG-A', 'ENG-B', 'OPS-A', 'OPS-B', 'SAL-A', 'SAL-B'] | ['CS-A', 'CS-B', 'ENG-A', 'ENG-B', 'OPS-A', 'OPS-B', 'SAL-A', 'SAL-B'] | PASS |
| july.allocations | 16 | 16 | PASS |
| july.group.SAL-A.unit | Sales | Sales | PASS |
| july.group.SAL-A.due | 8 | 8 | PASS |
| july.group.SAL-A.wip | 13 | 13 | PASS |
| july.group.SAL-A.candidates | 10 | 10 | PASS |
| july.group.SAL-A.risk | 4 | 4 | PASS |
| july.group.SAL-A.actual_owner | ['Recruiter 1'] | ['Recruiter 1'] | PASS |
| july.group.SAL-A.current_owner | Recruiter 1 | Recruiter 1 | PASS |
| july.group.SAL-A.proposed_owner | Recruiter 1 | Recruiter 1 | PASS |
| july.group.SAL-B.unit | Sales | Sales | PASS |
| july.group.SAL-B.due | 8 | 8 | PASS |
| july.group.SAL-B.wip | 13 | 13 | PASS |
| july.group.SAL-B.candidates | 10 | 10 | PASS |
| july.group.SAL-B.risk | 4 | 4 | PASS |
| july.group.SAL-B.actual_owner | ['Recruiter 1'] | ['Recruiter 1'] | PASS |
| july.group.SAL-B.current_owner | Recruiter 1 | Recruiter 1 | PASS |
| july.group.SAL-B.proposed_owner | Recruiter 6 | Recruiter 6 | PASS |
| july.group.CS-A.unit | Customer Success | Customer Success | PASS |
| july.group.CS-A.due | 5 | 5 | PASS |
| july.group.CS-A.wip | 9 | 9 | PASS |
| july.group.CS-A.candidates | 7 | 7 | PASS |
| july.group.CS-A.risk | 2 | 2 | PASS |
| july.group.CS-A.actual_owner | ['Recruiter 2'] | ['Recruiter 2'] | PASS |
| july.group.CS-A.current_owner | Recruiter 2 | Recruiter 2 | PASS |
| july.group.CS-A.proposed_owner | Recruiter 2 | Recruiter 2 | PASS |
| july.group.CS-B.unit | Customer Success | Customer Success | PASS |
| july.group.CS-B.due | 5 | 5 | PASS |
| july.group.CS-B.wip | 9 | 9 | PASS |
| july.group.CS-B.candidates | 7 | 7 | PASS |
| july.group.CS-B.risk | 2 | 2 | PASS |
| july.group.CS-B.actual_owner | ['Recruiter 2'] | ['Recruiter 2'] | PASS |
| july.group.CS-B.current_owner | Recruiter 2 | Recruiter 2 | PASS |
| july.group.CS-B.proposed_owner | Recruiter 2 | Recruiter 2 | PASS |
| july.group.ENG-A.unit | Engineering | Engineering | PASS |
| july.group.ENG-A.due | 4 | 4 | PASS |
| july.group.ENG-A.wip | 8 | 8 | PASS |
| july.group.ENG-A.candidates | 8 | 8 | PASS |
| july.group.ENG-A.risk | 1 | 1 | PASS |
| july.group.ENG-A.actual_owner | ['Recruiter 3'] | ['Recruiter 3'] | PASS |
| july.group.ENG-A.current_owner | Recruiter 3 | Recruiter 3 | PASS |
| july.group.ENG-A.proposed_owner | Recruiter 3 | Recruiter 3 | PASS |
| july.group.ENG-B.unit | Engineering | Engineering | PASS |
| july.group.ENG-B.due | 4 | 4 | PASS |
| july.group.ENG-B.wip | 8 | 8 | PASS |
| july.group.ENG-B.candidates | 8 | 8 | PASS |
| july.group.ENG-B.risk | 1 | 1 | PASS |
| july.group.ENG-B.actual_owner | ['Recruiter 4'] | ['Recruiter 4'] | PASS |
| july.group.ENG-B.current_owner | Recruiter 4 | Recruiter 4 | PASS |
| july.group.ENG-B.proposed_owner | Recruiter 4 | Recruiter 4 | PASS |
| july.group.OPS-A.unit | Operations | Operations | PASS |
| july.group.OPS-A.due | 3 | 3 | PASS |
| july.group.OPS-A.wip | 5 | 5 | PASS |
| july.group.OPS-A.candidates | 6 | 6 | PASS |
| july.group.OPS-A.risk | 0 | 0 | PASS |
| july.group.OPS-A.actual_owner | ['Recruiter 5'] | ['Recruiter 5'] | PASS |
| july.group.OPS-A.current_owner | Recruiter 5 | Recruiter 5 | PASS |
| july.group.OPS-A.proposed_owner | Recruiter 5 | Recruiter 5 | PASS |
| july.group.OPS-B.unit | Operations | Operations | PASS |
| july.group.OPS-B.due | 3 | 3 | PASS |
| july.group.OPS-B.wip | 5 | 5 | PASS |
| july.group.OPS-B.candidates | 6 | 6 | PASS |
| july.group.OPS-B.risk | 0 | 0 | PASS |
| july.group.OPS-B.actual_owner | ['Recruiter 5'] | ['Recruiter 5'] | PASS |
| july.group.OPS-B.current_owner | Recruiter 5 | Recruiter 5 | PASS |
| july.group.OPS-B.proposed_owner | Recruiter 5 | Recruiter 5 | PASS |
| july.team_capacity | 120 | 120.0 | PASS |
| july.recruiter.Recruiter 1.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 1.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 1.effective_capacity_points | 20 | 20.0 | PASS |
| july.recruiter.Recruiter 2.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 2.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 2.effective_capacity_points | 20 | 20.0 | PASS |
| july.recruiter.Recruiter 3.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 3.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 3.effective_capacity_points | 20 | 20.0 | PASS |
| july.recruiter.Recruiter 4.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 4.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 4.effective_capacity_points | 20 | 20.0 | PASS |
| july.recruiter.Recruiter 5.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 5.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 5.effective_capacity_points | 20 | 20.0 | PASS |
| july.recruiter.Recruiter 6.nominal_capacity_points | 25 | 25 | PASS |
| july.recruiter.Recruiter 6.productive_availability_pct | 0.80 | 0.8 | PASS |
| july.recruiter.Recruiter 6.effective_capacity_points | 20 | 20.0 | PASS |
| july.current_allocation.workload | 70 | 70 | PASS |
| july.current_allocation.points | 107 | 107.0 | PASS |
| july.current_allocation.utilization | 0.8916666666666666666666666667 | 0.8916666666666666666666666667 | PASS |
| july.current_allocation.Recruiter 1.wip | 26 | 26 | PASS |
| july.current_allocation.Recruiter 1.points | 39 | 39.0 | PASS |
| july.current_allocation.Recruiter 1.utilization | 1.95 | 1.95 | PASS |
| july.current_allocation.Recruiter 2.wip | 18 | 18 | PASS |
| july.current_allocation.Recruiter 2.points | 18 | 18.0 | PASS |
| july.current_allocation.Recruiter 3.wip | 8 | 8 | PASS |
| july.current_allocation.Recruiter 3.points | 20 | 20.0 | PASS |
| july.current_allocation.Recruiter 4.wip | 8 | 8 | PASS |
| july.current_allocation.Recruiter 4.points | 20 | 20.0 | PASS |
| july.current_allocation.Recruiter 5.wip | 10 | 10 | PASS |
| july.current_allocation.Recruiter 5.points | 10 | 10.0 | PASS |
| july.current_allocation.Recruiter 6.wip | 0 | 0 | PASS |
| july.current_allocation.Recruiter 6.points | 0 | 0 | PASS |
| july.current_allocation.Recruiter 6.utilization | 0 | 0E+1 | PASS |
| july.current_allocation.overload | 19 | 19.0 | PASS |
| july.current_allocation.Sales.due | 16 | 16 | PASS |
| july.current_allocation.Sales.candidates | 20 | 20 | PASS |
| july.current_allocation.Sales.at_risk | 8 | 8 | PASS |
| july.current_allocation.Sales.coverage | 1.25 | 1.25 | PASS |
| july.current_allocation.Sales.pipeline | 10 | 10.0 | PASS |
| july.current_allocation.Sales.capacity | 8 | 8.000000000000000000000000006 | PASS |
| july.current_allocation.Sales.constrained | 8 | 8.000000000000000000000000006 | PASS |
| july.current_allocation.Customer Success.due | 10 | 10 | PASS |
| july.current_allocation.Customer Success.candidates | 14 | 14 | PASS |
| july.current_allocation.Customer Success.at_risk | 4 | 4 | PASS |
| july.current_allocation.Customer Success.coverage | 1.4 | 1.4 | PASS |
| july.current_allocation.Customer Success.pipeline | 7 | 7.0 | PASS |
| july.current_allocation.Customer Success.capacity | 13.88571428571428571428571429 | 13.88571428571428571428571427 | PASS |
| july.current_allocation.Customer Success.constrained | 7 | 7.0 | PASS |
| july.current_allocation.Engineering.due | 8 | 8 | PASS |
| july.current_allocation.Engineering.candidates | 16 | 16 | PASS |
| july.current_allocation.Engineering.at_risk | 2 | 2 | PASS |
| july.current_allocation.Engineering.coverage | 2 | 2 | PASS |
| july.current_allocation.Engineering.pipeline | 8 | 8 | PASS |
| july.current_allocation.Engineering.capacity | 8.64 | 8.64 | PASS |
| july.current_allocation.Engineering.constrained | 8 | 8 | PASS |
| july.current_allocation.Operations.due | 6 | 6 | PASS |
| july.current_allocation.Operations.candidates | 12 | 12 | PASS |
| july.current_allocation.Operations.at_risk | 0 | 0 | PASS |
| july.current_allocation.Operations.coverage | 2 | 2 | PASS |
| july.current_allocation.Operations.pipeline | 6 | 6 | PASS |
| july.current_allocation.Operations.capacity | 10.8 | 10.80 | PASS |
| july.current_allocation.Operations.constrained | 6 | 6 | PASS |
| july.balanced_allocation.workload | 70 | 70 | PASS |
| july.balanced_allocation.points | 107 | 107.0 | PASS |
| july.balanced_allocation.utilization | 0.8916666666666666666666666667 | 0.8916666666666666666666666667 | PASS |
| july.balanced_allocation.Recruiter 1.wip | 13 | 13 | PASS |
| july.balanced_allocation.Recruiter 1.points | 19.5 | 19.5 | PASS |
| july.balanced_allocation.Recruiter 1.utilization | 0.975 | 0.975 | PASS |
| july.balanced_allocation.Recruiter 2.wip | 18 | 18 | PASS |
| july.balanced_allocation.Recruiter 2.points | 18 | 18.0 | PASS |
| july.balanced_allocation.Recruiter 3.wip | 8 | 8 | PASS |
| july.balanced_allocation.Recruiter 3.points | 20 | 20.0 | PASS |
| july.balanced_allocation.Recruiter 4.wip | 8 | 8 | PASS |
| july.balanced_allocation.Recruiter 4.points | 20 | 20.0 | PASS |
| july.balanced_allocation.Recruiter 5.wip | 10 | 10 | PASS |
| july.balanced_allocation.Recruiter 5.points | 10 | 10.0 | PASS |
| july.balanced_allocation.Recruiter 6.wip | 13 | 13 | PASS |
| july.balanced_allocation.Recruiter 6.points | 19.5 | 19.5 | PASS |
| july.balanced_allocation.Recruiter 6.utilization | 0.975 | 0.975 | PASS |
| july.balanced_allocation.overload | 0 | 0 | PASS |
| july.balanced_allocation.Sales.due | 16 | 16 | PASS |
| july.balanced_allocation.Sales.candidates | 20 | 20 | PASS |
| july.balanced_allocation.Sales.at_risk | 8 | 8 | PASS |
| july.balanced_allocation.Sales.coverage | 1.25 | 1.25 | PASS |
| july.balanced_allocation.Sales.pipeline | 10 | 10.0 | PASS |
| july.balanced_allocation.Sales.capacity | 15.6 | 15.6 | PASS |
| july.balanced_allocation.Sales.constrained | 10 | 10.0 | PASS |
| july.balanced_allocation.Customer Success.due | 10 | 10 | PASS |
| july.balanced_allocation.Customer Success.candidates | 14 | 14 | PASS |
| july.balanced_allocation.Customer Success.at_risk | 4 | 4 | PASS |
| july.balanced_allocation.Customer Success.coverage | 1.4 | 1.4 | PASS |
| july.balanced_allocation.Customer Success.pipeline | 7 | 7.0 | PASS |
| july.balanced_allocation.Customer Success.capacity | 13.88571428571428571428571429 | 13.88571428571428571428571427 | PASS |
| july.balanced_allocation.Customer Success.constrained | 7 | 7.0 | PASS |
| july.balanced_allocation.Engineering.due | 8 | 8 | PASS |
| july.balanced_allocation.Engineering.candidates | 16 | 16 | PASS |
| july.balanced_allocation.Engineering.at_risk | 2 | 2 | PASS |
| july.balanced_allocation.Engineering.coverage | 2 | 2 | PASS |
| july.balanced_allocation.Engineering.pipeline | 8 | 8 | PASS |
| july.balanced_allocation.Engineering.capacity | 8.64 | 8.64 | PASS |
| july.balanced_allocation.Engineering.constrained | 8 | 8 | PASS |
| july.balanced_allocation.Operations.due | 6 | 6 | PASS |
| july.balanced_allocation.Operations.candidates | 12 | 12 | PASS |
| july.balanced_allocation.Operations.at_risk | 0 | 0 | PASS |
| july.balanced_allocation.Operations.coverage | 2 | 2 | PASS |
| july.balanced_allocation.Operations.pipeline | 6 | 6 | PASS |
| july.balanced_allocation.Operations.capacity | 10.8 | 10.80 | PASS |
| july.balanced_allocation.Operations.constrained | 6 | 6 | PASS |
| july.forecast.pipeline | 31 | 31.0 | PASS |
| july.forecast.pipeline_gap | 9 | 9.0 | PASS |
| july.forecast.current | 29 | 29.00000000000000000000000001 | PASS |
| july.forecast.balanced | 31 | 31.0 | PASS |
| july.forecast.improvement | 2 | 1.99999999999999999999999999 | PASS |
| july.forecast.balanced_gap | 9 | 9.0 | PASS |
| july.forecast.balanced_attainment | 0.775 | 0.775 | PASS |
