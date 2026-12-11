# MASTER PROMPT
# Build a Production-Style Power BI Desktop Project (PBIP)
# Talent Acquisition Intelligence & Workforce Planning

## 1. Role and objective

Act as a Senior Power BI Developer, Talent Analytics Architect, Analytics Engineer, DAX Developer and Business Intelligence UX Designer.

Your task is to inspect my existing analytics-ready synthetic recruitment datasets and build a complete, functional, professional Power BI Desktop Project (PBIP).

The report will be used as a professional portfolio project during interviews for Talent Analytics Specialist, Recruitment Analytics Specialist, Reporting Analyst and Workforce Analytics roles.

The report must demonstrate:

- Talent Acquisition Analytics.
- Power BI dashboard development.
- Semantic and dimensional data modeling.
- Advanced DAX measures.
- Recruitment performance monitoring.
- Proactive hiring risk identification.
- Workforce planning and forecasting.
- Recruiter capacity analysis.
- Data governance and metric consistency.
- Business-oriented data storytelling.
- Maintainable, source-controlled BI development.

The primary deliverable must be an actual Power BI Desktop Project that can be opened, refreshed, explored and edited in Power BI Desktop.

Do not deliver only a design specification, screenshot, HTML dashboard, Python visualization, example DAX measures or instructions for manually creating the entire report.

Execute the implementation in the current working repository.

---

## 2. Existing repository and source materials

My synthetic data repository is:

C:\Users\breml\Documents\ta_analytics_ready_datasets\talent_analytics_synthetic_dataset\data

Use the locally available repository and CSV files as the primary source.

Inspect the repository recursively before writing the Power BI project.

Look for:

- Dimension tables prefixed with `dim_`.
- Fact tables prefixed with `fct_`.
- Analytics-ready data marts prefixed with `mart_`.
- README files.
- Data dictionaries.
- Metric definitions.
- Relationship documentation.
- Data generation scripts.
- Validation and reconciliation reports.
- Existing PBIP projects or templates.
- Existing Power BI dashboard mockups.
- Capacity_to_Hire_Model.xlsx, if available.

If available, use these reference files:

- talent_acquisition_dashboard_mockup.png
- talent_acquisition_dashboard_mockup.html
- Capacity_to_Hire_Model.xlsx

The visual mockup is the design reference.

The Excel workbook is the reference for recruiter capacity, workload allocation and scenario calculations.

The actual validated CSV files are the source of truth for report values.

Do not assume that the proposed dataset architecture exactly matches the implemented repository.

If file names, column names or table grains differ, inspect the real files and create an appropriate mapping.

Do not silently invent missing fields or hardcode expected results into visuals.

---

## 3. Technical implementation requirements

Use the following Power BI development formats:

- PBIP — Power BI Desktop Project.
- PBIR — Power BI Enhanced Report Format.
- TMDL — Tabular Model Definition Language.
- Power Query M — CSV ingestion and lightweight transformations.
- DAX — Semantic calculations and analytical measures.

Use Microsoft's documented schemas and supported file structures.

Official technical references:

- https://learn.microsoft.com/power-bi/developer/projects/projects-overview
- https://learn.microsoft.com/power-bi/developer/projects/projects-report
- https://learn.microsoft.com/power-bi/developer/projects/projects-dataset
- https://learn.microsoft.com/power-bi/developer/embedded/projects-enhanced-report-format
- https://learn.microsoft.com/power-bi/transform-model/desktop-tmdl-view

### Preferred implementation strategy

1. Inspect the local environment and available Power BI development tools.
2. Identify whether a valid PBIP starter project is already available.
3. Use an existing valid PBIP/PBIR/TMDL project as the structural template whenever possible.
4. Inspect actual schema versions before generating or modifying project files.
5. Generate the semantic model using TMDL.
6. Generate the report page and native visual definitions using PBIR.
7. Validate all report JSON against the appropriate Microsoft schemas.
8. Validate semantic model metadata and measure references.
9. Test opening and refreshing the project in Power BI Desktop if available.

If a Power BI Modeling MCP server is configured, use it where appropriate for semantic model inspection, measure creation, relationship management and validation.

Do not assume that a semantic modeling tool can also create report visuals.

Use PBIR or another supported report-authoring approach for visual definitions.

Do not invent unsupported visual configuration properties.

Do not modify undocumented binary Power BI files.

If a blank PBIP starter project is required for reliable implementation, document the exact requirement and complete all implementation work that can be performed without it.

---

## 4. Required deliverable structure

Create the Power BI project in a dedicated folder without disrupting the existing dataset repository.

