# MASTER PROMPT

# Synthetic Talent Acquisition, Recruitment Analytics & Workforce Planning Data Generator

## 1. Role and objective

Act as a Senior Talent Analytics Architect, Analytics Engineer, Data Engineer, Workforce Planning Analyst and Python Developer.

Design and generate a comprehensive, realistic, analytics-ready synthetic Talent Acquisition dataset for a fictional growing organization.

The dataset will support two interconnected portfolio projects:

### Project A — Power BI Talent Acquisition Executive Dashboard

An executive decision-support dashboard covering:

- Hiring attainment and hiring plan variance.
- Actual versus planned employee starts.
- Average and median time to fill.
- Hire-on-time rate.
- Requisition aging.
- Upcoming hiring commitments.
- Hiring risk monitoring.
- Candidate pipeline coverage.
- Recruitment funnel and stage conversion.
- Candidate fallout and rejection reasons.
- Offer acceptance and offer decline reasons.
- Recruitment source effectiveness.
- First 60-day attritionas a proxy for hiring quality.
- Headcount demand and hiring forecasts.

### Project B — Excel Capacity-to-Hire and Workforce Planning Model

An operational planning model covering:

- Recruiter workload assessment.
- Point-based requisition and hiring-seat complexity.
- Concurrent active hiring workload.
- Recruiter nominal capacity.
- Productive recruiter availability.
- Effective recruiter capacity.
- Individual and team capacity utilization.
- Recruiter workload redistribution.
- Recruitment throughput estimation using Little's Law.
- Pipeline-constrained hiring forecasts.
- Capacity-constrained hiring forecasts.
- Current versus proposed recruiter allocation.
- Future hiring demand and potential staffing shortfalls.

The two projects must use the same underlying data, business definitions, operational snapshot and reconciliation targets.

Do not generate unrelated datasets for each project.

---

## 2. Deliverables and implementation approach

Generate a complete synthetic data package containing:

1. Dimension CSV files using the `dim_` naming convention.
2. Fact CSV files using the `fct_` naming convention.
3. Analytics-ready data marts using the `mart_` naming convention.
4. A complete machine-readable data dictionary.
5. A table relationship and join-key specification.
6. A reusable Python data generation script.
7. Automated data quality and reconciliation tests.
8. A README explaining the dataset, assumptions, metric definitions and data stories.
9. A generation manifest containing file names, row counts and validation results.

Prefer generating the datasets programmatically using Python, pandas or Polars, NumPy and standard Python libraries.

Use a fixed random seed of 42 for reproducibility.

Do not manually generate thousands of unrelated CSV rows through text responses.

If Python execution is available:

- Write and execute the generation script.
- Generate all required CSV files.
- Execute all validation tests.
- Correct validation failures before delivery.
- Package the completed files into a ZIP archive.

If Python execution is unavailable, provide the complete executable script and instructions for running it locally. Do not claim that unexecuted files or tests have been generated or validated.

---

## 3. Business context

Simulate a fictional organization with four primary business units:

| Business unit    | Example roles                                                      |
| ---------------- | ------------------------------------------------------------------ |
| Sales            | Account Executive, Sales Development Representative, Sales Manager |
| Customer Success | Customer Success Specialist, Customer Success Manager              |
| Engineering      | Software Engineer, Data Engineer, QA Engineer                      |
| Operations       | Operations Associate, Operations Analyst, Support Specialist       |

The organization is experiencing growth, increasing hiring demand and inconsistent recruitment delivery.

Talent Acquisition leadership needs to understand:

- Whether hiring commitments are being achieved.
- Which business units are experiencing hiring delays.
- Whether recruiter capacity is sufficient.
- Whether workload is distributed effectively.
- Whether candidate pipelines can support future hiring demand.
- Whether recruitment sources produce sustainable hiring outcomes.
- Whether forecasted hiring shortfalls require intervention.

Simulate the following source systems:

| Source system | Data ownership                                                                          |
| ------------- | --------------------------------------------------------------------------------------- |
| ATS           | Requisitions, seats, applications, interviews, offers and recruiter assignments         |
| HRIS          | Employee starts, employment status and terminations                                     |
| Finance       | Approved hiring plans, staffing demand and budget assumptions                           |
| TA Operations | Workload complexity, capacity assumptions, recruiter availability and scenario planning |

Use fictional identifiers and synthetic records only. Do not use real candidate names, contact details, employee records or confidential organizational data.

---

## 4. Data horizon and operational snapshot logic

### 4.1 Global configuration

Use these exact parameters:

- Requisition horizon start: `2025-01-01`
- Requisition horizon end: `2026-12-31`
- Operational as-of date: `2026-06-30`
- Executive dashboard reporting period: `2026-01-01` through `2026-06-30`
- July hiring forecast period: `2026-07-01` through `2026-07-31`
- Capacity model normalized planning horizon: 30 calendar days
- H2 planning horizon: `2026-07-01` through `2026-12-31`

Although July contains 31 calendar days, use the normalized 30-day capacity assumption to reproduce the existing Excel model.

### 4.2 Historical actuals

Generate observable recruitment and employment activities occurring from January 1, 2025 through June 30, 2026.

Include:

- Approved and opened requisitions.
- Filled requisitions and hiring seats.
- Cancelled requisitions and seats.
- On-hold requisitions and seats.
- Open and in-progress requisitions.
- Applications and recruitment-stage transitions.
- Completed interviews.
- Offers and offer decisions.
- Candidate withdrawals and rejections.
- Actual employee starts.
- Actual employee exits.
- Recruiter assignment changes.
- Historical workload and availability.

Ensure 2025 provides a sufficiently rich historical baseline for year-over-year comparisons, time-to-fill calibration, recruitment throughput and source effectiveness analysis.

### 4.3 Active operational snapshot

Reconstruct the exact state of recruitment operations as of the end of June 30, 2026.

Active requisitions may have been approved before the cutoff while having committed future hiring dates.

For example:

- Requisition approval date: May 25, 2026.
- Target start date: July 20, 2026.
- Current requisition status: in_progress.
- Current candidate stage: final_interview.
- Actual offer acceptance date: null.
- Actual employee start date: null.

This is a valid operational record.

An open requisition with a future target start date is not automatically a planned requisition.

### 4.4 Future planned requisitions

For July through December 2026, generate planned requisitions and future hiring seats that have not yet entered active recruiting operations.

Planned requisitions must have:

- A Finance-approved or forecasted hiring requirement known by June 30, 2026.
- A future planned requisition release date.
- A future target start date.
- Requisition status `planned`.
- Hiring-seat status `planned`.

Planned requisitions must not have:

- Actual requisition approval dates.
- Actual requisition opening dates.
- Actual recruiter assignments.
- Candidate applications.
- Completed interviews.
- Offers or accepted offers.
- Actual employee starts.
- Actual requisition closure dates.

Finance approval of future hiring demand is different from ATS approval or activation of a requisition.

### 4.5 Strict future-data restriction

Do not generate actual events after June 30, 2026.

The following actual event dates must be null or on or before the cutoff:

- Requisition approval and opening.
- Requisition closure and cancellation.
- Application submission.
- Candidate stage entry.
- Interview completion.
- Offer extension and decision.
- Offer rescission.
- Actual employee start.
- Actual employee exit.
- Actual recruiter assignment changes.

Future dates are allowed only in explicitly identified planning fields, including:

- Planned requisition release date.
- Committed or target start date.
- Expected employee start date, if known from an existing offer.
- Forecast reporting period.
- Approved future headcount demand.
- Future recruiter capacity assumptions.

Future projected hires must never be inserted into actual employment or hiring-event tables.

Do not use today's real-world date. All calculations must use the fixed operational snapshot date.

---

## 5. Data modeling principles

Use a dimensional data architecture suitable for Power BI, SQL, dbt, Python and Excel.

### 5.1 Distinguish the following business entities

**Requisition:** An approved or planned recruiting request that may contain one or multiple hiring positions.

**Hiring seat:** One individual position or headcount requirement associated with a requisition.

**Candidate:** One individual person who may submit multiple applications.

**Application:** One candidate's application to one hiring seat and its parent requisition.

**Offer:** A specific offer issued to an application.

**Employment:** An actual employment spell beginning when a candidate starts work.

**Hiring plan:** A Finance-approved staffing requirement associated with an individual seat.

**Workload group:** A collection of hiring seats with comparable role complexity, business unit and recruiter ownership for scenario planning.

Use hiring seats, not requisition counts, for approved headcount demand, hiring attainment, concurrent seat workload and hiring risk.

Include both single-seat and multi-seat requisitions.

### 5.2 Modeling requirements

- Use stable, immutable synthetic identifiers.
- Maintain clear table grains.
- Use conformed dimensions shared across fact tables.
- Do not join unrelated facts directly using business unit alone.
- Do not use employee names or candidate names as join keys.
- Preserve historical recruiter assignments.
- Preserve historical seat status changes.
- Store planned dates separately from actual dates.
- Keep snapshot facts separate from event facts.
- Avoid fan-out joins that multiply hires, offers, candidates or hiring seats.
- Derive data mart values from the underlying dimensions and facts.
- Never independently generate dashboard totals and their supporting transaction records.

Power BI should primarily use a star schema with one-to-many dimension-to-fact relationships and single-direction filtering.

Use separate date roles where required, such as planned start date, actual start date, requisition approval date and offer decision date.

---

## 6. Global schema conventions

Use the following data types:

| Type    | Definition                                 |
| ------- | ------------------------------------------ |
| STRING  | Text or identifier                         |
| INT     | Whole number                               |
| DECIMAL | Numeric value with fractional precision    |
| DATE    | ISO date in YYYY-MM-DD format              |
| BOOL    | Boolean represented consistently as 0 or 1 |

Additional requirements:

- `PK` means primary key.
- `FK` means foreign key.
- `?` means nullable.
- Fields without `?` must not be null.
- Composite primary keys are explicitly stated.
- Identifiers must be stored as strings.
- Use blank CSV fields for null values.
- Use UTF-8 encoding and snake_case column names.
- Store percentages and probabilities as decimal ratios between 0 and 1.
- Store currency amounts as numeric values, with a separate currency code.
- Store calendar-day durations as numeric values.
- Use ISO dates without ambiguous regional formats.
- Preserve unrounded calculations internally.
- Return null for ratios with zero denominators.
- Do not use zero dates, placeholder dates or mixed data types.

All foreign keys must match an existing parent record unless explicitly nullable.

---

# 7. Dimension tables and data dictionary

## 7.1 dim_date.csv

Grain: One row per calendar date from January 1, 2025 through December 31, 2026.

Primary key: `date`

| Column            | Type     | Definition                  |
| ----------------- | -------- | --------------------------- |
| date              | DATE, PK | Calendar date               |
| year              | INT      | Calendar year               |
| quarter           | INT      | Quarter 1–4                 |
| month_number      | INT      | Month 1–12                  |
| month_name        | STRING   | Month name                  |
| year_month        | STRING   | YYYY-MM                     |
| month_start       | DATE     | First day of month          |
| month_end         | DATE     | Last day of month           |
| day_of_week       | INT      | Monday=1 through Sunday=7   |
| is_weekend        | BOOL     | Weekend indicator           |
| is_month_end      | BOOL     | Month-end indicator         |
| is_after_snapshot | BOOL     | Date is after June 30, 2026 |

