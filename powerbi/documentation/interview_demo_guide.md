# Interview demonstration guide

About four minutes at a conversational pace. Open the report and use **Reset to baseline** before starting.

## Business problem and audience

“I built this project around a question a head of Talent Acquisition and their Finance partner might ask at the end of June. Are we delivering against the approved hiring plan, and where can we act before July starts slip? The data and scenarios are synthetic. I designed the report to bring historical performance and forward-looking decisions into one executive view.”

## Hiring attainment and time to fill

“From January through June, we recorded 168 employee starts against 200 approved starts. That’s 84% attainment, or 32 starts below plan. The cumulative lines show how the gap developed month by month. Time to fill averaged 38 calendar days against a 35-day target. This clock runs from requisition approval to a valid offer acceptance at the hiring-seat grain. I use actual start dates for delivery and preserve the separate acceptance event for recruiting efficiency.”

## July risk

“At the June 30 snapshot, 14 of 40 July commitments are at risk. There are 62 eligible late-stage candidates, averaging 1.55 per due seat versus a target of two. Sales and Customer Success have thinner coverage. Engineering averages two candidates per seat, yet two seats are at risk from stage delays. That suggests two different interventions. Build candidate supply where coverage is thin and unblock overdue stages where candidates are already present.”

## Funnel and offers

“This funnel follows the same closed application cohort from submission to offer decision. Of 1,600 applications, 640 were screened, 320 were interviewed, and 220 reached a decision. There were 180 acceptances, or 81.8% of decided offers against an 85% target. Overall application-to-acceptance conversion was 11.25%. I keep the decision separate from whether the hire ultimately starts so an accepted offer can remain visible even after a rescission.”

## Source effectiveness and retention

“Direct sourcing contributed 66 starts and referrals contributed 48. Early attrition was 8 out of 107 eligible starts, about 7.5%. The source table shows both the rate and the denominator. Referrals had one early exit among 32 eligible starts, while job boards had three among 23. Those are useful leads for investigation. I’d compare role and business-unit mix before drawing a conclusion about channel quality.”

## Recruiter capacity and planning

“At team level, 107 workload points on 120 effective points looks like 89.2% utilization. Individual workload tells a different story. Recruiter 1 carries 39 points against capacity of 20 while Recruiter 6 has spare capacity. The balanced allocation moves one compatible workload group and eliminates the 19 overload points. The constrained July estimate improves from 29 to 31 starts. The remaining gap of nine calls for stronger candidate supply and conversion alongside workload reallocation.”

## Technical implementation and leadership actions

“I used Power Query for typed CSV ingestion, TMDL for a dimensional model, explicit DAX for the metrics, and PBIR for the native page. Historical dates, the fixed snapshot and the forecasting period have independent roles. The same results can be checked against the source audit and executable DAX queries. I’d ask TA Delivery to protect the riskiest July seats, Finance to review the remaining forecast gap, and People to investigate early exits and offer-decline reasons.”