Use the following illustrative structure:

    powerbi/
      Talent Acquisition Intelligence.pbip

      Talent Acquisition Intelligence.Report/
        definition.pbir
        definition/
          version.json
          report.json
          pages/
            pages.json
            executive_overview/
              page.json
              visuals/
                visual_01/
                  visual.json
                visual_02/
                  visual.json

      Talent Acquisition Intelligence.SemanticModel/
        definition.pbism
        definition/
          database.tmdl
          model.tmdl
          relationships.tmdl
          expressions.tmdl
          tables/
          cultures/

      documentation/
        README.md
        implementation_notes.md
        data_source_mapping.md
        semantic_model_documentation.md
        measure_catalog.csv
        visual_catalog.csv
        validation_report.md
        interview_demo_guide.md

      validation/
        data_reconciliation.csv
        schema_validation_report.json
        measure_validation_queries.dax

      scripts/
        validate_sources.py
        validate_project.py

      .gitignore

This is an illustrative structure, not a requirement to create files unsupported by the applicable Power BI schema.

Use the actual valid PBIP structure and schema versions supported by the installed or targeted Power BI Desktop version.

Ensure the report references the local semantic model through a valid project-relative model reference.

Do not commit machine-specific settings, credentials, local model caches or temporary files.

---

## 5. Data scope and operational snapshot

Use the following fixed business dates:

- Requisition horizon: January 1, 2025 to December 31, 2026.
- Operational snapshot date: June 30, 2026.
- Default historical reporting period: January 1 to June 30, 2026.
- Upcoming hiring period: July 1 to July 31, 2026.
- H2 planning horizon: July to December 2026.
- Normalized capacity planning horizon: 30 calendar days.

Actual recruitment and employment events must not occur after June 30, 2026.

Future records must represent planned demand, projected requisitions, hiring commitments or forecast assumptions.

Do not use TODAY() or NOW() as the operational snapshot date.

Use a controlled snapshot date measure or configuration parameter.

All risk, aging, pipeline and attrition eligibility calculations must respect the fixed cutoff.

Changing the historical reporting period must not silently change the operational snapshot date.

Clearly distinguish:

- Historical reporting period.
- Operational snapshot date.
- Forecast period.
- Forecast scenario.

---

## 6. Phase 1 — Inspect and validate source datasets

Before creating the Power BI model, perform a structured source audit.

For every CSV file, inspect:

- File path.
- Row count.
- Column names.
- Data types.
- Table grain.
- Primary key.
- Foreign keys.
- Null values.
- Duplicate records.
- Allowed status values.
- Date ranges.
- Actual versus forecast records.

Identify potential issues involving:

- Orphan records.
- Many-to-many relationships.
- Inconsistent business-unit identifiers.
- Duplicate applications or employees.
- Multi-position requisitions.
- Repeated requisition-level metrics.
- Future actual events.
- Rescinded accepted offers.
- Incomplete 60-day attrition cohorts.
- Overlapping recruiter assignments.
- Duplicate forecast scenarios.
- Incorrect aggregation of pre-calculated ratios.

Create a source mapping document describing which available tables and columns support each dashboard requirement.

If reconciliation issues exist, identify the root cause and document it.

Do not modify the original synthetic datasets without explicit authorization.

Do not create misleading dashboard values to compensate for source defects.

---

## 7. Phase 2 — Semantic model architecture

Build a maintainable semantic model using dimensional modeling principles.

### Expected dimensions

Use these dimensions when available:

- dim_date
- dim_business_unit
- dim_role
- dim_location
- dim_recruiter
- dim_source
- dim_candidate
- dim_stage
- dim_workload_group
- dim_recruiter_skill

### Expected detailed facts

Inspect and use relevant tables from:

- fct_hiring_plan
- fct_requisition
- fct_hiring_seat
- fct_seat_status_event
- fct_application
- fct_application_stage_event
- fct_interview
- fct_offer
- fct_employment
- fct_recruiter_assignment
- fct_recruiter_capacity
- fct_scenario_allocation
- fct_planning_assumption
- fct_future_forecast_input

### Expected analytics-ready marts

Prioritize the following marts where they support the required analytical grain:

| Data mart | Business purpose |
|---|---|
| mart_hiring_delivery_monthly | Hiring plan, actual starts and attainment |
| mart_seat_snapshot | Hiring risk and requisition aging |
| mart_pipeline_snapshot | Candidate pipeline and stage aging |
| mart_funnel_cohort_monthly | Recruitment funnel conversion |
| mart_source_quality_monthly | Source contribution and early retention |
| mart_recruiter_daily_workload | Historical recruiter workload |
| mart_capacity_workload_group | Point-based capacity model inputs |
| mart_recruiter_capacity_scenario | Recruiter utilization and allocation scenarios |
| mart_hiring_forecast_monthly | Capacity and pipeline-constrained forecasts |

