# Semantic model

The model is a set of dimensional stars with 21 relationships. Shared business-unit, source and recruiter dimensions filter the appropriate fact or mart through one-to-many, single-direction relationships. The stable business unit ID uses the current dimension row after removing expired versions in Power Query. Historical labels follow that current version. Measurements use a central measure table and ten subject-area folders.

## Date roles

| Role | Implementation |
| --- | --- |
| Approved planned start | Finance baseline due month in Hiring Delivery |
| Actual start | Employment start month in Hiring Delivery and Source Quality |
| Application submission | Active Funnel Cohort month and inactive Offer Outcomes alternate date |
| Requisition approval | Inactive Offer Outcomes calendar path, with the approval date used in acceptance-cycle durations |
| Offer acceptance | Active Offer Outcomes response date, with accepted-decision predicates where appropriate |
| Current target start | Inactive Seat Snapshot target date relationship to Forecast Calendar |
| Operational snapshot | Fixed Operational Snapshot Date measure and explicit as-of data predicates |
| Forecast | Independent Forecast Calendar active relationships with scenario, forecast and assumption tables |

Both date tables use the unique calendar date key, with the Time category and chronological month labels. Auto date/time is disabled. Historical months after the cutoff are hidden by the page filter, while July and H2 measures use separate fixed planning scopes. Cumulative values run over selected historical months and the date axis.

## Aggregation and interactions

Starts and baseline demand come from their own event dates. On-time starts use the original approved due date. Time to fill iterates valid accepted offers with approval-to-response date differences. It preserves the effect of underlying case mix and supports true median and average calculations. Requisition age counts roll distinct parent requisitions from active seats. July pipeline coverage uses distinct eligible candidate IDs across the filter context. Funnel stages come from one closed cohort scope, and historical offer fulfillment keeps the candidate's original response.

Attrition divides summed eligible early exits by summed mature cohorts. The source matrix flags groups with fewer than 20 eligible starts. July risk is distinct from forecast shortfall. The report shows underlying coverage and risk classifications alongside the projected supply.

Business unit filters historical results, risk, source quality and start forecasts. Team utilization, overload and spare capacity stay at recruiter-team scope. Historical filtering and operational scope are independent. The recruitment source slicer filters the funnel, acceptance, time to fill and retention metrics. Matrix and chart interactions prevent a data-point selection from silently changing unrelated KPI denominators.

## Scenario calculation

The upstream capacity release multiplies active pre-acceptance seats by role complexity, adjusts nominal recruiter capacity for productive availability, and applies each recruiter's capacity factor to seat WIP. Group-level Little's Law throughput applies expected time to fill, a 30-day normalized planning window and an illustrative offer-to-start yield. The business-unit forecast then takes the minimum of approved demand, candidate-pool supported starts and the summed start capacity. DAX preserves that grain and isolates one July allocation in each measure before summing. H2 uses balanced July and the August–December base forecast.

[Measure catalog](measure_catalog.csv) · [Visual catalog](visual_catalog.csv) · [Source mapping](data_source_mapping.md)