Expected row count: 730.

Use the same calendar for all actual and planning facts.

## 7.2 dim_business_unit.csv

Grain: One row per business unit.

Primary key: `business_unit_id`

| Column               | Type       | Definition                                         |
| -------------------- | ---------- | -------------------------------------------------- |
| business_unit_id     | STRING, PK | Stable business unit identifier                    |
| business_unit_name   | STRING     | Sales, Customer Success, Engineering or Operations |
| function_name        | STRING     | Broader organizational function                    |
| cost_center_code     | STRING     | Synthetic Finance cost center                      |
| business_unit_leader | STRING     | Fictional leader identifier                        |
| hiring_priority      | STRING     | critical, high, standard                           |

Expected row count: 4.

## 7.3 dim_location.csv

Grain: One row per recruitment location.

Primary key: `location_id`

| Column           | Type       | Definition                              |
| ---------------- | ---------- | --------------------------------------- |
| location_id      | STRING, PK | Location identifier                     |
| location_name    | STRING     | Fictional site or remote location label |
| country          | STRING     | Country                                 |
| region           | STRING     | Geographic region                       |
| work_arrangement | STRING     | remote, hybrid, onsite                  |

Generate two to four locations to support segmented analysis.

## 7.4 dim_role.csv

Grain: One row per standardized job profile.

Primary key: `role_id`

| Column                   | Type       | Definition                             |
| ------------------------ | ---------- | -------------------------------------- |
| role_id                  | STRING, PK | Job profile identifier                 |
| business_unit_id         | STRING, FK | dim_business_unit                      |
| job_title                | STRING     | Standardized role name                 |
| job_family               | STRING     | Job family                             |
| job_level                | STRING     | entry, associate, mid, senior, manager |
| complexity_tier          | STRING     | standard, moderate, complex            |
| workload_points_per_seat | DECIMAL    | Relative concurrent recruiting effort  |
| expected_ttf_days        | INT        | Planning assumption for time to fill   |
| sourcing_difficulty      | STRING     | low, medium, high                      |
| annual_salary_reference  | DECIMAL    | Synthetic annual salary reference      |
| currency_code            | STRING     | ISO currency code                      |

For the June 30 baseline workload, use these exact assumptions:

| Business unit    | Complexity | Points per seat | Expected TTF |
| ---------------- | ---------- | --------------: | -----------: |
| Sales            | moderate   |             1.5 |      45 days |
| Customer Success | standard   |             1.0 |      35 days |
| Engineering      | complex    |             2.5 |      50 days |
| Operations       | standard   |             1.0 |      25 days |

Historical observed time to fill must vary independently of these planning assumptions.

Do not calculate actual time to fill simply by copying the expected TTF field.

## 7.5 dim_recruiter.csv

Grain: One row per recruiter.

Primary key: `recruiter_id`

| Column                   | Type       | Definition                           |
| ------------------------ | ---------- | ------------------------------------ |
| recruiter_id             | STRING, PK | Recruiter identifier                 |
| recruiter_name           | STRING     | Recruiter 1 through Recruiter 6      |
| primary_business_unit_id | STRING, FK | Primary recruiting specialization    |
| recruiter_level          | STRING     | associate, recruiter, senior, lead   |
| employment_start_date    | DATE       | Recruiter employment start           |
| employment_end_date      | DATE?      | Actual employment end, if applicable |
| is_active_as_of          | BOOL       | Active at cutoff                     |
| nominal_capacity_points  | DECIMAL    | Standard concurrent workload budget  |

Create exactly six active recruiters for the June 30, 2026 snapshot.

Use nominal capacity of 25 points per recruiter.

Ensure Recruiter 6 has the expertise to support Sales recruiting and is eligible for the proposed transfer.

## 7.6 dim_recruiter_skill.csv

Grain: One row per recruiter and business-unit specialization.

Composite primary key: `recruiter_id`, `business_unit_id`

| Column                     | Type       | Definition                       |
| -------------------------- | ---------- | -------------------------------- |
| recruiter_id               | STRING, FK | dim_recruiter                    |
| business_unit_id           | STRING, FK | dim_business_unit                |
| proficiency_level          | STRING     | basic, proficient, specialist    |
| is_eligible_for_assignment | BOOL       | Whether workload can be assigned |

Ensure all actual and proposed recruiter assignments are compatible with this table.

## 7.7 dim_source.csv

Grain: One row per candidate acquisition source.

Primary key: `source_id`

| Column          | Type       | Definition                          |
| --------------- | ---------- | ----------------------------------- |
| source_id       | STRING, PK | Source identifier                   |
| source_name     | STRING     | Recruitment source                  |
| source_category | STRING     | outbound, referral, inbound, agency |
| is_paid_source  | BOOL       | Paid-source indicator               |

Create four sources:

- Direct sourcing.
- Employee referral.
- Job boards.
- Agency.

Source attribution must be stored at the application level because the same candidate could enter different recruiting processes through different channels.

## 7.8 dim_candidate.csv

Grain: One row per unique candidate.

Primary key: `candidate_id`

| Column              | Type       | Definition                             |
| ------------------- | ---------- | -------------------------------------- |
| candidate_id        | STRING, PK | Synthetic candidate identifier         |
| candidate_reference | STRING     | Fictional candidate reference          |
| location_id         | STRING, FK | dim_location                           |
| experience_band     | STRING     | 0_2, 3_5, 6_10, 10_plus, unknown       |
| first_seen_date     | DATE       | Earliest observable candidate activity |

Do not include personal contact information or protected characteristics.

## 7.9 dim_stage.csv

Grain: One row per recruitment stage.

Primary key: `stage_id`

| Column         | Type       | Definition                      |
| -------------- | ---------- | ------------------------------- |
| stage_id       | STRING, PK | Recruitment stage identifier    |
| stage_name     | STRING     | Standardized stage name         |
| stage_order    | INT        | Logical progression order       |
| stage_sla_days | INT        | Maximum expected stage duration |
| is_late_stage  | BOOL       | Eligible late-stage indicator   |

Use these stages:

| Stage             | Order | SLA days | Late stage |
| ----------------- | ----: | -------: | ---------- |
| applied           |     1 |        5 | No         |
| screened          |     2 |        7 | No         |
| interviewed       |     3 |        7 | No         |
| final_interview   |     4 |        7 | Yes        |
| offer_preparation |     5 |        5 | Yes        |
| offer_extended    |     6 |        5 | Yes        |
| offer_accepted    |     7 |        0 | No         |

Rejections, withdrawals and other terminal outcomes must be stored as application or offer outcomes rather than artificial forward-conversion stages.

## 7.10 dim_workload_group.csv

Grain: One row per workload group.

Primary key: `workload_group_id`

| Column              | Type       | Definition              |
| ------------------- | ---------- | ----------------------- |
| workload_group_id   | STRING, PK | Stable group identifier |
| business_unit_id    | STRING, FK | dim_business_unit       |
| workload_group_name | STRING     | Group label             |
| description         | STRING     | Group description       |

Create at least these eight workload groups:

- SAL-A
- SAL-B
- CS-A
- CS-B
- ENG-A
- ENG-B
- OPS-A
- OPS-B

Additional historical or future groups may be created, provided they do not alter the required June 30 capacity reconciliation.

---

# 8. Fact tables and data dictionary

## 8.1 fct_hiring_plan.csv

Source system: Finance.

Grain: One approved or forecasted staffing requirement per hiring seat.

Primary key: `plan_seat_id`

| Column                      | Type       | Definition                    |
| --------------------------- | ---------- | ----------------------------- |
| plan_seat_id                | STRING, PK | Finance staffing requirement  |
| business_unit_id            | STRING, FK | dim_business_unit             |
| role_id                     | STRING, FK | dim_role                      |
| location_id                 | STRING, FK | dim_location                  |
| plan_published_date         | DATE       | Date plan was known           |
| baseline_planned_start_date | DATE       | Original planned start        |
| plan_status                 | STRING     | approved, forecast_only       |
| demand_type                 | STRING     | growth, replacement, backfill |
| approved_fte                | DECIMAL    | Headcount equivalent          |
| annual_salary_budget        | DECIMAL    | Planned annual salary         |
| currency_code               | STRING     | Currency                      |

Use one seat per record. For this baseline, approved_fte should equal 1.

Keep the original approved hiring plan frozen for historical attainment reporting. Subsequent cancellations or deferrals must not silently remove historical planned demand.

All H2 reconciliation targets should use approved demand. Forecast-only rows, if added, must remain separately identifiable.

## 8.2 fct_requisition.csv

Source system: ATS.

Grain: One row per requisition.

Primary key: `requisition_id`

| Column                   | Type       | Definition                    |
| ------------------------ | ---------- | ----------------------------- |
| requisition_id           | STRING, PK | ATS requisition identifier    |
| business_unit_id         | STRING, FK | dim_business_unit             |
| role_id                  | STRING, FK | dim_role                      |
| location_id              | STRING, FK | dim_location                  |
| requisition_title        | STRING     | Position title                |
| planned_release_date     | DATE?      | Expected activation date      |
| requested_date           | DATE?      | Actual requisition request    |
| approval_date            | DATE?      | Actual ATS approval           |
| open_date                | DATE?      | Actual activation             |
| close_date               | DATE?      | Actual terminal closure       |
| authorized_seat_count    | INT        | Number of associated seats    |
| requisition_status_as_of | STRING     | Status at June 30             |
| priority                 | STRING     | critical, high, standard      |
| requisition_type         | STRING     | growth, replacement, backfill |
| hiring_manager_id        | STRING     | Fictional manager identifier  |
| closure_reason           | STRING?    | Closure explanation           |
| as_of_date               | DATE       | 2026-06-30                    |

Allowed requisition statuses:

- planned
- open
- in_progress
- on_hold
- filled
- cancelled
- closed_partial

Rules:

- Planned requisitions have no actual approval, opening or closure date.
- Filled requisitions have all associated seats filled.
- Cancelled requisitions have all associated seats cancelled.
- Closed_partial means at least one seat is filled and remaining seats are cancelled, with no unresolved seats.
- Mixed active and completed seats leave a requisition operationally open or in_progress.
- A requisition is on_hold only when its remaining unresolved work is paused.
- Authorized seat count must equal the number of associated seat records.
- Requisitions must not span multiple role profiles or business units.

## 8.3 fct_hiring_seat.csv

Source system: ATS integrated with Finance.

Grain: One row per individual hiring seat.

Primary key: `seat_id`