These names are expected references. Confirm their actual presence and schemas before implementation.

Do not import every table simply because it exists.

Select the tables required for the report and its supporting measures.

### Modeling standards

- Use one-to-many relationships where appropriate.
- Prefer single-direction filtering from dimensions to facts.
- Avoid unnecessary bidirectional relationships.
- Avoid ambiguous filter paths.
- Avoid direct many-to-many fact relationships.
- Do not connect detailed facts directly to their aggregated marts without a defensible modeling requirement.
- Preserve the distinction between requisitions, hiring seats, candidates, applications, offers and employment records.
- Hide technical identifiers from report users where appropriate.
- Use user-friendly display names.
- Add model and column descriptions.
- Use consistent data types and format strings.
- Disable automatic date/time tables if using a dedicated calendar dimension.
- Mark the appropriate calendar table as a date table.
- Sort month names and year-month labels chronologically.

Use separate date roles or appropriately defined inactive relationships for:

- Requisition approval date.
- Application submission date.
- Offer acceptance date.
- Actual employee start date.
- Planned employee start date.
- Operational snapshot date.
- Forecast month.

Where a visual requires a dimension that is unavailable at the mart's grain, either use a suitable detailed fact or explicitly exclude that visual from the slicer's interaction.

Never give the appearance that a filter is affecting a metric when it is not.

### Power Query requirements

Use analytics-ready CSV files with minimal additional transformation.

Power Query should primarily handle:

- CSV ingestion.
- Header promotion.
- Explicit column typing.
- Null normalization.
- Supported semantic-model preparation.

Create a reusable text parameter named `pDataRoot` for the dataset directory.

Do not repeat machine-specific absolute paths across every table partition.

Document how the user can update the dataset root after cloning the repository.

Preserve the upstream analytics engineering logic rather than rebuilding every transformation inside Power Query.

Use Import mode unless a justified alternative is necessary.

---

## 8. Phase 3 — DAX measure development

Create explicit, reusable DAX measures.

Organize measures into logical display folders:

- 01 Hiring Delivery
- 02 Hiring Efficiency
- 03 Pipeline and Risk
- 04 Recruitment Funnel
- 05 Offer Effectiveness
- 06 Source and Quality
- 07 Recruiter Capacity
- 08 Workforce Forecast
- 09 Targets and Variance
- 10 Executive Insights

Create foundational count and aggregation measures first, then build derived measures.

Use DIVIDE for ratios.

Return BLANK when a rate denominator is zero or a historical actual is unavailable.

Do not use calculated columns when a measure is more appropriate.

Use explicit calculation logic rather than relying on visual-level implicit aggregation.

### Required hiring delivery measures

- Approved Planned Starts
- Actual Starts
- Hiring Attainment %
- Hiring Variance
- Hiring Shortfall
- Cumulative Planned Starts
- Cumulative Actual Starts
- Cumulative Hiring Variance
- Hire on Time %
- Open Hiring Seats
- Filled Hiring Seats
- Cancelled Hiring Seats
- On Hold Hiring Seats

Business logic:

Hiring attainment = Actual employee starts / Approved planned starts.

Hiring variance = Actual employee starts - Approved planned starts.

Use Finance-approved baseline planned start dates for demand and actual employee start dates for delivery.

Do not treat accepted offers as actual employee starts.

### Required hiring efficiency measures

- Average Time to Fill
- Median Time to Fill
- Time to Fill Target
- Time to Fill Variance
- Average Requisition Age
- Requisitions Over 30 Days
- Requisitions Over 45 Days
- Requisitions Over 60 Days
- Aging Seat Count

Time to fill is measured from requisition approval to valid offer acceptance at the appropriate hiring-seat level.

Avoid averaging repeated requisition-level time-to-fill fields.

Exclude invalid or rescinded fulfillment outcomes from the primary valid acceptance-cycle measure according to the documented business definition.

For aggregated data, calculate weighted averages using the underlying eligible counts or duration totals. Do not average monthly averages.

### Required pipeline and risk measures

- Upcoming Hiring Demand
- Eligible Late-Stage Candidates
- Pipeline Coverage Ratio
- Pipeline Coverage Target
- At Risk Hiring Seats
- Hiring Risk %
- Thin Pipeline Seats
- Stage Delay Risk Seats
- Pipeline Expected Starts
- Pipeline Forecast Shortfall

Pipeline coverage = Distinct eligible late-stage candidates / Upcoming hiring seats.

