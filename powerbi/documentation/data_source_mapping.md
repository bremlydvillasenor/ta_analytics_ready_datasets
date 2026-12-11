# Source mapping and grain

The source release contains ten dimensions, fourteen detailed facts, and nine marts under talent_analytics_synthetic_dataset/data. Its [data dictionary](../../talent_analytics_synthetic_dataset/documentation/data_dictionary.csv) defines types, allowed values, grains, keys and lineage. The [source profile](../validation/source_profile.csv) records row counts, null counts, distinct values, key columns, duplicate rows and observed date ranges for every CSV. The [join audit](../validation/source_audit/join_audit.csv) records nullable foreign keys, orphans, and join fanout.

| Model table | CSV and grain | Report use |
| --- | --- | --- |
| Reporting Calendar | dim_date by calendar day | Historical full-month selections, starts and cohort relationships |
| Forecast Calendar | dim_date by calendar day | Independent forecast date role |
| Business Unit | Current dim_business_unit row per stable unit ID | Conformed naming and slicer |
| Recruitment Source | dim_source by source | Source effectiveness and eligible cohort comparison |
| Recruiter | dim_recruiter by recruiter | Capacity and overload analysis |
| Hiring Delivery | mart_hiring_delivery_monthly by month and business unit | Approved plan, actual starts, on-time starts and cumulative gap |
| Offer Outcomes | fct_offer by offer, with unique application and requisition lookups | Valid accepted offer cycle and fulfillment measures |
| Seat Snapshot | mart_seat_snapshot by seat and as-of date | July commitments, risk reasons, seat states, requisition aging |
| Pipeline Snapshot | mart_pipeline_snapshot by application and as-of date | Distinct eligible late-stage candidates |
| Funnel Cohort | mart_funnel_cohort_monthly by submission month, unit, source and cohort scope | Closed-cohort distinct application counts and weighted conversion |
| Source Quality | mart_source_quality_monthly by start month, unit and source | Starts, mature 60-day cohort and early exits |
| Capacity Scenario | mart_recruiter_capacity_scenario by recruiter, month and scenario | Current and balanced workload, capacity utilization and individual overload |
| Hiring Forecast | mart_hiring_forecast_monthly by forecast month, unit and scenario | Pipeline, capacity, constrained starts and gaps |
| Planning Assumptions | fct_planning_assumption by forecast month and assumption | Metric targets with release date provenance |
| Funnel Stage | Five inline rows | Label and stage-order dimension for the funnel chart |
| Talent Measures | One inline row | Home table for reusable DAX measures |

Offer Outcomes uses application_id to retrieve submission date and source, then requisition_id to retrieve unit, approval date, role, and location. The offer count stays unchanged. Historical and planning data remain in separate marts. The CSV root is configured in pDataRoot.

The application and offer audit reconciles original candidate decisions, later rescissions and withdrawals, and HRIS starts. Ineligible or immature retention outcomes are excluded at the source. Recruiter capacity is keyed by recruiter and scenario so a unit selection cannot multiply shared capacity. Projected rows and future planned dates stay in the model as demand or estimates. Actual event timestamps passed cutoff checks.

Job family and location were omitted from the executive slicers because delivery, funnel, source and forecast marts have different coverage at those grains. The original Excel workbook and visual mockups referenced in the brief were absent from the workspace. The release's Excel mapping, planning assumptions and scenario calculations support the model.