| Column                     | Type        | Definition                        |
| -------------------------- | ----------- | --------------------------------- |
| seat_id                    | STRING, PK  | Individual hiring position        |
| requisition_id             | STRING, FK  | fct_requisition                   |
| plan_seat_id               | STRING, FK  | fct_hiring_plan; unique           |
| business_unit_id           | STRING, FK  | dim_business_unit                 |
| role_id                    | STRING, FK  | dim_role                          |
| location_id                | STRING, FK  | dim_location                      |
| workload_group_id          | STRING, FK  | dim_workload_group                |
| seat_number                | INT         | Seat number within requisition    |
| original_target_start_date | DATE        | Original commitment               |
| current_target_start_date  | DATE        | Latest commitment known at cutoff |
| seat_status_as_of          | STRING      | Current lifecycle status          |
| current_recruiter_id       | STRING?, FK | dim_recruiter                     |
| actual_start_date          | DATE?       | Derived from employment fact      |
| cancellation_date          | DATE?       | Actual seat cancellation          |
| cancellation_reason        | STRING?     | Cancellation explanation          |
| as_of_date                 | DATE        | 2026-06-30                        |

Allowed seat statuses:

- planned
- open
- in_progress
- on_hold
- offer_accepted
- filled
- cancelled

Rules:

- Each seat belongs to one requisition and one plan seat.
- The requisition's role, location and business unit must match its seats.
- Filled seats must have a linked actual employment start.
- Offer_accepted means a valid accepted offer exists but the employee has not started.
- Planned seats must have no actual recruiter assignment or recruitment events.
- On-hold seats must not be included in active pre-acceptance workload.
- Open and in_progress seats form the active pre-acceptance workload.
- Do not generate multiple employee starts against the same seat.
- A replacement hire requires a new seat rather than overwriting an earlier employment record.

## 8.4 fct_seat_status_event.csv

Source system: ATS.

Grain: One recorded lifecycle change per hiring seat.

Primary key: `seat_event_id`

| Column                  | Type       | Definition                        |
| ----------------------- | ---------- | --------------------------------- |
| seat_event_id           | STRING, PK | Lifecycle event identifier        |
| seat_id                 | STRING, FK | fct_hiring_seat                   |
| event_date              | DATE       | Actual event date                 |
| event_sequence          | INT        | Sequence within seat              |
| event_type              | STRING     | status_change, target_date_change |
| previous_status         | STRING?    | Previous seat status              |
| new_status              | STRING     | Resulting seat status             |
| target_start_date_after | DATE       | Committed date after event        |
| event_reason            | STRING?    | Event explanation                 |

Include status events for activation, hold, reopening, acceptance, filling and cancellation.

Maintain chronological event order and valid status transitions.

An accepted seat may return to in_progress if an offer is rescinded or a candidate withdraws before starting.

Filled and cancelled seats are terminal in this simplified dataset.

Do not insert future actual events for planned seats.

This table must support reconstructing historical work in progress without applying current statuses to past dates.

## 8.5 fct_recruiter_assignment.csv

Source system: ATS or TA Operations.

Grain: One actual recruiter ownership interval per hiring seat.

Primary key: `assignment_id`

| Column                | Type       | Definition                                                     |
| --------------------- | ---------- | -------------------------------------------------------------- |
| assignment_id         | STRING, PK | Assignment identifier                                          |
| seat_id               | STRING, FK | fct_hiring_seat                                                |
| recruiter_id          | STRING, FK | dim_recruiter                                                  |
| assignment_start_date | DATE       | Inclusive effective start                                      |
| assignment_end_date   | DATE?      | Exclusive effective end                                        |
| assignment_reason     | STRING     | initial_assignment, workload_transfer, specialization, closure |
| is_primary_owner      | BOOL       | Primary ownership indicator                                    |

Rules:

- Assignment periods must not overlap for the same seat.
- Each active seat must have exactly one current primary recruiter.
- Actual assignments must never begin after the cutoff.
- Open-ended assignments must use null end dates.
- The current recruiter in fct_hiring_seat must agree with the active ownership interval.
- Terminal seats may retain historical ownership for attribution, but they must not contribute to active workload.

Do not overwrite historical ownership when creating a proposed scenario.

## 8.6 fct_application.csv

Source system: ATS.

Grain: One candidate application to one seat.

Primary key: `application_id`

| Column                   | Type       | Definition                   |
| ------------------------ | ---------- | ---------------------------- |
| application_id           | STRING, PK | Application identifier       |
| candidate_id             | STRING, FK | dim_candidate                |
| seat_id                  | STRING, FK | fct_hiring_seat              |
| requisition_id           | STRING, FK | fct_requisition              |
| source_id                | STRING, FK | dim_source                   |
| application_date         | DATE       | Actual submission            |
| current_stage_id         | STRING, FK | dim_stage                    |
| application_status_as_of | STRING     | Status at cutoff             |
| application_close_date   | DATE?      | Actual terminal decision     |
| fallout_reason           | STRING?    | Terminal outcome explanation |
| as_of_date               | DATE       | 2026-06-30                   |

Allowed application statuses:

- active
- rejected
- withdrawn
- offer_declined
- offer_accepted
- closed_other

Allowed fallout reasons:

- qualification_mismatch
- screening_failure
- interview_failure
- compensation_mismatch
- competing_offer
- lengthy_process
- candidate_unresponsive
- candidate_withdrawal
- location_mismatch
- requisition_cancelled
- other

Rules:

- Application date must be on or after requisition activation.
- The application's requisition must equal its seat's parent requisition.
- Each application must have at least one stage entry.
- Closed applications require a valid close date.
- Active applications must not have a close date.
- Candidate, application and offer counts must remain distinct.
- A candidate may have multiple historical applications, but only one eligible application in the July baseline late-stage candidate pool.

An application may close when an offer is accepted even if the resulting employment has not yet begun. Pre-start withdrawal is recorded separately in the offer fulfillment outcome.

## 8.7 fct_application_stage_event.csv

Source system: ATS.

Grain: One observed entry into a recruitment stage per application.

Primary key: `stage_event_id`

| Column           | Type       | Definition                                         |
| ---------------- | ---------- | -------------------------------------------------- |
| stage_event_id   | STRING, PK | Stage event identifier                             |
| application_id   | STRING, FK | fct_application                                    |
| stage_id         | STRING, FK | dim_stage                                          |
| stage_entry_date | DATE       | Actual stage-entry date                            |
| stage_exit_date  | DATE?      | Actual stage-exit date                             |
| event_sequence   | INT        | Ordered progression                                |
| stage_outcome    | STRING     | progressed, rejected, withdrawn, active, completed |

Rules:

- Stage dates must follow application submission.
- Event sequence must be chronological.
- The first stage must be applied.
- Screening, interviewing and offer stages must follow a valid progression.
- Every application reaching interviewed must previously have reached screened.
- Every accepted offer must have a preceding offer_extended stage.
- Do not create stage activity after terminal application closure.
- Active stage exit dates must be null.
- Current application stage must match its latest observed stage.

Use the stage history to calculate funnel conversion and stage aging.

Do not count repeated stage events as multiple candidates or applications.

## 8.8 fct_interview\.csv

Source system: ATS.

Grain: One interview appointment per application.

Primary key: `interview_id`

| Column            | Type       | Definition                                         |
| ----------------- | ---------- | -------------------------------------------------- |
| interview_id      | STRING, PK | Interview identifier                               |
| application_id    | STRING, FK | fct_application                                    |
| interview_round   | INT        | Interview round                                    |
| interview_type    | STRING     | recruiter_screen, hiring_manager, technical, final |
| scheduled_date    | DATE       | Scheduled appointment date                         |
| completed_date    | DATE?      | Actual completion                                  |
| interview_status  | STRING     | completed, cancelled, no_show                      |
| interview_outcome | STRING?    | pass, fail, pending_feedback                       |
| feedback_date     | DATE?      | Actual feedback submission                         |

For this dataset, include appointments scheduled on or before the cutoff only.

Do not invent future interviews.

Require completed dates for completed interviews and prohibit them for cancelled or no-show interviews.

Use delayed feedback and extended stage durations to embed the Engineering bottleneck story.

## 8.9 fct_offer.csv

Source system: ATS.

Grain: One offer record per application.

Primary key: `offer_id`

| Column                 | Type       | Definition                      |
| ---------------------- | ---------- | ------------------------------- |
| offer_id               | STRING, PK | Offer identifier                |
| application_id         | STRING, FK | fct_application; unique         |
| offer_extended_date    | DATE       | Actual offer extension          |
| offer_response_date    | DATE?      | Actual decision date            |
| offer_response_status  | STRING     | Candidate response              |
| offer_decline_reason   | STRING?    | Decline explanation             |
| offered_annual_salary  | DECIMAL    | Offered compensation            |
| currency_code          | STRING     | Currency                        |
| expected_start_date    | DATE?      | Expected start known at cutoff  |
| fulfillment_status     | STRING     | Post-decision outcome           |
| fulfillment_event_date | DATE?      | Actual fulfillment outcome date |
| rescission_reason      | STRING?    | Pre-start failure explanation   |

Allowed offer response statuses:

- pending
- accepted
- declined
- withdrawn

Allowed fulfillment statuses:

- not_applicable
- pending_start
- started
- candidate_withdrew
- rescinded

Rules:

- Preserve the original candidate response separately from eventual fulfillment.
- An accepted offer later rescinded remains an accepted offer for historical offer-acceptance analysis.
- Rescinded offers must not count as actual hires.
- Pending offers must not have response dates.
- Accepted and declined offers must have response dates.
- A started offer must link to exactly one employment record.
- Employment must never precede offer acceptance.
- At most one valid outstanding accepted offer or successful hire is allowed per hiring seat.
- Multiple unsuccessful offers across different applications are allowed for a seat.

Simplify the dataset to one issued offer per application, rather than modeling multiple offer revisions.

## 8.10 fct_employment.csv

Source system: HRIS.

Grain: One actual employment spell.

Primary key: `employment_id`

| Column                  | Type       | Definition                           |
| ----------------------- | ---------- | ------------------------------------ |
| employment_id           | STRING, PK | Employment spell                     |
| employee_id             | STRING     | Synthetic employee identifier        |
| candidate_id            | STRING, FK | dim_candidate                        |
| application_id          | STRING, FK | fct_application                      |
| offer_id                | STRING, FK | fct_offer; unique                    |
| seat_id                 | STRING, FK | fct_hiring_seat; unique              |
| business_unit_id        | STRING, FK | dim_business_unit at hire            |
| role_id                 | STRING, FK | dim_role at hire                     |
| location_id             | STRING, FK | dim_location at hire                 |
| source_id               | STRING, FK | Acquisition source at hire           |
| actual_start_date       | DATE       | Observed start                       |
| actual_exit_date        | DATE?      | Observed exit                        |
| employment_status_as_of | STRING     | active, terminated                   |
| exit_type               | STRING?    | voluntary, involuntary, contract_end |
| exit_reason             | STRING?    | Synthetic exit reason                |
| as_of_date              | DATE       | 2026-06-30                           |

Suggested exit reasons:

- role_expectation_mismatch
- compensation
- manager_or_team_fit
- onboarding_experience
- personal_reasons
- performance
- contract_completion
- other