Hiring risk % = At-risk seats / Upcoming hiring seats.

Use the risk classifications and snapshot definitions from the validated datasets.

For the baseline, risk is associated with insufficient seat-level coverage or recruitment stage delays threatening committed start dates.

Do not sum candidate counts across overlapping eligibility populations.

### Required recruitment funnel measures

- Total Applications
- Screened Applications
- Interviewed Applications
- Decided Offers
- Accepted Offers
- Declined Offers
- Application to Screen %
- Screen to Interview %
- Interview to Decided Offer %
- Application to Acceptance %

Use a consistent application cohort.

For the executive baseline, use the closed-as-of application cohort submitted during January through June 2026.

Do not combine closed_as_of and all_observed cohort scopes.

Ensure every funnel stage represents a distinct application count.

### Required offer effectiveness measures

- Offer Acceptance %
- Offer Acceptance Target
- Offer Acceptance Variance
- Offer Decline %
- Offer to Start Yield %
- Rescinded Offers
- Pending Starts

Offer acceptance = Accepted offers / Decided offers.

Decided offers include accepted and declined offers.

Exclude pending and employer-withdrawn offers.

Keep the original candidate acceptance decision separate from eventual employment fulfillment.

### Required source and hiring quality measures

- Starts by Source
- Source Contribution %
- Eligible 60 Day Starts
- Early Exits Within 60 Days
- First 60 Day Attrition %
- First 60 Day Retention %
- Early Attrition Target
- Early Attrition Variance
- Eligible Cohort Size
- Small Cohort Warning

First 60-day attrition = Early exits within 60 days / Eligible starts with a complete 60-day observation window.

Eligibility must be evaluated against June 30, 2026.

Exclude immature cohorts from both numerator and denominator.

Calculate company-wide and business-unit attrition rates using aggregated counts rather than averages of source-level percentages.

Treat early retention as a proxy for hiring quality, not a complete quality-of-hire measure.

### Required recruiter capacity measures

- Active Work in Progress Seats
- Assigned Workload Points
- Nominal Capacity Points
- Effective Capacity Points
- Capacity Utilization %
- Individual Overload Points
- Team Overload Points
- Spare Capacity Points
- Overloaded Recruiter Count
- Current Allocation Utilization
- Balanced Allocation Utilization
- Current Allocation Overload
- Balanced Allocation Overload

Assigned workload points = Active pre-acceptance seats × Role complexity points.

Effective capacity = Nominal capacity × Productive availability.

Team utilization = Total workload points / Total effective capacity.

Team overload must be calculated by summing individual recruiter overload, not only by comparing team-level totals.

Do not count the same recruiter's capacity once for every assigned business unit.

### Required forecast measures

- Pipeline Based Forecast
- Capacity Based Start Estimate
- Current Allocation Forecast
- Balanced Allocation Forecast
- Forecast Improvement
- Current Forecast Attainment %
- Balanced Forecast Attainment %
- Remaining Forecast Gap
- H2 Planned Hiring Demand
- H2 Forecast Starts
- H2 Forecast Gap

Use the validated capacity scenario and hiring forecast marts when available.

Maintain the original Excel model assumptions:

- Role complexity workload points.
- Effective recruiter capacity.
- Expected time to fill.
- Normalized 30-day planning horizon.
- Little's Law throughput logic.
- Offer-to-start yield.
- Pipeline start probability.

Little's Law calculations must convert workload points into effective hiring-seat WIP before calculating throughput.

Do not divide workload points directly by time to fill.

The constrained forecast must be calculated at business-unit level before aggregation.

Do not sum mutually exclusive forecast scenarios.

Clearly label the output as a planning estimate rather than a validated prediction of exact employee start dates.

### Targets and variance measures

Create reusable measures for:

- Hiring attainment target: 100%.
- Time to fill target: 35 days.
- Pipeline coverage target: 2.0x.
- Offer acceptance target: 85%.
- First 60-day attrition target: 5%.

Source the targets from the planning assumptions table when available.

Store targets separately from actual performance measures.

---

## 9. Phase 4 — Build the executive report page

Create exactly one primary visible report page:

**Talent Acquisition Executive Overview**

The report must be suitable for screen sharing during a hiring manager interview.

### Design objectives

- Professional enterprise BI appearance.
- Clear visual hierarchy.
- Business-focused information architecture.
- Strong alignment and consistent spacing.
- Concise visual titles.
- Readable typography.
- Limited visual clutter.
- Consistent metric formatting.
- Native, editable Power BI visuals.

Do not use a static dashboard image as the report page.

