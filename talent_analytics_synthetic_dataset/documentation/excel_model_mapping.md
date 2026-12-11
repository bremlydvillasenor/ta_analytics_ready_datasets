# Excel capacity and workforce planning guide

## Connect the inputs

In the existing workbook, use **Data → Get Data → From Text/CSV** to import the required CSVs into separate Power Query tables. Choose UTF-8 and confirm the header row. Set identifiers to Text, date columns to Date, and point, rate, and forecast columns to numeric types. Load source tables into dedicated input ranges or use connection-only queries where the workbook already has an input table. Keep the workbook’s calculation columns and refresh the query-backed inputs when the source files change.

| Worksheet | Use these files | Mapping |
| --- | --- | --- |
| Executive | `mart_hiring_forecast_monthly`, `mart_recruiter_capacity_scenario`, `mart_hiring_delivery_monthly` | Show July current and balanced scenarios separately and use the H2 base plan for August through December. Use the hiring delivery mart for historical plan and starts. |
| Assumptions | `fct_planning_assumption`, `dim_role`, July rows of `fct_recruiter_capacity` | Use assumption names and July 2026 as the lookup keys for forecast inputs. Use role points and expected TTF, nominal capacity, and productive availability. |
| Recruiters | `dim_recruiter`, `dim_recruiter_skill`, `fct_recruiter_capacity` | Join on `recruiter_id`. Use `is_eligible_for_assignment` and the business-unit key for proposed workload compatibility. |
| Workload | `mart_capacity_workload_group` | Use one row per active workload group as of June 30, 2026. The next table maps the workbook inputs. |
| Model Guide | `data_dictionary.csv`, `table_relationships.csv`, `metric_definitions.csv`, and this guide | Keep the definitions, formulas, capacity rationale, lineage, validation, and caveats with the workbook. |

## Workload worksheet fields

| Workbook field | Source column | Import or formula |
| --- | --- | --- |
| Business unit | `business_unit_id` | Filter `dim_business_unit` to rows with a blank `effective_end_date`, then look up `business_unit_name` by `business_unit_id`. |
| Seat group | `workload_group_id` | Keep the stable group ID such as `SAL-B`. Use the dimension label if the worksheet displays a longer name. |
| July due seats | `july_due_seats` | Load the July subset of active seats. |
| Active WIP seats | `active_wip_seats` | Load all active pre-acceptance seats in the group, including those due after July. |
| Late-stage candidates | `late_stage_candidates` | Load the eligible distinct July pool. |
| At-risk seats | `at_risk_seats` | Load the number of July seats flagged by the coverage and delay rules. |
| Primary risk signal | `primary_risk_signal` | Load the group’s risk label. |
| Current owner | `current_recruiter_id` | Look up the ID in `dim_recruiter` to display Recruiter 1 through Recruiter 6. |
| Proposed owner | `proposed_recruiter_id` | Use the same lookup with the proposed ID. |
| Points per seat | `workload_points_per_seat` | Load the role effort weight. |
| TTF days | `expected_ttf_days` | Load the role planning assumption in calendar days. |
| Demand points | `demand_points` | Keep the formula `Active WIP seats × Points per seat`. Compare with the exported points. |

If the imported recruiter dimension is named `RecruitersInput`, use `XLOOKUP([@current_recruiter_id],RecruitersInput[recruiter_id],RecruitersInput[recruiter_name])` for the current label. Apply the same lookup to `proposed_recruiter_id`. Keep the recruiter IDs available for joins and formulas. The workbook labels remain Recruiter 1 through Recruiter 6.

## Capacity and forecast formulas

Finance supplies approved seat demand. ATS lifecycle and assignment records determine active workload and eligible July pipeline. HRIS supplies observed starts and exits. TA Operations supplies availability, role weights, and scenario assignments. Workload points represent concurrent recruiting effort. Sales uses 1.5 points per seat, Customer Success 1, Engineering 2.5, and Operations 1. The corresponding planning TTF values are 45, 35, 50, and 25 days.

1. Multiply nominal capacity by productive availability. July uses 25 points × 80% = 20 effective points for each recruiter. The availability already incorporates leave and other commitments.
2. Sum group workload points for each recruiter under the selected assignment. Divide assigned points by effective points for utilization. Sum `MAX(0, assigned points − effective points)` across recruiters for team overload.
3. For assigned workload above zero, set the capacity factor to `MIN(1, effective points / assigned points)`. Use 1 when workload is zero. Multiply the group’s assigned seats by its recruiter’s factor to obtain effective WIP.
4. Apply Little’s Law at the group grain. Effective WIP divided by expected role TTF estimates acceptances per day. Multiply by 30 normalized days and the 90% offer-to-start assumption for the start capacity proxy.
5. For each business unit, multiply eligible July late-stage candidates by the illustrative 50% start probability and cap the result by its approved July seats. This is the pipeline constraint.
6. Take the minimum of that business unit’s approved demand, pipeline estimate, and summed group start capacities. Sum the constrained results across business units. Keep fractional values in intermediate formulas.

Current and balanced scenarios use the same pipeline and demand. The balanced assignment transfers SAL-B, or 13 seats and 19.5 points, to Recruiter 6. The July forecast marts provide independent expected-result checks for the workbook formulas.

| July check | Current | Balanced |
| --- | ---: | ---: |
| Total active WIP seats | 70 | 70 |
| Total assigned points | 107 | 107 |
| Effective team capacity | 120 | 120 |
| Team capacity utilization | 89.17% | 89.17% |
| Sum of individual overload points | 19 | 0 |
| Constrained expected starts | 29 | 31 |
| Expected gap to 40 approved starts | 11 | 9 |

## Historical calibration and model limits

Use `mart_recruiter_daily_workload` to sum daily active seats and offers across recruiters before averaging across dates. In 2025, the mean daily active WIP was 36.93 seats. The 294 accepted offers over 365 calendar days give 0.8055 acceptances per day. Successful or currently valid approvals-to-acceptance averaged 38.38 days, with a median of 38 days. Of 294 resolved accepted offers, 282 started, giving a 95.92% observed offer-to-start yield. Average daily active workload points were 9.53, 8.34, 15.79, 13.42, 3.85, and 9.92 for Recruiters 1 through 6, respectively.

Historical Little’s Law comparisons require a stable process and matching entry and exit boundaries. Active WIP excludes holds. The approval-to-acceptance clock includes elapsed time on hold, and acceptances may later fail or reopen a seat. Cancellations also remove work from WIP. July uses an operational snapshot and illustrative planning assumptions to estimate steady-state throughput. Timing, recruiter skills, and candidate compatibility limit how freely capacity and candidates transfer between groups.

August through December use aggregate planning inputs in `fct_future_forecast_input`. Treat those figures as expected starts for planning. Use one July scenario in each H2 rollup and leave forecast outcomes separate from actual starts. Confirm revised workbook outputs against both July scenario rows, the reconciled approved demand, and the validation and join-audit reports.