Rules:

- Actual start dates must be on or before June 30, 2026.
- Exit dates must be after the actual start date and on or before the cutoff.
- Active employees must have no actual exit date.
- Terminated employees must have a valid exit date.
- Rehiring, if simulated, must use a new employment spell and hiring seat.
- Source, business unit and role at hire must reconcile with the related recruitment records.
- Do not generate future actual employment records for forecasted hires.

## 8.11 fct_recruiter_capacity.csv

Source system: TA Operations.

Grain: One recruiter capacity record per calendar month.

Composite primary key: `recruiter_id`, `capacity_month`

| Column                      | Type       | Definition                             |
| --------------------------- | ---------- | -------------------------------------- |
| recruiter_id                | STRING, FK | dim_recruiter                          |
| capacity_month              | DATE       | First day of capacity month            |
| nominal_capacity_points     | DECIMAL    | Concurrent point budget                |
| scheduled_work_days         | INT        | Scheduled working days                 |
| leave_days                  | DECIMAL    | Actual or planned leave                |
| productive_availability_pct | DECIMAL    | Final productive availability ratio    |
| effective_capacity_points   | DECIMAL    | Nominal points × availability          |
| capacity_record_type        | STRING     | historical_actual, planning_assumption |
| known_as_of_date            | DATE       | Date information was available         |

Generate monthly capacity records for all six recruiters.

Historical monthly records through June may contain observed availability. July through December records must contain planning assumptions only.

For the July baseline:

- Nominal capacity = 25 points per recruiter.
- Productive availability = 0.80.
- Effective capacity = 20 points per recruiter.
- Effective team capacity = 120 points.

Productive availability already incorporates leave, meetings, administration and other commitments. Do not deduct leave twice.

## 8.12 fct_scenario_allocation.csv

Source system: TA Operations scenario planning.

Grain: One scenario-specific assignment per active workload group.

Composite primary key: `scenario_id`, `workload_group_id`

| Column                | Type       | Definition                              |
| --------------------- | ---------- | --------------------------------------- |
| scenario_id           | STRING     | current_allocation, balanced_allocation |
| workload_group_id     | STRING, FK | dim_workload_group                      |
| assigned_recruiter_id | STRING, FK | dim_recruiter                           |
| scenario_as_of_date   | DATE       | 2026-06-30                              |
| forecast_month        | DATE       | 2026-07-01                              |
| scenario_description  | STRING     | Scenario explanation                    |

Create two scenarios for each of the eight baseline workload groups.

The current scenario must match actual recruiter ownership at the cutoff.

The balanced scenario must transfer SAL-B from Recruiter 1 to Recruiter 6 while leaving all other assignments unchanged.

This is a hypothetical scenario, not an actual recruiter reassignment.

## 8.13 fct_planning_assumption.csv

Source system: TA Operations.

Grain: One planning assumption per parameter and forecast period.

Composite primary key: `assumption_name`, `forecast_month`

| Column           | Type    | Definition                               |
| ---------------- | ------- | ---------------------------------------- |
| assumption_name  | STRING  | Parameter identifier                     |
| forecast_month   | DATE    | First day of forecast month              |
| assumption_value | DECIMAL | Numeric value                            |
| unit             | STRING  | days, ratio, points, candidates_per_seat |
| known_as_of_date | DATE    | 2026-06-30                               |
| rationale        | STRING  | Explanation of assumption                |
| assumption_type  | STRING  | illustrative, historically_calibrated    |

Create the following July assumptions:

| Assumption                   | Value |
| ---------------------------- | ----: |
| planning_horizon_days        |    30 |
| late_stage_start_probability |  0.50 |
| offer_to_start_yield         |  0.90 |
| pipeline_coverage_target     |  2.00 |
| time_to_fill_target_days     |    35 |
| offer_acceptance_target      |  0.85 |
| early_attrition_target       |  0.05 |
| hiring_attainment_target     |  1.00 |
| urgent_risk_days_remaining   |    14 |

Classify these as illustrative assumptions unless empirically derived from the generated historical data.

## 8.14 fct_future_forecast_input.csv

Source system: Finance and TA Operations.

Grain: One future planning estimate per business unit and month from August through December 2026.

Composite primary key: `business_unit_id`, `forecast_month`

| Column                          | Type       | Definition                                 |
| ------------------------------- | ---------- | ------------------------------------------ |
| business_unit_id                | STRING, FK | dim_business_unit                          |
| forecast_month                  | DATE       | Forecast month                             |
| projected_late_stage_candidates | DECIMAL    | Future candidate-pool assumption           |
| assumed_start_probability       | DECIMAL    | Projected conversion probability           |
| projected_start_capacity        | DECIMAL    | Planning estimate of recruiting throughput |
| forecast_as_of_date             | DATE       | 2026-06-30                                 |
| assumption_rationale            | STRING     | Basis for estimate                         |

These are aggregate planning assumptions, not actual candidate records.

Do not create fictitious future applications, interviews or hires to populate them.

July must be calculated using the actual observed pipeline and the point-based capacity model instead of these top-down inputs.

---

# 9. Analytics-ready data marts

All marts must be derived programmatically from the dimension and fact tables.

Do not generate independent random metric values inside marts.

## 9.1 mart_hiring_delivery_monthly.csv

Grain: One month × business unit.

Composite primary key: `month_start`, `business_unit_id`

| Column                  | Type       | Definition                                  |
| ----------------------- | ---------- | ------------------------------------------- |
| month_start             | DATE       | Reporting month                             |
| business_unit_id        | STRING, FK | dim_business_unit                           |
| approved_planned_starts | INT        | Approved baseline seat demand               |
| actual_starts           | INT?       | Observed employee starts                    |
| hiring_variance         | INT?       | Actual minus planned                        |
| hiring_attainment_rate  | DECIMAL?   | Actual divided by planned                   |
| on_time_starts          | INT?       | Due seats started by original commitment    |
| hire_on_time_rate       | DECIMAL?   | On-time seats divided by due approved seats |
| accepted_offer_count    | INT?       | Accepted offers by decision month           |
| avg_ttf_days            | DECIMAL?   | Average valid TTF                           |
| median_ttf_days         | DECIMAL?   | Median valid TTF                            |
| record_type             | STRING     | historical_actual, future_plan              |

Generate every business unit for every month across the full horizon.

Future actual fields and historical performance ratios must remain null rather than zero.

Company-wide rates must be recalculated from aggregated counts, not averaged across business-unit rates.

Calculate cumulative attainment dynamically in Power BI or a downstream query.

## 9.2 mart_seat_snapshot.csv

Grain: One hiring seat × June 30 operational snapshot.

Composite primary key: `seat_id`, `as_of_date`

| Column                         | Type        | Definition                                           |
| ------------------------------ | ----------- | ---------------------------------------------------- |
| seat_id                        | STRING, FK  | fct_hiring_seat                                      |
| as_of_date                     | DATE        | 2026-06-30                                           |
| requisition_id                 | STRING, FK  | fct_requisition                                      |
| business_unit_id               | STRING, FK  | dim_business_unit                                    |
| workload_group_id              | STRING, FK  | dim_workload_group                                   |
| recruiter_id                   | STRING?, FK | dim_recruiter                                        |
| role_id                        | STRING, FK  | dim_role                                             |
| seat_status                    | STRING      | Status reconstructed at cutoff                       |
| target_start_date              | DATE        | Current committed date                               |
| requisition_age_days           | INT?        | Cutoff minus approval for open work                  |
| days_until_target_start        | INT         | Target date minus cutoff                             |
| active_pre_acceptance_flag     | BOOL        | Open or in_progress                                  |
| workload_points                | DECIMAL     | Role weight if actively recruiting; otherwise 0      |
| july_due_flag                  | BOOL        | Eligible unresolved July commitment                  |
| eligible_late_stage_candidates | INT         | Distinct eligible candidates                         |
| coverage_target                | DECIMAL     | 2.0                                                  |
| stage_delay_flag               | BOOL        | Defined stage-delay condition                        |
| hiring_risk_flag               | BOOL        | Risk classification for July                         |
| primary_risk_reason            | STRING      | thin_pipeline, stage_delay, on_track, not_applicable |

Include planned, filled, cancelled and active seats so that leadership can reconcile their overall staffing position.

The July risk flags apply only to eligible upcoming hiring commitments.

## 9.3 mart_pipeline_snapshot.csv

Grain: One active application at the cutoff.

Composite primary key: `application_id`, `as_of_date`

| Column                         | Type        | Definition                 |
| ------------------------------ | ----------- | -------------------------- |
| application_id                 | STRING, FK  | fct_application            |
| as_of_date                     | DATE        | 2026-06-30                 |
| candidate_id                   | STRING, FK  | dim_candidate              |
| seat_id                        | STRING, FK  | fct_hiring_seat            |
| business_unit_id               | STRING, FK  | dim_business_unit          |
| recruiter_id                   | STRING?, FK | dim_recruiter              |
| stage_id                       | STRING, FK  | dim_stage                  |
| stage_entry_date               | DATE        | Latest actual stage entry  |
| stage_age_days                 | INT         | Cutoff minus stage entry   |
| stage_sla_days                 | INT         | Applicable stage SLA       |
| sla_breach_flag                | BOOL        | Stage age exceeds SLA      |
| july_due_flag                  | BOOL        | Linked to July demand      |
| eligible_late_stage_flag       | BOOL        | Eligible for July forecast |
| assumed_july_start_probability | DECIMAL?    | 0.50 when eligible         |

Exclude rejected, withdrawn and otherwise closed applications from the active pipeline.

Candidates on cancelled, filled or on-hold seats must not contribute to eligible July coverage.

## 9.4 mart_funnel_cohort_monthly.csv

Grain: One application submission month × business unit × source × cohort scope.

Composite primary key: `cohort_month`, `business_unit_id`, `source_id`, `cohort_scope`

| Column                    | Type       | Definition                                   |
| ------------------------- | ---------- | -------------------------------------------- |
| cohort_month              | DATE       | Application submission month                 |
| business_unit_id          | STRING, FK | dim_business_unit                            |
| source_id                 | STRING, FK | dim_source                                   |
| cohort_scope              | STRING     | all_observed, closed_as_of                   |
| as_of_date                | DATE       | 2026-06-30                                   |
| applications              | INT        | Distinct applications                        |
| screened                  | INT        | Applications reaching screened               |
| interviewed               | INT        | Applications reaching interviewed            |
| decided_offers            | INT        | Applications with accepted or declined offer |
| accepted_offers           | INT        | Applications with accepted offer             |
| declined_offers           | INT        | Applications with declined offer             |
| screening_conversion_rate | DECIMAL?   | Screened divided by applications             |
| interview_conversion_rate | DECIMAL?   | Interviewed divided by screened              |
| interview_to_offer_rate   | DECIMAL?   | Decided offers divided by interviewed        |
| offer_acceptance_rate     | DECIMAL?   | Accepted divided by decided offers           |
| overall_conversion_rate   | DECIMAL?   | Accepted divided by applications             |