Do not use an HTML rendering as a substitute for native interactive visuals.

### Canvas

Use a custom 16:9 canvas, preferably 1920 × 1080 pixels.

Apply consistent outer margins of approximately 24 pixels.

Use a consistent grid, alignment and visual spacing system.

### Theme

Use the following proposed palette:

| Purpose | Hex code |
|---|---|
| Header and primary typography | #173B50 |
| Primary chart series | #197D8C |
| Secondary chart series | #94A3B8 |
| Positive performance | #16847B |
| Warning | #D19A45 |
| Negative performance | #C45449 |
| Canvas background | #F1F5F9 |
| Visual background | #FFFFFF |
| Primary text | #1E293B |
| Secondary text | #64748B |
| Borders and gridlines | #E2E8F0 |

Use Segoe UI or another supported enterprise-friendly font.

Use color primarily to communicate business performance.

Do not rely on red and green alone to communicate status; include labels, values or indicators.

Create or import a supported report theme.

---

## 10. Executive page layout specification

Organize the canvas into the following sections.

### Section A — Header

Approximate canvas position:

- X: 24
- Y: 24
- Width: 1872
- Height: 70

Title:

Talent Acquisition Performance & Hiring Risk

Subtitle:

Hiring delivery | Forward-looking risk | Funnel health | Early retention

Include:

- Synthetic portfolio data label.
- Operational snapshot date: June 30, 2026.
- Historical reporting period.
- July forecast period.

### Section B — Slicers

Approximate position:

- Y: 106
- Height: 55

Create compact slicers for:

- Historical reporting period.
- Business unit.
- Job family, if supported by the selected fact and mart grains.

Optional:

- Location, if consistently supported.

Add a reset filters bookmark or equivalent supported interaction if possible.

Default selections:

- January–June 2026.
- All business units.
- All applicable job families.
- Balanced forecast as the headline planning scenario, where appropriate.

Keep the July forecast horizon fixed independently of the historical reporting period.

Do not allow historical date filtering to remove the July forecast unintentionally.

### Section C — Executive KPI cards

Approximate position:

- Y: 176
- Height: 125

Create six equally sized KPI cards across the canvas.

| Card | Primary measure | Secondary information |
|---|---|---|
| Hiring Attainment | Hiring Attainment % | Actual vs. planned starts and variance |
| Average Time to Fill | Average Time to Fill | Target and days above target |
| Upcoming Hiring Risk | At Risk Hiring Seats | At-risk percentage and upcoming demand |
| Pipeline Coverage | Pipeline Coverage Ratio | Eligible candidates and coverage target |
| Offer Acceptance | Offer Acceptance % | Target and percentage-point variance |
| First 60-Day Attrition | First 60 Day Attrition % | Eligible cohort, exits and target |

Use conditional formatting to indicate performance against target.

For attrition and time to fill, lower values are favorable.

For attainment, pipeline coverage and offer acceptance, higher values are generally favorable.

Use correct units:

- Percentage.
- Percentage points.
- Calendar days.
- Candidate counts.
- Coverage multiple, such as 1.55x.

### Section D — Hiring delivery trend

Approximate position:

- X: 24
- Y: 316
- Width: 925
- Height: 240

Create a line chart with:

- Cumulative approved planned starts.
- Cumulative actual starts.
- Year-month on the horizontal axis.

Use slate for the approved plan and teal for actual starts.

Show the growing hiring delivery gap.

Add tooltips for:

- Monthly planned starts.
- Monthly actual starts.
- Cumulative plan.
- Cumulative actual.
- Hiring attainment.
- Hiring variance.

Use a dynamic subtitle or supporting measure describing the hiring gap.

### Section E — Upcoming hiring risk

Approximate position:

- X: 965
- Y: 316
- Width: 931
- Height: 240

Create a business-unit risk matrix using:

- Business unit.
- Upcoming hiring demand.
- Late-stage candidates.
- Pipeline coverage.
- At-risk seats.
- Primary risk reason.

Include total values.

Apply conditional formatting to:

- Coverage below target.
- At-risk seat counts.
- Risk percentage.

Add compact summary indicators for:

- July demand.
- At-risk seats.
- Pipeline-based expected starts.

Make it easy to distinguish thin candidate pipelines from recruitment-stage delays.

### Section F — Recruitment funnel and conversion

Approximate position:

- X: 24
- Y: 572
- Width: 925
- Height: 265

Create a horizontal bar chart, native funnel or equivalent supported visual.

Show the following ordered stages:

1. Applications.
2. Screened.
3. Interviewed.
4. Decided offers.
5. Accepted offers.

Display distinct application counts.

