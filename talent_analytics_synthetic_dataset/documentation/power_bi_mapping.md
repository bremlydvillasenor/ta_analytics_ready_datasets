# Power BI model guide

## Import and set table grains

In Power BI Desktop, import the CSV files from `data/dimensions`, `data/facts`, and `data/marts` with **Get data → Text/CSV**. In Power Query, assign types from `documentation/data_dictionary.csv`. Set identifiers to Text, ISO calendar fields to Date, and ratio fields to Decimal Number. Keep blank cells as null and format ratios as percentages in the report. Select an explicit locale if the system expects comma decimal separators.

Use `documentation/table_relationships.csv` for join keys, cardinality, and lineage. Review auto-detected relationships before loading. Use one-to-many, single-direction relationships from dimensions to each fact or mart. Join through a dimension only where its key exists at the target grain.

| Dimension | Recommended report relationships |
| --- | --- |
| Business unit | Filter `dim_business_unit` to rows with a null `effective_end_date` before relating it to facts and marts through `business_unit_id`. For historical function reporting, resolve the version in Power Query using the business unit ID and the fact date within the effective interval, then relate on `business_unit_version_id`. The application and offer tables obtain business unit through their seat or requisition lineage in a detailed reporting query. |
| Role and location | Connect `role_id` and `location_id` to detailed Finance, requisition, seat, and employment facts where present. Use role and job family from `dim_role`. Keep the fact filter paths unambiguous when a business-unit relationship already exists. |
| Source | Connect `source_id` to applications, employment, funnel, and source-quality data. Source follows the application that produced a hire. |
| Recruiter and workload group | Connect recruiter and group identifiers to the snapshot, workload, capacity, and scenario tables that carry them. Use separate recruiter roles when report filters distinguish current and proposed owners. |
| Stage and candidate | Use these dimensions for stage event analysis and active pipeline detail. Keep current-stage filtering separate from stage-entry filtering. |

Use the appropriate role of `dim_date` for each visual. A month-based mart joins on its first-of-month date and is best filtered by full month selections. In detailed facts, use role-playing date dimensions or activate an appropriate inactive relationship in a measure. Keep one active date path to each reporting grain, and keep the snapshot date available as the data cutoff.

| Date role | Detailed field | Mart period |
| --- | --- | --- |
| Original approved demand | `fct_hiring_plan.baseline_planned_start_date` | `mart_hiring_delivery_monthly.month_start` |
| Observed start and retention cohort | `fct_employment.actual_start_date` | Delivery `month_start` and source quality `start_cohort_month` |
| ATS approval and acceptance | `fct_requisition.approval_date` and `fct_offer.offer_response_date` | Delivery `month_start` for acceptance-based TTF |
| Application submission | `fct_application.application_date` | Funnel `cohort_month` |
| Operational snapshot and daily workload | `as_of_date` and historical `snapshot_date` | Seat snapshot, pipeline snapshot, daily workload |
| Future planning | `capacity_month`, `forecast_month` and the approved due date | Capacity scenario and forecast `forecast_month` |

## Build the report pages

| Dashboard section | Recommended source | Reporting detail |
| --- | --- | --- |
| Hiring attainment | `mart_hiring_delivery_monthly` | Divide observed starts by approved baseline starts. |
| Actual versus planned trend | `mart_hiring_delivery_monthly` | Plot monthly values and accumulate both series over the selected historical period. Future actual fields are blank. |
| Time to fill | `fct_offer`, `fct_application`, `fct_requisition` | Measure calendar days from actual ATS approval through valid offer acceptance. Use the acceptance date to group results. |
| Requisition aging | `mart_seat_snapshot` | Compare as-of age bands among seats actively recruiting. Use distinct requisition IDs for a parent requisition count. |
| July hiring risk | `mart_seat_snapshot` | Use `july_due_flag` for the population and `hiring_risk_flag` plus `primary_risk_reason` for the breakdown. |
| Pipeline coverage | `mart_seat_snapshot`, `mart_pipeline_snapshot` | Calculate coverage from eligible candidate and due-seat counts. Use candidate-level detail for current stage, stage age, and SLA. |
| Recruitment funnel | `mart_funnel_cohort_monthly` | Use `closed_as_of` and H1 application submission months for the baseline. Use `all_observed` for an ongoing cohort view. |
| Offer decline analysis | `fct_offer` | Restrict to declined responses. Use the offer-to-application lineage for cohort, source, and role analysis. |
| Source effectiveness | `mart_source_quality_monthly` | Attribute starts to the acquisition source of the successful application. Use the funnel mart for application-cohort conversion. |
| First 60-day attrition | `mart_source_quality_monthly`, `fct_employment` | Restrict the numerator and denominator to employees with 60 days of observation. Show the eligible sample size. |
| Recruiter workload trends | `mart_recruiter_daily_workload` | Aggregate active seats and points within each day before averaging daily values. |
| H2 hiring forecast | `mart_hiring_forecast_monthly` | Use one July allocation scenario and the August–December base plan. Keep scenario IDs visible in comparisons. |

Use detailed facts when a needed filter is absent from a mart’s grain. To provide TTF by role or location, build a Power Query table at the offer grain, joining offers to one application by `application_id` and each application to one requisition by `requisition_id`. Add the approval-to-response duration for successful or still-valid accepted offers. Use `AVERAGE` or `MEDIAN` over that single row per offer. Keep the joined table disconnected from aggregated marts and connect it to its conformed dimensions. Use the same offer detail for analyses requiring declined or rescinded outcomes.

A candidate can appear in several applications, and a seat can have several applications and historical owners. Aggregate stage history to an application before counting the funnel. Resolve ownership to the relevant date before crediting hires or counting active seats. When crossing grains in a custom query, validate row counts and distinct IDs before and after each join. Requisition counts can overlap across recruiters when they own different seats on the same requisition.

## Recalculate rates at report grain

Build DAX measures from summed numerators and denominators so business units, months, and sources receive their observed weights. `DIVIDE` returns blank when the denominator is zero. Use the historical record type for attainment and on-time rates. Keep the cohort scope fixed for funnel measures.

```dax
Historical Approved Plan =
    CALCULATE(
        SUM(mart_hiring_delivery_monthly[approved_planned_starts]),
        mart_hiring_delivery_monthly[record_type] = "historical_actual"
    )

Hiring Attainment =
    DIVIDE(
        SUM(mart_hiring_delivery_monthly[actual_starts]),
        [Historical Approved Plan]
    )

Hire On Time Rate =
    DIVIDE(
        SUM(mart_hiring_delivery_monthly[on_time_starts]),
        [Historical Approved Plan]
    )

Closed Offer Acceptance =
    CALCULATE(
        DIVIDE(
            SUM(mart_funnel_cohort_monthly[accepted_offers]),
            SUM(mart_funnel_cohort_monthly[decided_offers])
        ),
        mart_funnel_cohort_monthly[cohort_scope] = "closed_as_of"
    )

Early Attrition 60d =
    DIVIDE(
        SUM(mart_source_quality_monthly[early_exits_60d]),
        SUM(mart_source_quality_monthly[eligible_60d_starts])
    )
```

In a cumulative attainment chart, accumulate actual and approved counts separately, then divide. For July coverage, divide distinct eligible candidates by July-due seats. The July input guarantees one eligible application per candidate. For role, recruiter, or country breakdowns beyond a mart’s grain, use the relevant detailed fact with the same date and eligibility rules.