For the executive dashboard baseline, filter to:

- Application submission dates in January–June 2026.
- cohort_scope = closed_as_of.

The all_observed cohort includes ongoing applications and must not be interpreted as fully matured conversion.

Do not sum both cohort scopes together.

## 9.5 mart_source_quality_monthly.csv

Grain: One actual start month × business unit × recruitment source.

Composite primary key: `start_cohort_month`, `business_unit_id`, `source_id`

| Column                   | Type       | Definition                                |
| ------------------------ | ---------- | ----------------------------------------- |
| start_cohort_month       | DATE       | Employee start cohort                     |
| business_unit_id         | STRING, FK | dim_business_unit                         |
| source_id                | STRING, FK | dim_source                                |
| as_of_date               | DATE       | 2026-06-30                                |
| total_starts             | INT        | Actual employee starts                    |
| eligible_60d_starts      | INT        | Starts with complete 60-day follow-up     |
| early_exits_60d          | INT        | Eligible employees exiting within 60 days |
| retained_60d             | INT        | Eligible starts minus early exits         |
| early_attrition_60d_rate | DECIMAL?   | Early exits divided by eligible starts    |
| retention_60d_rate       | DECIMAL?   | Retained divided by eligible starts       |
| small_sample_flag        | BOOL       | Eligible cohort below 20                  |

Calculate source contribution and comparisons dynamically across the selected reporting period.

Do not average monthly or business-unit attrition rates.

## 9.6 mart_recruiter_daily_workload.csv

Grain: One actual calendar date × recruiter × business unit.

Composite primary key: `snapshot_date`, `recruiter_id`, `business_unit_id`

| Column                    | Type       | Definition                                          |
| ------------------------- | ---------- | --------------------------------------------------- |
| snapshot_date             | DATE       | Historical daily snapshot                           |
| recruiter_id              | STRING, FK | dim_recruiter                                       |
| business_unit_id          | STRING, FK | dim_business_unit                                   |
| active_wip_seats          | INT        | Active pre-acceptance seats                         |
| active_workload_points    | DECIMAL    | Weighted active seats                               |
| active_requisitions       | INT        | Distinct requisitions containing owned active seats |
| accepted_offer_throughput | INT        | Acceptance events that day                          |
| actual_starts             | INT        | Starts attributed to recruiter at valid acceptance  |

Reconstruct daily workload using actual seat lifecycle events and effective-dated recruiter assignments.

Use end-of-day status and ownership.

Generate only historical dates through June 30, 2026.

Include zero-workload combinations where necessary to calculate valid average WIP.

Do not repeat the recruiter's entire capacity budget across business units in this table.

Requisition counts may be non-additive when multiple recruiters own seats under the same requisition.

## 9.7 mart_capacity_workload_group.csv

Grain: One active workload group at the June 30 snapshot.

Composite primary key: `workload_group_id`, `as_of_date`

| Column                   | Type       | Definition                           |
| ------------------------ | ---------- | ------------------------------------ |
| workload_group_id        | STRING, FK | dim_workload_group                   |
| as_of_date               | DATE       | 2026-06-30                           |
| business_unit_id         | STRING, FK | dim_business_unit                    |
| july_due_seats           | INT        | Upcoming July commitments            |
| active_wip_seats         | INT        | Active concurrent seats              |
| late_stage_candidates    | INT        | Eligible July candidates             |
| at_risk_seats            | INT        | July seats classified at risk        |
| primary_risk_signal      | STRING     | thin_pipeline, stage_delay, on_track |
| current_recruiter_id     | STRING, FK | Actual owner                         |
| proposed_recruiter_id    | STRING, FK | Scenario owner                       |
| workload_points_per_seat | DECIMAL    | Role weight                          |
| expected_ttf_days        | DECIMAL    | Expected cycle time                  |
| demand_points            | DECIMAL    | Active seats × weight                |

This mart is the primary input for the Excel Workload worksheet.

For the baseline, each group must have a homogeneous complexity weight and expected TTF.

## 9.8 mart_recruiter_capacity_scenario.csv

Grain: One recruiter × allocation scenario × forecast month.

Composite primary key: `recruiter_id`, `scenario_id`, `forecast_month`

| Column                    | Type       | Definition                               |
| ------------------------- | ---------- | ---------------------------------------- |
| recruiter_id              | STRING, FK | dim_recruiter                            |
| scenario_id               | STRING     | current_allocation, balanced_allocation  |
| forecast_month            | DATE       | 2026-07-01                               |
| as_of_date                | DATE       | 2026-06-30                               |
| nominal_capacity_points   | DECIMAL    | Nominal budget                           |
| availability_pct          | DECIMAL    | Productive availability                  |
| effective_capacity_points | DECIMAL    | Nominal × availability                   |
| assigned_wip_seats        | INT        | Assigned active seats                    |
| assigned_workload_points  | DECIMAL    | Weighted workload                        |
| capacity_utilization      | DECIMAL?   | Assigned points divided by capacity      |
| overload_points           | DECIMAL    | Positive excess over capacity            |
| spare_capacity_points     | DECIMAL    | Positive unused capacity                 |
| capacity_factor           | DECIMAL    | Proportional WIP constraint              |
| effective_wip_seats       | DECIMAL    | Assigned WIP adjusted by capacity factor |
| accepted_offer_capacity   | DECIMAL    | Role-specific throughput estimate        |
| start_capacity            | DECIMAL    | Throughput × offer-to-start yield        |

Create one record for each of the six recruiters in each July allocation scenario, including recruiters with zero assigned workload.

## 9.9 mart_hiring_forecast_monthly.csv

Grain: One forecast month × business unit × scenario.

Composite primary key: `forecast_month`, `business_unit_id`, `scenario_id`

| Column                          | Type       | Definition                                            |
| ------------------------------- | ---------- | ----------------------------------------------------- |
| forecast_month                  | DATE       | July–December 2026                                    |
| business_unit_id                | STRING, FK | dim_business_unit                                     |
| scenario_id                     | STRING     | current_allocation, balanced_allocation, h2_base_plan |
| as_of_date                      | DATE       | 2026-06-30                                            |
| approved_hiring_demand          | INT        | Finance-approved future demand                        |
| observed_late_stage_candidates  | INT?       | Actual July pool                                      |
| projected_late_stage_candidates | DECIMAL?   | August–December planning estimate                     |
| pipeline_coverage_ratio         | DECIMAL?   | Observed or projected pool divided by demand          |
| assumed_start_probability       | DECIMAL    | Conversion assumption                                 |
| pipeline_expected_starts        | DECIMAL    | Candidate-limited forecast                            |
| capacity_expected_starts        | DECIMAL    | Capacity-limited estimate                             |
| constrained_expected_starts     | DECIMAL    | Minimum of demand, pipeline and capacity              |
| expected_hiring_gap             | DECIMAL    | Demand minus constrained forecast                     |
| forecast_attainment_rate        | DECIMAL?   | Constrained forecast divided by demand                |
| observed_at_risk_seats          | INT?       | Actual July risk count                                |
| binding_constraint              | STRING     | demand, pipeline, capacity, multiple                  |
| forecast_method                 | STRING     | snapshot_capacity_heuristic, top_down_planning        |

July must have current and balanced allocation scenarios.

August through December may use a separate h2_base_plan scenario based on aggregate future assumptions.

Do not add July current and balanced forecasts together. They represent alternative scenarios for the same demand.

Do not populate future actual hires in this mart.

---

# 10. Metric definitions and business rules

## 10.1 Hiring attainment

Hiring attainment = actual employee starts / approved baseline planned starts.

Actuals use actual_start_date.

Plan uses baseline_planned_start_date.

Keep these date bases independent.

Hiring variance = actual starts - planned starts.

Do not use accepted offers as a substitute for employee starts.

## 10.2 Time to fill

Time to fill = accepted offer response date - actual requisition approval date.

Use calendar days.

Calculate at the hiring-seat/accepted-offer level, not at a repeated requisition-level value.

For the primary observed TTF metric, include successful or currently valid accepted offers and exclude rescinded or pre-start-withdrawn offers.

Retain the original dates for separate unsuccessful-offer cycle-time analysis.

Do not subtract hold periods unless producing a separately defined net-active-cycle metric.

Use offer acceptance month as the primary reporting date for observed TTF.

Exclude planned and unresolved seats without valid acceptance from completed TTF calculations.

## 10.3 Hire-on-time rate

Hire-on-time rate = approved seats starting on or before their original committed start date / approved seats due within the reporting period.

Use the original baseline commitment, not a target date that was subsequently moved.

Unfilled and cancelled approved baseline seats remain in the denominator for this Finance-aligned metric.

If an operational SLA metric excludes formally cancelled demand, publish it as a separate measure with its own denominator.

## 10.4 Requisition aging

For active recruiting seats:

Requisition age = as-of date - requisition approval date.

Preserve requisition age separately from candidate stage age.

Age bands may include:

- 0–15 days.
- 16–30 days.
- 31–45 days.
- 46–60 days.
- More than 60 days.

Planned requisitions must have null actual requisition age.

## 10.5 Pipeline coverage

Eligible July late-stage candidates are distinct candidates who:

- Have an active application at the cutoff.
- Are linked to a July-due active seat.
- Have reached final_interview, offer_preparation or offer_extended.
- Have not accepted an offer.
- Have not been rejected or withdrawn.
- Are not associated with a cancelled, filled or on-hold seat.

Pipeline coverage = eligible distinct late-stage candidates / upcoming July hiring seats.

Calculate at seat, business-unit and total-company levels.

The July baseline assumes each eligible candidate appears only once in the eligible pool.

## 10.6 Hiring risk

Classify a July-due active seat as at risk if either of these conditions is met:

Condition A — Thin pipeline:

- Fewer than two eligible late-stage candidates.

Condition B — Stage delay threatening the target date:

- At least two eligible late-stage candidates exist.
- All eligible candidates are beyond the applicable stage SLA.
- No more than 14 days remain before the current target start date.

Risk reason precedence:

1. thin_pipeline
2. stage_delay
3. on_track

Use not_applicable for seats outside the July risk population.

Hiring risk rate = at-risk July seats / total July-due seats.

A forecast shortfall and an at-risk seat are different concepts.

Do not assume that every at-risk seat will fail or that all forecasted misses must correspond to a specific flagged seat.

## 10.7 Recruitment funnel

Calculate funnel counts using distinct applications within a consistent application cohort.

An application reaches a stage if at least one corresponding stage event exists before or on the cutoff.

Use unique applications reaching each stage, not total stage-event counts.

For the baseline closed cohort, an application must have reached a terminal application outcome by June 30, 2026.

Do not mix event-period conversion with application-cohort conversion.

## 10.8 Offer acceptance

Offer acceptance rate = accepted offers / (accepted offers + declined offers).

Exclude pending and employer-withdrawn offers from the denominator.

Preserve historical acceptance even when the candidate later withdraws or the offer is rescinded.