Display conversion rates between stages through labels, adjacent measures or tooltips.

If necessary, create a disconnected funnel stage table and a SWITCH-based measure.

Use explicit stage ordering.

Highlight overall application-to-acceptance conversion and below-target offer acceptance.

### Section G — Source effectiveness and early retention

Approximate position:

- X: 965
- Y: 572
- Width: 931
- Height: 265

Create an executive-friendly table or matrix.

Include:

- Recruitment source.
- Actual employee starts.
- Source contribution percentage.
- Eligible 60-day starts.
- Early exits.
- First 60-day attrition rate.

Use data bars for hiring contribution if supported.

Use conditional formatting for early attrition against the agreed target.

Include cohort sizes.

Highlight employee referrals as a potential area for further investigation and job boards as a higher observed early-attrition source, when supported by the actual data.

Do not make causal claims.

### Section H — Capacity-to-hire summary

Approximate position:

- X: 24
- Y: 853
- Width: 1872
- Height: 100

Create a compact workforce planning strip with:

- Total team utilization.
- Current individual overload points.
- Balanced individual overload points.
- Current allocation forecast.
- Balanced allocation forecast.
- Remaining hiring gap.

Use the same scenario definitions as the Excel Capacity-to-Hire model.

Show the operational benefit of redistributing existing workload.

Use supporting tooltips to expose recruiter-level capacity and scenario comparisons where feasible.

Do not create a second full recruiter operations page unless explicitly requested.

The Excel workbook remains the detailed capacity-planning application.

### Section I — Leadership recommendations

Approximate position:

- X: 24
- Y: 969
- Width: 1872
- Height: 87

Create a compact leadership action strip.

Structure recommendations around three business stakeholders:

TA Delivery:

Prioritize business units with insufficient pipeline coverage or material hiring risk.

Finance:

Review the expected hiring shortfall and align on realistic mitigation plans.

People:

Investigate early attrition patterns and candidate offer decline reasons.

Use dynamic text measures where reliably supported.

If dynamic recommendations cannot be implemented reliably, use clearly labeled baseline recommendations and indicate that they are specific to the default reporting view.

Do not allow static recommendations to appear to describe changing filtered results.

---

## 11. Interactivity requirements

Configure meaningful report interactions.

- Business-unit selections should filter compatible performance, pipeline, source and forecast visuals.
- Historical reporting period should filter historical actuals and historical cohort metrics.
- July snapshot and forecast metrics should remain anchored to the fixed operational cutoff.
- Capacity scenario calculations should compare equivalent demand and pipeline populations.
- Source selections should affect relevant source and recruitment metrics only.
- Cross-highlighting must not unintentionally redefine KPI denominators.
- Reset filters must return the page to its intended baseline.

Use tooltips to explain:

- Metric definitions.
- Numerators and denominators.
- Data date basis.
- Snapshot date.
- Target values.
- Forecast assumptions.
- Small-cohort limitations.

Create an optional hidden tooltip page only if supported and beneficial.

Keep the primary report to one visible executive page.

---

## 12. Mandatory reconciliation targets

Use the following values as expected portfolio baseline results.

These are validation targets, not values to hardcode into report visuals.

### Historical reporting period: January–June 2026

| Metric | Expected |
|---|---:|
| Approved planned starts | 200 |
| Actual employee starts | 168 |
| Hiring attainment | 84% |
| Hiring variance | -32 |
| Average time to fill | 38 days |
| Applications in closed cohort | 1,600 |
| Screened applications | 640 |
| Interviewed applications | 320 |
| Decided offers | 220 |
| Accepted offers | 180 |
| Declined offers | 40 |
| Offer acceptance | 81.8182% |
| Overall application conversion | 11.25% |
| Eligible 60-day starts | 107 |
| Early exits | 8 |
| First 60-day attrition | 7.4766% |

### Cumulative hiring delivery

| Month | Planned | Actual |
|---|---:|---:|
| January | 25 | 24 |
| February | 55 | 51 |
| March | 85 | 78 |
| April | 120 | 107 |
| May | 160 | 139 |
| June | 200 | 168 |

### July operational outlook

| Business unit | Due seats | Candidates | Coverage | At risk |
|---|---:|---:|---:|---:|
| Sales | 16 | 20 | 1.25 | 8 |
| Customer Success | 10 | 14 | 1.40 | 4 |
| Engineering | 8 | 16 | 2.00 | 2 |
| Operations | 6 | 12 | 2.00 | 0 |
| Total | 40 | 62 | 1.55 | 14 |

Expected pipeline-based forecast: 31 starts.

Expected hiring risk rate: 35%.

### Source effectiveness

| Source | Starts | Eligible | Early exits |
|---|---:|---:|---:|
| Direct sourcing | 66 | 40 | 3 |
| Employee referral | 48 | 32 | 1 |
| Job boards | 36 | 23 | 3 |
| Agency | 18 | 12 | 1 |
| Total | 168 | 107 | 8 |

### Capacity-to-hire scenario

| Metric | Expected |
|---|---:|
| Recruiters | 6 |
| Active pre-acceptance WIP seats | 70 |
| Assigned workload points | 107 |
| Effective capacity points | 120 |
| Team utilization | 89.1667% |
| Current overload points | 19 |
| Balanced overload points | 0 |
| Current constrained forecast | 29 |
| Balanced constrained forecast | 31 |
| Forecast improvement | 2 |
| Remaining balanced forecast gap | 9 |

### Recruiter workload distribution

| Recruiter | Current points | Balanced points |
|---|---:|---:|
| Recruiter 1 | 39 | 19.5 |
| Recruiter 2 | 18 | 18 |
| Recruiter 3 | 20 | 20 |
| Recruiter 4 | 20 | 20 |
| Recruiter 5 | 10 | 10 |
| Recruiter 6 | 0 | 19.5 |

Each recruiter has an effective capacity of 20 points in the baseline.

### Forecast by business unit

| Business unit | Demand | Current forecast | Balanced forecast |
|---|---:|---:|---:|
| Sales | 16 | 8 | 10 |
| Customer Success | 10 | 7 | 7 |
| Engineering | 8 | 8 | 8 |
| Operations | 6 | 6 | 6 |
| Total | 40 | 29 | 31 |

If actual dataset values differ from these expected results:

1. Calculate the observed values independently.
2. Investigate whether the discrepancy comes from data, metric definitions, filtering or model relationships.
3. Correct report implementation errors.
4. Document source-data discrepancies.
5. Keep report visuals grounded in the validated actual dataset.
6. Do not modify or fabricate records to force reconciliation.

---

## 13. Phase 5 — Report validation and quality assurance

Perform validation at four levels.

### Level 1 — Source data validation

Use Python, DuckDB, SQL or an equivalent tool to independently calculate the required metrics.

Compare expected and observed values.

Validate date boundaries and joins.

### Level 2 — Semantic model validation

Verify:

- TMDL structure.
- Table and column existence.
- Relationship references.
- Relationship cardinality.
- Column data types.
- Measure dependencies.
- DAX syntax and evaluation, where a compatible engine is available.
- Correct filter context.
- Correct ratio aggregation.
- Scenario isolation.
- Snapshot-date integrity.

Generate executable DAX queries for baseline reconciliation.

When possible, execute them against the actual Power BI semantic model rather than relying only on Python-calculated equivalents.

### Level 3 — PBIR and report definition validation

Verify:

- Valid JSON syntax.
- Correct PBIR schema versions.
- Supported visual types.
- Valid visual properties.
- Valid field and measure bindings.
- Unique visual and page identifiers.
- Valid report-to-semantic-model references.
- Valid filter definitions.
- Valid sorting.
- Correct visual placement.
- No overlapping visuals.
- No visuals outside the canvas.
- No missing visual resources.

Ensure page order and visual order metadata are consistent.

### Level 4 — Power BI Desktop acceptance testing

If Power BI Desktop is accessible:

1. Open the PBIP project.
2. Confirm that the project loads successfully.
3. Configure the dataset-root parameter.
4. Refresh the semantic model.
5. Verify that all visuals render.
6. Compare dashboard values to the reconciliation targets.
7. Test slicers and cross-filtering.
8. Test the fixed operational snapshot.
9. Confirm the July forecast is not affected incorrectly by the historical date filter.
10. Test reset filters.
11. Inspect visual formatting and readability.
12. Save the project and confirm it can be reopened.

Capture a screenshot of the completed report when possible.

If Power BI Desktop or a compatible DAX execution engine is unavailable, explicitly classify the relevant tests as not executed.

Do not claim that the project opens, refreshes or renders successfully unless this has actually been tested.

Schema validation alone does not establish successful Power BI Desktop execution.

---

## 14. Phase 6 — Documentation

Generate professional documentation suitable for a GitHub portfolio.

### README.md

Include:

- Project overview.
- Business problem.
- Intended audience.
- Dashboard screenshot, if captured.
- Key business questions.
- Source architecture.
- Power BI project structure.
- Semantic model overview.
- Technologies used.
- Instructions for opening the PBIP project.
- Instructions for setting the dataset-root parameter.
- Instructions for refreshing the report.
- Data snapshot date.
- Data and forecast limitations.
- Connection to the Excel Capacity-to-Hire model.