Distinguish offer acceptance rate from offer-to-start yield.

## 10.9 First 60-day attrition

Use start-cohort analysis.

An employment record is eligible when:

actual_start_date + 60 calendar days <= as_of_date.

For an eligible employee, early exit means:

0 < actual_exit_date - actual_start_date <= 60 days.

First 60-day attrition = eligible early exits / eligible starts.

First 60-day retention = 1 - first 60-day attrition.

Exclude immature cohorts from both the numerator and denominator, including employees who have already exited early but whose cohort observation window is incomplete.

Do not divide early exits by average headcount.

Do not interpret early attrition as a complete measure of quality of hire.

## 10.10 Source effectiveness

Source contribution = starts attributed to source / total starts.

Compare source contribution with:

- Application-to-offer conversion.
- Offer acceptance.
- First 60-day retention.
- First 60-day attrition.

Calculate conversion using an application cohort and retention using an employment start cohort.

Show eligible cohort counts alongside attrition rates.

Do not claim a causal relationship between recruitment source and retention.

---

# 11. Point-based capacity model and Little's Law

## 11.1 Workload points

Assigned workload points = sum of active pre-acceptance seats × applicable role points.

Workload points represent relative concurrent recruiting effort.

They are not hours, headcount or completed hires.

Calculate workload using all active recruiting seats as of June 30, not only seats due in July.

## 11.2 Effective capacity

Effective capacity points = nominal capacity points × productive availability.

Baseline:

25 × 0.80 = 20 points per recruiter.

Capacity utilization = assigned workload points / effective capacity points.

Overload points = max(0, assigned points - effective capacity points).

Spare capacity points = max(0, effective capacity points - assigned points).

Overall team utilization = total assigned points / total effective points.

Team overload = sum of individual recruiter overload points.

Do not calculate team overload solely as total assigned points minus total available points, because spare capacity elsewhere can hide individual overload.

## 11.3 Capacity factor

For each recruiter:

capacity_factor = min(1, effective_capacity_points / assigned_workload_points)

When assigned workload is zero, use capacity_factor = 1 and effective WIP = 0.

When available capacity is zero and workload is positive, use capacity_factor = 0.

Effective WIP for a workload group = group active WIP seats × assigned recruiter's capacity factor.

This allocates constrained recruiter capacity proportionally across assigned workload.

## 11.4 Little's Law

Use:

L = λ × W

Where:

- L = average work in progress, measured in active pre-acceptance hiring seats.
- λ = average throughput, measured in accepted offers per calendar day.
- W = average approval-to-acceptance cycle time in calendar days.

For the simplified planning model:

Estimated accepted-offer capacity = effective WIP / expected role time to fill × planning horizon days.

Calculate this independently for each workload group, then aggregate.

Do not divide workload points directly by time to fill.

Workload points must first be translated into effective hiring-seat WIP.

Estimated start capacity = accepted-offer capacity × offer-to-start yield.

Use the 90% long-run offer-to-start assumption.

Treat this result as a steady-state planning proxy, not an exact dated employee start forecast.

## 11.5 Historical calibration

Use historical daily WIP, accepted-offer throughput and observed time to fill to evaluate the assumptions.

Calculate:

- Average daily WIP over a selected period.
- Accepted offers per calendar day.
- Average and median observed cycle time.
- Historical workload points by recruiter.
- Observed offer-to-start yield for resolved or sufficiently mature accepted offers.

Explain that historical Little's Law comparisons require consistent process boundaries, stable flow and consideration of cancellations, holds, reopened seats and unsuccessful exits.

The simple baseline uses effective active WIP and expected approval-to-acceptance time as approximations.

Do not claim that a single end-of-month snapshot is equivalent to average historical WIP.

## 11.6 Pipeline-based forecast

For each business unit:

Pipeline expected starts = min(July demand, eligible late-stage candidates × 0.50).

The baseline assumes candidates can be matched to compatible seats within the same business unit.

This is a pooled planning heuristic, not a candidate-to-seat matching simulation.

## 11.7 Capacity-constrained forecast

For each business unit and allocation scenario:

Constrained expected starts = min(hiring demand, pipeline expected starts, capacity-based expected starts).

Expected hiring gap = hiring demand - constrained expected starts.

Calculate the minimum at business-unit level and then sum across business units.

Do not take only the minimum of total company demand, total company pipeline and total company capacity, because recruiter expertise and talent pools are not perfectly interchangeable.

Do not multiply the pipeline probability and offer-to-start yield together. They are used in two separate constraints.

Preserve fractional expected values internally. Round only for display.

## 11.8 Scenario logic

Evaluate current_allocation and balanced_allocation against the same demand, pipeline and cutoff.

Only recruiter allocation changes between scenarios.

Workload balancing must not create new candidates, reduce historical time to fill, alter actual hires or automatically remove existing risk flags.

Additional productivity improvements or sourcing assumptions require explicitly defined alternative scenarios.

---

# 12. Mandatory dashboard reconciliation targets

Generate transaction-level records that reproduce all targets below.

These targets are acceptance criteria for the synthetic dataset.

## 12.1 Hiring delivery: January–June 2026

| Month    | Monthly planned starts | Monthly actual starts | Cumulative plan | Cumulative actual |
| -------- | ---------------------: | --------------------: | --------------: | ----------------: |
| January  |                     25 |                    24 |              25 |                24 |
| February |                     30 |                    27 |              55 |                51 |
| March    |                     30 |                    27 |              85 |                78 |
| April    |                     35 |                    29 |             120 |               107 |
| May      |                     40 |                    32 |             160 |               139 |
| June     |                     40 |                    29 |             200 |               168 |

Required results:

- Approved planned starts = 200.
- Actual employee starts = 168.
- Hiring attainment = 0.84.
- Hiring variance = -32.
- Observed average time to fill = 38 days.
- Time-to-fill target = 35 days.

Generate varied time-to-fill values rather than assigning exactly 38 days to every hire.

Ensure the 168 successful H1 hires have valid H1 accepted offers and an aggregate time to fill of 38 days.

For simplicity, also give the 12 unsuccessful H1 accepted-offer records an average initial acceptance cycle of 38 days so that both the gross and valid acceptance cycle views reconcile to the mockup's displayed average.

Represent the 32 unfulfilled H1 plan seats through appropriate cancelled or on-hold outcomes in this baseline. Keep these seats outside the 70 active pre-acceptance WIP seats at June 30.

## 12.2 Recruitment funnel

Use the closed application cohort submitted during January–June 2026.

| Stage           | Required count |
| --------------- | -------------: |
| Applications    |          1,600 |
| Screened        |            640 |
| Interviewed     |            320 |
| Decided offers  |            220 |
| Accepted offers |            180 |
| Declined offers |             40 |

Required conversion rates:

- Application to screened = 40%.
- Screened to interviewed = 50%.
- Interviewed to decided offer = 68.75%.
- Offer acceptance = 81.8181818%.
- Application to accepted offer = 11.25%.

Generate 168 actual starts from the 180 accepted offers.

For the remaining 12 accepted offers, use realistic pre-start withdrawal or rescission outcomes observed before the cutoff.

Assign their seats to appropriate unfulfilled H1 plan records.

The 62 active July late-stage candidates belong to an ongoing pipeline, not this closed application cohort.

Additional active applications are permitted.

Do not generate 1,600 total applications and then incorrectly include unfinished pipeline applications in the closed-cohort denominator.

## 12.3 Source effectiveness and first 60-day attrition

Use H1 2026 actual start cohorts.

| Source            | Total starts | Eligible 60-day starts | Early exits |
| ----------------- | -----------: | ---------------------: | ----------: |
| Direct sourcing   |           66 |                     40 |           3 |
| Employee referral |           48 |                     32 |           1 |
| Job boards        |           36 |                     23 |           3 |
| Agency            |           18 |                     12 |           1 |
| Total             |          168 |                    107 |           8 |

Required rates:

- Direct sourcing = 7.5%.
- Employee referral = 3.125%.
- Job boards = 13.0434783%.
- Agency = 8.3333333%.
- Total = 7.4766355%.

Display the overall attrition rate as 7.5% when rounded to one decimal place.

Allocate the 107 eligible starts across January through April.

Generate all May starts after May 1, 2026, ensuring they have not completed 60 days of observation at June 30.

The 32 May starts and 29 June starts therefore form 61 immature employment records.

Historical 2025 starts must remain outside the H1 2026 source-quality reconciliation.

## 12.4 July hiring demand and risk

| Business unit    | July seats | Late-stage candidates | Coverage | At-risk seats |
| ---------------- | ---------: | --------------------: | -------: | ------------: |
| Sales            |         16 |                    20 |     1.25 |             8 |
| Customer Success |         10 |                    14 |     1.40 |             4 |
| Engineering      |          8 |                    16 |     2.00 |             2 |
| Operations       |          6 |                    12 |     2.00 |             0 |
| Total            |         40 |                    62 |     1.55 |            14 |

Required results:

- July approved demand = 40 seats.
- Eligible late-stage candidates = 62.
- Pipeline coverage = 1.55.
- At-risk seats = 14.
- Hiring risk rate = 0.35.
- Pipeline-based expected starts = 31.
- Expected hiring shortfall from pipeline forecast = 9.

All 40 July due seats must be active and pre-acceptance at June 30.

Do not generate a separate accepted-offer backlog for these baseline July seats.

Use actual candidate-to-seat assignments and observed stage dates to derive the risk flags.

For Sales:

- Eight seats have adequate coverage.
- Eight seats have fewer than two eligible candidates.

For Customer Success:

- Six seats have adequate coverage.
- Four seats have fewer than two eligible candidates.

For Engineering:

- All eight seats have two eligible candidates.
- Two seats meet the stage-delay condition.

For Operations:

- All six seats have two eligible candidates.
- No seats meet the stage-delay condition.

Ensure candidates and seats classified as healthy do not accidentally meet other risk rules.

---

# 13. Mandatory Capacity-to-Hire reconciliation targets

## 13.1 Workload-group configuration

Generate these exact eight workload groups in the June 30 baseline.

| Group | BU               | July due | Active WIP | Late stage | At risk | Current owner | Proposed owner |
| ----- | ---------------- | -------: | ---------: | ---------: | ------: | ------------- | -------------- |
| SAL-A | Sales            |        8 |         13 |         10 |       4 | Recruiter 1   | Recruiter 1    |
| SAL-B | Sales            |        8 |         13 |         10 |       4 | Recruiter 1   | Recruiter 6    |
| CS-A  | Customer Success |        5 |          9 |          7 |       2 | Recruiter 2   | Recruiter 2    |
| CS-B  | Customer Success |        5 |          9 |          7 |       2 | Recruiter 2   | Recruiter 2    |
| ENG-A | Engineering      |        4 |          8 |          8 |       1 | Recruiter 3   | Recruiter 3    |
| ENG-B | Engineering      |        4 |          8 |          8 |       1 | Recruiter 4   | Recruiter 4    |
| OPS-A | Operations       |        3 |          5 |          6 |       0 | Recruiter 5   | Recruiter 5    |
| OPS-B | Operations       |        3 |          5 |          6 |       0 | Recruiter 5   | Recruiter 5    |
| Total | All              |       40 |         70 |         62 |      14 | —             | —              |