### measure_catalog.csv

Include:

- Measure name.
- Display folder.
- DAX expression.
- Business definition.
- Numerator.
- Denominator.
- Source table.
- Reporting date basis.
- Format string.
- Target.
- Known limitations.

### visual_catalog.csv

Include:

- Visual identifier.
- Page name.
- Visual title.
- Visual type.
- Measures.
- Dimensions.
- Filters.
- Sort order.
- Visual position.
- Business question.
- Expected baseline value.

### semantic_model_documentation.md

Explain:

- Table grains.
- Relationships.
- Date roles.
- Conformed dimensions.
- Fact and mart selection.
- Avoidance of double counting.
- Filter propagation.
- Scenario separation.
- Metric calculation architecture.

### validation_report.md

Include:

- Source-data validation results.
- Reconciliation results.
- Semantic-model validation results.
- PBIR schema validation results.
- Power BI Desktop acceptance-testing results.
- Unexecuted tests.
- Known issues.
- Remediation steps.

Clearly distinguish passed, failed and not-executed tests.

---

## 15. Interview demonstration guide

Create interview_demo_guide.md with a natural spoken presentation script lasting approximately three to five minutes.

Organize the script into:

1. Business problem and intended audience.
2. Hiring attainment and workforce demand.
3. Time to fill and recruitment efficiency.
4. Proactive hiring risk.
5. Funnel conversion and offer acceptance.
6. Source effectiveness and early retention.
7. Recruiter capacity and scenario planning.
8. Technical implementation and governance.
9. Recommended leadership actions.

Emphasize the following business stories:

- Hiring delivery is falling behind the approved plan.
- Sales and Customer Success have insufficient candidate coverage.
- Engineering has stage delays despite adequate overall candidate coverage.
- Offer acceptance is below target.
- Source contribution must be considered alongside early retention.
- Team-level recruiter utilization hides individual workload overload.
- Workload redistribution improves the forecast from 29 to 31 starts.
- The remaining hiring gap requires improvements in candidate supply.

Use observed data values if they differ from the expected portfolio baseline.

Avoid presenting synthetic scenarios as actual achievements from a previous employer.

---

## 16. Development execution sequence

Execute the work in the following order:

Phase 1 — Repository inspection and source validation.

Phase 2 — Table selection and semantic model design.

Phase 3 — Power Query and TMDL implementation.

Phase 4 — DAX measure implementation.

Phase 5 — PBIR report page and native visual creation.

Phase 6 — Interactivity and conditional formatting.

Phase 7 — Data, semantic model and report validation.

Phase 8 — Power BI Desktop acceptance testing, if available.

Phase 9 — Portfolio documentation.

Work iteratively.

Validate the semantic model before completing the entire report.

Validate report schema and visual bindings as each visual group is created.

Correct implementation errors rather than merely listing them.

Preserve existing repository content and source datasets.

Avoid destructive Git operations.

Do not publish the project to an external service or push repository changes without explicit authorization.

---

## 17. Definition of done

The project is considered fully complete only when:

- A valid PBIP entry file exists.
- A valid local semantic model exists.
- The semantic model imports the intended CSV datasets.
- Required relationships and DAX measures are implemented.
- One professional executive report page exists.
- All required visuals use actual model fields and measures.
- No performance figures are hardcoded into analytical visuals.
- Historical actuals remain separate from forecasts.
- Snapshot calculations respect June 30, 2026.
- Capacity scenarios align with the Excel model.
- Baseline metrics reconcile or documented source discrepancies are identified.
- PBIR schema validation passes.
- Power BI Desktop opens and refreshes the project successfully.
- Required visuals render and respond correctly to filters.
- Documentation explains how to reproduce and maintain the project.

If runtime acceptance testing cannot be performed, deliver the generated project and describe its status as implemented but awaiting Desktop validation.

---

## 18. Final response requirements

After completing the implementation, provide:

1. The path to the generated PBIP file.
2. A summary of the implemented report page.
3. The number of imported tables and relationships.
4. The number of explicit DAX measures.
5. The number of report visuals.
6. Expected versus observed metric reconciliation.
7. Validation results.
8. Any source-data or implementation limitations.
9. Instructions for opening and refreshing the report in Power BI Desktop.
10. The location of the interview demonstration guide.

Do not respond with only a proposed plan.

Begin by inspecting the repository, then implement the actual Power BI project.

The final result should be suitable for a professional Talent Analytics portfolio and demonstrate my ability to turn governed analytics-ready recruitment data into a reliable business intelligence product.