The 30 additional active seats have target start dates beyond July and compete for current recruiter capacity.

Allocate 20 of these seats to August and 10 to September, maintaining the required business-unit and workload-group totals.

Generate actual applications for these later active seats if appropriate. They must not contribute to the July candidate coverage calculation.

## 13.2 Recruiter capacity reconciliation

| Recruiter   | Current WIP | Current points | Effective capacity | Proposed WIP | Proposed points |
| ----------- | ----------: | -------------: | -----------------: | -----------: | --------------: |
| Recruiter 1 |          26 |             39 |                 20 |           13 |            19.5 |
| Recruiter 2 |          18 |             18 |                 20 |           18 |              18 |
| Recruiter 3 |           8 |             20 |                 20 |            8 |              20 |
| Recruiter 4 |           8 |             20 |                 20 |            8 |              20 |
| Recruiter 5 |          10 |             10 |                 20 |           10 |              10 |
| Recruiter 6 |           0 |              0 |                 20 |           13 |            19.5 |
| Total       |          70 |            107 |                120 |           70 |             107 |

Required results:

- Team utilization = 107 / 120 = 89.1666667%.
- Recruiter 1 current utilization = 195%.
- Recruiter 6 current utilization = 0%.
- Current individual overload points summed across team = 19.
- Proposed individual overload points summed across team = 0.
- Recruiter 1 proposed utilization = 97.5%.
- Recruiter 6 proposed utilization = 97.5%.

The proposed scenario must conserve all 70 seats and all 107 workload points.

## 13.3 Forecast reconciliation

| Business unit    | Demand | Pipeline forecast | Current constrained forecast | Balanced constrained forecast |
| ---------------- | -----: | ----------------: | ---------------------------: | ----------------------------: |
| Sales            |     16 |                10 |                            8 |                            10 |
| Customer Success |     10 |                 7 |                            7 |                             7 |
| Engineering      |      8 |                 8 |                            8 |                             8 |
| Operations       |      6 |                 6 |                            6 |                             6 |
| Total            |     40 |                31 |                           29 |                            31 |

The unrounded capacity-based start proxies must reconcile to:

| Business unit    | Current start capacity | Balanced start capacity |
| ---------------- | ---------------------: | ----------------------: |
| Sales            |                 8.0000 |                 15.6000 |
| Customer Success |                13.8857 |                 13.8857 |
| Engineering      |                 8.6400 |                  8.6400 |
| Operations       |                10.8000 |                 10.8000 |

Expected business conclusions:

- Current allocation forecast = 29 starts.
- Balanced allocation forecast = 31 starts.
- Improvement = 2 expected starts.
- Remaining forecast shortfall = 9 starts.
- Balanced forecast attainment = 77.5%.
- Workload balancing removes the additional Sales capacity constraint.
- Sales and Customer Success remain pipeline constrained.

---

# 14. H2 2026 workforce planning extension

Extend the approved hiring plan into December 2026.

Use the following illustrative monthly demand totals:

| Month     | Approved planned starts |
| --------- | ----------------------: |
| July      |                      40 |
| August    |                      32 |
| September |                      36 |
| October   |                      38 |
| November  |                      34 |
| December  |                      30 |
| Total     |                     210 |

Of the 210 H2 demand seats:

- 70 are already active recruiting work at June 30.
- 40 of those active seats are due in July.
- 20 are due in August.
- 10 are due in September.
- The remaining 140 seats represent future planned requisitions.

Allocate business-unit demand logically while preserving the July requirements and active-seat totals.

For August–December, create aggregate pipeline and throughput assumptions that reveal potential staffing shortfalls.

Suggested patterns:

- Sales expansion creates sustained hiring pressure.
- Customer Success has a moderate talent-supply constraint.
- Engineering specialist hiring requires longer lead times.
- Operations has more predictable throughput.

Use realistic future planning assumptions and explain them in the README.

Do not assume July's exact candidate pool remains available for future periods.

Do not simulate future recruitment events as actual observations.

Do not automatically carry July missed starts into August demand unless a separate rollover scenario explicitly models the transfer and prevents duplicate seat counting.

The H2 base plan should demonstrate a credible hiring gap without representing the projections as known future outcomes.

---

# 15. Historical 2025 data generation

Generate a realistic historical baseline for all 12 months of 2025.

Suggested volume ranges:

- Approved planned seats: approximately 280–380.
- Actual starts: approximately 240–330.
- Applications: approximately 2,000–4,000.
- Requisitions: enough to include a meaningful mix of single-seat and multi-seat demand.

Ensure actual starts never exceed the available linked seats.

Include:

- Seasonal hiring patterns.
- Role-specific time-to-fill distributions.
- Recruiter workload variation.
- Some cancelled and on-hold demand.
- Candidate rejection and withdrawal.
- Offer declines.
- A mix of successful and unsuccessful recruitment processes.
- Early and later employment exits.
- Recruiter assignment changes.

Generate sufficient historical records to estimate workload patterns, role-specific throughput, conversion and retention.

Do not add unintended 2025 employment starts or application cohorts to the mandatory H1 2026 reconciliation populations.

Requisitions supporting January 2026 hires may have been approved in 2025.

---

# 16. Intentional analytical data stories

## Story 1 — Growing hiring delivery shortfall

Embed the mandatory cumulative hiring trend showing a gap increasing from one hire in January to 32 by June.

Create supporting seat outcomes and plausible reasons, including cancellations, paused hiring, scarce talent and unsuccessful offers.

Insight:

Recruitment delivery is not keeping pace with approved workforce demand.

Recommended business action:

Partner with Finance and TA leadership to evaluate hiring priorities, operational staffing impacts and recovery plans.

Portfolio demonstration:

Show planned versus actual starts, cumulative variance, attainment and the H2 forecast.

## Story 2 — Hidden recruiter capacity bottleneck

Embed the exact June 30 workload allocation.

Recruiter 1 has 39 workload points against 20 available points, while Recruiter 6 has no assigned active seats and 20 available points.

The proposed scenario transfers SAL-B, representing 13 active seats and 19.5 points.

Insight:

Overall team utilization hides an individual recruiter bottleneck.

Recommended business action:

Redistribute compatible workload before recommending additional TA headcount.

Portfolio demonstration:

Compare recruiter utilization, overload points, Little's Law throughput and forecast results before and after balancing.

## Story 3 — Different causes of hiring risk

Sales and Customer Success must have insufficient candidate coverage.

Engineering must have adequate overall coverage but two at-risk seats caused by final-interview or offer-stage delays.

Embed realistic requisition aging and delayed interview feedback.

For each Engineering risk seat, ensure all eligible candidates meet the SLA-breach condition and the target start date is within the defined urgency window.

Insight:

Pipeline scarcity and process bottlenecks require different interventions.

Recommended business action:

Increase targeted sourcing for Sales and Customer Success while improving Engineering interview coordination and feedback turnaround.

Portfolio demonstration:

Use coverage, requisition age, stage age, risk reason and days until target start.

## Story 4 — Offer acceptance and candidate fallout

Generate exactly 40 declined offers in the H1 closed cohort.

Distribute the decline reasons as follows:

| Decline reason        | Count |
| --------------------- | ----: |
| compensation_mismatch |    16 |
| competing_offer       |    12 |
| lengthy_process       |     8 |
| other                 |     4 |

Embed realistic variations in compensation, hiring cycle duration and role family.

Insight:

Offer acceptance is below target, and some decline reasons are potentially addressable through changes in the recruiting process.

Recommended business action:

Review compensation alignment, candidate communication and offer turnaround times.

Portfolio demonstration:

Show funnel conversion, offer-decline reasons, time to fill and acceptance rates by role and business unit.

Do not claim that a longer hiring process causes declines without further investigation.

## Story 5 — Hiring speed, source contribution and early retention

Embed the exact source volume and first 60-day attrition reconciliation.

Create variation in job families, employee start dates and time to fill across recruitment sources.

Ensure multiple sources are represented within the same business units so that source comparisons can be segmented.

Insight:

A high-volume or fast recruitment source does not necessarily produce the best retention outcome.

Recommended business action:

Investigate source quality alongside hiring speed, candidate fit and early retention before reallocating sourcing resources.

Portfolio demonstration:

Compare source contribution versus early attrition and time to fill versus early attrition using mature employment cohorts.

Show sample sizes and explain that onboarding, management, job fit and working conditions may also influence early exits.

---

# 17. Generation sequence

Follow a dependency-driven generation process.

Phase 1 — Configuration and dimensions:

- Create the global configuration and fixed seed.
- Generate date, business-unit, role, location, recruiter, recruiter-skill, source, stage and workload-group dimensions.

Phase 2 — Finance hiring demand:

- Generate 2025 approved hiring demand.
- Generate the exact H1 2026 monthly plan.
- Generate the exact July and H2 demand totals.

Phase 3 — Requisitions and seats:

- Create parent requisitions and individual hiring seats.
- Link each seat to its Finance plan record.
- Establish historical, active and future planned populations.
- Reserve the exact 70 active seats for the capacity model.

Phase 4 — Historical outcomes:

- Generate the required successful hires.
- Generate cancelled, on-hold and unsuccessful recruitment outcomes.
- Reserve the H1 source and mature-cohort quotas.
- Generate observed time-to-fill values satisfying the required mean.

Phase 5 — Applications and recruitment events:

- Build coherent candidate and application records.
- Generate valid stage histories.
- Generate interview and offer records.
- Enforce the exact closed application funnel counts.
- Generate actual employment records only for successful starts.
- Generate exits satisfying the required 60-day attrition totals.

Phase 6 — Operational pipeline:

- Generate the exact July late-stage pool.
- Allocate candidates to individual seats.
- Generate the required stage ages and risk conditions.
- Add plausible earlier-stage applications.
- Generate pipeline activity for later active demand if appropriate.

Phase 7 — Recruiter ownership and capacity:

- Generate historical ownership intervals.
- Generate monthly availability records.
- Reconcile current workload to the eight workload groups.
- Create separate current and balanced allocation scenarios.

Phase 8 — Future planning:

- Create planned requisitions and future hiring seats.
- Generate aggregate H2 forecast assumptions.
- Prohibit future actual recruitment or employment events.

Phase 9 — Data marts:

- Derive all nine required marts from the underlying dimensions and facts.
- Calculate metric values using the specified business definitions.
- Preserve all relevant primary and foreign keys.

Phase 10 — Validation and export:

- Execute schema, referential integrity, temporal and reconciliation tests.
- Correct any detected failures.
- Export the complete validated dataset.

---

# 18. Automated data quality and validation requirements

Implement automated Python assertions or equivalent tests.

## 18.1 Schema validation

For every table:

- All required columns exist.
- Column names exactly match the schema.
- Data types match the dictionary.
- Required fields are populated.
- Primary keys are unique and non-null.
- Composite keys are unique.
- Enumerated statuses contain only permitted values.
- Numeric ratios fall within valid ranges where applicable.
- Point weights, capacity budgets and planned demand are nonnegative.
- Expected time to fill is positive.

Capacity utilization may exceed 100%.

## 18.2 Referential integrity

Validate every declared foreign key.

There must be:

- Zero orphan hiring seats.
- Zero orphan applications.
- Zero orphan stage events.
- Zero orphan interviews.
- Zero orphan offers.
- Zero orphan employment records.
- Zero invalid recruiter assignments.
- Zero invalid role, source, location or business-unit references.
- Zero unmatched plan-to-seat relationships.

Validate redundant foreign keys across records to ensure their values are consistent with their parent entities.

Generate a join-audit report documenting row counts before and after key analytical joins.

## 18.3 Temporal integrity

Validate:

- No actual event occurs after June 30, 2026.
- No actual event occurs outside the allowed historical horizon.
- Requisition approval is on or before actual opening.
- Applications do not precede requisition activation.
- Stage progression follows valid chronological ordering.
- Interviews do not precede application submission.
- Offer extension does not precede the relevant recruitment stages.
- Offer response does not precede offer extension.
- Employment starts do not precede accepted offers.
- Employment exits occur after employee starts.
- Recruiter assignments are chronological and non-overlapping.
- Future planned requisitions have no actual recruiting events.
- Future planning assumptions were known by the cutoff.

## 18.4 Operational integrity

Validate:

- Every active seat has one primary owner.
- Planned seats have no actual recruiting ownership.
- On-hold, filled and cancelled seats do not contribute to active WIP.
- Requisition authorized seat counts reconcile to actual seat records.
- Requisition and seat statuses are logically consistent.
- Filled seats have exactly one employment start.
- Rescinded offers do not generate employee starts.
- Closed applications do not contribute to active pipeline.
- Every eligible July candidate belongs to an eligible July seat.
- Each July candidate is counted only once in the eligible pipeline.
- Risk flags are derived from the specified rules, not manually overwritten.

## 18.5 Funnel validation

Validate:

- Applications >= screened.
- Screened >= interviewed.
- Interviewed >= decided offers.
- Decided offers = accepted offers + declined offers.
- Accepted offers do not exceed decided offers.
- Closed and all-observed cohorts remain separate.
- H1 closed-cohort counts exactly match 1,600, 640, 320, 220 and 180.

## 18.6 Early attrition validation

Validate:

- Every eligible employment record has at least 60 days of observation.
- Every early exit belongs to an eligible start cohort.
- Early exits do not exceed eligible starts.
- Retained employees = eligible starts - early exits.
- H1 source-level starts reconcile to 168.
- H1 eligible starts reconcile to 107.
- H1 early exits reconcile to 8.
- No immature cohort is included in the denominator.

## 18.7 Capacity and forecast validation

Validate all mandatory values in Sections 12 and 13.

Additionally confirm:

- Active WIP = 70.
- Assigned workload points = 107.
- Team capacity points = 120.
- Each scenario conserves total seats and workload points.
- Current overload = 19.
- Balanced overload = 0.
- July due seats = 40.
- Eligible late-stage candidates = 62.
- At-risk seats = 14.
- Pipeline coverage = 1.55.
- Pipeline forecast = 31.
- Current constrained forecast = 29.
- Balanced constrained forecast = 31.
- Forecast improvement = 2.
- Remaining balanced forecast gap = 9.

Use an appropriate numeric tolerance for fractional calculations.

Do not round intermediate calculations merely to pass tests.

The constrained forecast must not exceed approved demand or either applicable forecast constraint.

## 18.8 Future planning validation

Validate:

- H2 approved demand = 210 seats.
- H2 already-active demand = 70 seats.
- H2 future planned demand = 140 seats.
- No actual employment starts exist after the cutoff.
- No future actual interviews or stage events exist.
- Future actual metrics in the monthly delivery mart are null.
- Forecast scenarios are not added together.
- Projected candidates are aggregate assumptions, not invented observed candidates.

## 18.9 Fail-fast requirement

Do not mark the dataset as complete if a mandatory reconciliation or referential integrity test fails.

Produce a validation report containing:

- Test identifier.
- Test description.
- Expected value.
- Observed value.
- Pass or fail.
- Affected table.
- Error explanation, if applicable.

When a mandatory test fails, correct the underlying records or generation logic, then rerun the validation suite.

Do not patch a mart to hide inconsistencies in the underlying fact tables.

---

# 19. Output folder structure

Organize the deliverable as follows:

```
talent_analytics_synthetic_dataset/
  config/
    generation_config.json
  data/
    dimensions/
      dim_date.csv
      dim_business_unit.csv
      dim_location.csv
      dim_role.csv
      dim_recruiter.csv
      dim_recruiter_skill.csv
      dim_source.csv
      dim_candidate.csv
      dim_stage.csv
      dim_workload_group.csv
    facts/
      fct_hiring_plan.csv
      fct_requisition.csv
      fct_hiring_seat.csv
      fct_seat_status_event.csv
      fct_recruiter_assignment.csv
      fct_application.csv
      fct_application_stage_event.csv
      fct_interview.csv
      fct_offer.csv
      fct_employment.csv
      fct_recruiter_capacity.csv
      fct_scenario_allocation.csv
      fct_planning_assumption.csv
      fct_future_forecast_input.csv
    marts/
      mart_hiring_delivery_monthly.csv
      mart_seat_snapshot.csv
      mart_pipeline_snapshot.csv
      mart_funnel_cohort_monthly.csv
      mart_source_quality_monthly.csv
      mart_recruiter_daily_workload.csv
      mart_capacity_workload_group.csv
      mart_recruiter_capacity_scenario.csv
      mart_hiring_forecast_monthly.csv
  scripts/
    generate_synthetic_data.py
    validate_data.py
    requirements.txt
  documentation/
    README.md
    data_dictionary.csv
    table_relationships.csv
    metric_definitions.csv
    power_bi_mapping.md
    excel_model_mapping.md
    data_stories.md
  validation/
    validation_report.csv
    reconciliation_summary.csv
    generation_manifest.json
```

Expected core analytical CSV files:

- 10 dimension tables.
- 14 fact tables.
- 9 data marts.
- 33 analytical tables in total.

Documentation and validation CSVs are additional.

---

# 20. Documentation requirements

## 20.1 Machine-readable data dictionary

Generate data_dictionary.csv with one row per table column.

Required fields:

- table_name
- table_type
- source_system
- table_grain
- column_name
- data_type
- is_nullable
- is_primary_key
- foreign_key_table
- foreign_key_column
- allowed_values
- column_description
- transformation_logic
- example_value

Document composite keys, uniqueness rules, nullable foreign keys and actual-versus-planning field classifications.

## 20.2 Table relationship specification

Generate table_relationships.csv containing:

- parent_table
- parent_column
- child_table
- child_column
- cardinality
- is_nullable
- relationship_purpose
- recommended_power_bi_relationship
- potential_double_counting_risk

Document fact-to-fact lineage relationships separately from recommended semantic-model relationships.

## 20.3 Metric definitions

Generate metric_definitions.csv containing:

- metric_name
- business_definition
- numerator
- denominator
- formula
- reporting_date_basis
- applicable_grain
- inclusion_rules
- exclusion_rules
- default_target
- primary_source_table
- known_limitations

## 20.4 Power BI mapping

Create a mapping document showing:

| Dashboard section           | Recommended source                          |
| --------------------------- | ------------------------------------------- |
| Hiring attainment           | mart_hiring_delivery_monthly                |
| Actual versus planned trend | mart_hiring_delivery_monthly                |
| Time to fill                | fct_offer, fct_application, fct_requisition |
| Requisition aging           | mart_seat_snapshot                          |
| July hiring risk            | mart_seat_snapshot                          |
| Pipeline coverage           | mart_seat_snapshot, mart_pipeline_snapshot  |
| Recruitment funnel          | mart_funnel_cohort_monthly                  |
| Offer decline analysis      | fct_offer                                   |
| Source effectiveness        | mart_source_quality_monthly                 |
| First 60-day attrition      | mart_source_quality_monthly, fct_employment |
| Recruiter workload trends   | mart_recruiter_daily_workload               |
| H2 hiring forecast          | mart_hiring_forecast_monthly                |

Provide recommended star-schema relationships.

Explain when to use raw fact tables instead of pre-aggregated marts.

For flexible filters not available in a mart's grain, calculate metrics from detailed fact tables.

Do not create ambiguous relationships between detailed facts and their aggregated marts.

Explain how to calculate weighted rates correctly in DAX.

## 20.5 Excel model mapping

Map the generated datasets to these existing workbook worksheets:

### Executive

Use:

- mart_hiring_forecast_monthly
- mart_recruiter_capacity_scenario
- mart_hiring_delivery_monthly

### Assumptions

Use:

- fct_planning_assumption
- dim_role
- July capacity assumptions from fct_recruiter_capacity

### Recruiters

Use:

- dim_recruiter
- dim_recruiter_skill
- fct_recruiter_capacity

### Workload

Use mart_capacity_workload_group as the primary input.

Map its columns to:

- Business unit.
- Seat group.
- July due seats.
- Active WIP seats.
- Late-stage candidates.
- At-risk seats.
- Primary risk signal.
- Current owner.
- Proposed owner.
- Points per seat.
- TTF days.
- Demand points.

Translate recruiter identifiers into the workbook's Recruiter 1 through Recruiter 6 display names.

Maintain Excel formulas for scenario calculations rather than replacing them with static mart outputs.

Use the scenario and forecast marts as independent expected-result checks for Excel.

### Model Guide

Document:

- Data source lineage.
- Point-weight rationale.
- Little's Law assumptions.
- Effective capacity and WIP logic.
- Scenario constraints.
- Forecast limitations.
- Data quality checks.
- Historical calibration approach.

---

# 21. Final completion report

After generating and validating the dataset, provide:

1. Complete output file list.
2. Row count for each table.
3. Summary of the data architecture.
4. Primary and foreign key validation results.
5. As-of-date validation results.
6. Dashboard metric reconciliation.
7. Capacity-model reconciliation.
8. H2 demand and forecast summary.
9. Explanation of the five embedded analytical stories.
10. Instructions for importing the CSVs into Power BI and Excel.
11. Instructions for regenerating the dataset using the fixed seed.

Show a sample of at least five rows from the most important tables.

Show all mandatory reconciliation targets with expected and observed values.

State clearly that the data is synthetic, the targets are illustrative and the forecasts have not been validated against actual organizational outcomes.

The final dataset should be realistic enough to showcase professional Talent Analytics, analytics engineering, data modeling, data governance, workforce planning and predictive decision-support capabilities during a hiring manager interview.

Do not prioritize apparent realism over logical consistency, temporal integrity or reproducibility.

The final acceptance standard is a clean, reusable dataset with intact joins, documented business definitions and successful automated reconciliation to both portfolio projects.
