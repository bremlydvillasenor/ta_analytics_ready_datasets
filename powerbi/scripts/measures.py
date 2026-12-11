"""DAX definitions and their portfolio catalog metadata."""
from build_model import COLUMNS, HISTORY, MEASURES, MODEL, description, field, quote, tag, write

FOLDERS = [
    'Hiring Delivery', 'Hiring Efficiency', 'Pipeline and Risk', 'Recruitment Funnel',
    'Offer Effectiveness', 'Source and Quality', 'Recruiter Capacity', 'Workforce Forecast',
    'Targets and Variance', 'Executive Insights',
]
COUNT = '#,0'
PERCENT = '0.0%'
POINTS = '#,0.0'
DAYS = '0.0 "days"'
COVERAGE = '0.00"x"'
SNAPSHOT = '[Operational Snapshot Date]'
JULY = '[July Forecast Month]'
CATALOG = []


def add(name, folder, dax, definition, source, basis, fmt=COUNT, *,
        numerator='', denominator='', target='', limitations=''):
    CATALOG.append(dict(
        measure_name=name, display_folder=f'{folder:02d} {FOLDERS[folder - 1]}', dax_expression=dax,
        business_definition=definition, numerator=numerator, denominator=denominator, source_table=source,
        reporting_date_basis=basis, format_string=fmt, target=target, known_limitations=limitations,
    ))


def total(table, column):
    return f'SUM({field(table, column)})'


def where(expression, *filters):
    # Boolean CALCULATE filters can use scalar variables but cannot call measures.
    conditions = ', '.join(filters)
    variables = [(SNAPSHOT, 'AsOfDate'), (JULY, 'JulyMonth')]
    variables = [(measure, var) for measure, var in variables if measure in conditions]
    for measure, var in variables:
        conditions = conditions.replace(measure, var)
    calculate = f'CALCULATE({expression}, {conditions})'
    if not variables:
        return calculate
    declarations = ' '.join(f'VAR {var} = {measure}' for measure, var in variables)
    return f'{declarations} RETURN {calculate}'


def only(table, column, value):
    return f'{field(table, column)} = {value}'


def ratio(name, folder, num, den, definition, source, basis, fmt=PERCENT, *, target='', limits=''):
    add(name, folder, f'DIVIDE([{num}], [{den}])', definition, source, basis, fmt,
        numerator=num, denominator=den, target=target, limitations=limits)


def delivery():
    table = 'Hiring Delivery'
    basis = 'Baseline due month for plan and on-time starts. Actual start month for delivery.'
    historical = only(table, 'record_type', '"historical_actual"')
    for name, col, label in [
        ('Approved Planned Starts', 'approved_planned_starts', 'Finance-approved baseline starts due.'),
        ('Actual Starts', 'actual_starts', 'Observed employee starts.'),
        ('On Time Starts', 'on_time_starts', 'Approved due seats with employment starting by their original deadline.'),
    ]:
        add(name, 1, where(total(table, col), historical), label, table, basis)
    ratio('Hiring Attainment %', 1, 'Actual Starts', 'Approved Planned Starts',
          'Observed delivery against approved demand.', table, basis, target='Hiring Attainment Target')
    ratio('Hire on Time %', 1, 'On Time Starts', 'Approved Planned Starts',
          'Share of approved seats due filled by their original deadline.', table, basis)
    add('Hiring Variance', 1, 'IF(NOT ISBLANK([Approved Planned Starts]), [Actual Starts] - [Approved Planned Starts])',
        'Signed difference between actual and baseline planned starts.', table, basis)
    add('Hiring Shortfall', 1, 'IF(NOT ISBLANK([Hiring Variance]), MAX(0, -[Hiring Variance]))',
        'Unmet baseline starts, floored at zero.', table, basis)
    for name in ('Approved Planned Starts', 'Actual Starts', 'Hiring Variance'):
        display = name.replace('Approved ', '')
        date = field(HISTORY, 'date')
        dax = (f'VAR LastVisibleDate = MAX({date})\nRETURN IF(NOT ISBLANK([{name}]), '
               f'CALCULATE([{name}], FILTER(ALLSELECTED({quote(HISTORY)}), {date} <= LastVisibleDate)))')
        add(f'Cumulative {display}', 1, dax, f'{display} accumulated within the selected historical months.', table, basis)
    table = 'Seat Snapshot'
    filters = [only(table, 'as_of_date', SNAPSHOT)]
    for name, status in [('Open', '"open", "in_progress"'), ('Filled', '"filled"'),
                         ('Cancelled', '"cancelled"'), ('On Hold', '"on_hold"')]:
        predicate = f'{field(table, "seat_status")} IN {{ {status} }}'
        add(f'{name} Hiring Seats', 1, 'COALESCE(' + where(f'COUNTROWS({quote(table)})', *filters, predicate) + ', 0)',
            f'Seats classified as {name.lower()} at the operational cutoff.', table, 'Operational snapshot')


def efficiency():
    table = 'Offer Outcomes'
    basis = 'Offer response date, subject to the operational cutoff'
    approved = field(table, 'approval_date')
    responded = field(table, 'offer_response_date')
    response = field(table, 'offer_response_status')
    fulfillment = field(table, 'fulfillment_status')
    eligible = (f'FILTER({quote(table)}, {response} = "accepted" && '
                f'{fulfillment} IN {{ "started", "pending_start" }} && '
                f'NOT ISBLANK({approved}) && NOT ISBLANK({responded}) && {responded} <= {SNAPSHOT})')
    for name, function in [('Average', 'AVERAGEX'), ('Median', 'MEDIANX')]:
        add(f'{name} Time to Fill', 2, f'{function}({eligible}, DATEDIFF({approved}, {responded}, DAY))',
            f'{name} calendar days from requisition approval to valid acceptance at the offer/seat grain.',
            table, basis, DAYS, target='Time to Fill Target', limitations='Includes time spent on hold. Excludes rescissions and pre-start withdrawals.')
    table = 'Seat Snapshot'
    basis = 'Operational snapshot'
    active = [only(table, 'as_of_date', SNAPSHOT), only(table, 'active_pre_acceptance_flag', '1')]
    age = field(table, 'requisition_age_days')
    requisition_ages = (f'ADDCOLUMNS(VALUES({field(table, "requisition_id")}), '
                        f'"@Age", CALCULATE(MAX({age})))')
    add('Average Requisition Age', 2, where(f'AVERAGEX({requisition_ages}, [@Age])', *active),
        'Average calendar age of distinct actively recruiting requisitions.', table, basis, DAYS)
    for days in (30, 45, 60):
        dax = where(f'DISTINCTCOUNT({field(table, "requisition_id")})', *active, f'{age} > {days}')
        add(f'Requisitions Over {days} Days', 2, f'COALESCE({dax}, 0)',
            f'Distinct active requisitions older than {days} days.', table, basis)
    add('Aging Seat Count', 2, 'COALESCE(' + where(f'COUNTROWS({quote(table)})', *active, f'{age} > 30') + ', 0)',
        'Active hiring seats attached to a requisition older than 30 days.', table, basis)


def risk():
    table = 'Seat Snapshot'
    basis = 'July commitments at the operational snapshot'
    july_scope = [only(table, 'as_of_date', SNAPSHOT), only(table, 'july_due_flag', '1')]
    for name, further, definition in [
        ('Upcoming Hiring Demand', [], 'Unresolved open or in-progress seats with a July target start.'),
        ('At Risk Hiring Seats', [only(table, 'hiring_risk_flag', '1')], 'July due seats with a thin or delayed pipeline.'),
        ('Thin Pipeline Seats', [only(table, 'primary_risk_reason', '"thin_pipeline"')], 'Risk seats classified primarily as thin pipeline.'),
        ('Stage Delay Risk Seats', [only(table, 'stage_delay_flag', '1')], 'July seats flagged for overdue stages threatening the commitment.'),
    ]:
        dax = where(f'COUNTROWS({quote(table)})', *july_scope, *further)
        add(name, 3, f'COALESCE({dax}, 0)', definition, table, basis)
    pipeline = 'Pipeline Snapshot'
    dax = where(f'DISTINCTCOUNT({field(pipeline, "candidate_id")})', only(pipeline, 'as_of_date', SNAPSHOT),
                only(pipeline, 'july_due_flag', '1'), only(pipeline, 'eligible_late_stage_flag', '1'))
    add('Eligible Late-Stage Candidates', 3, f'COALESCE({dax}, 0)',
        'Distinct eligible candidates associated with active July-due seats.', pipeline, basis)
    ratio('Pipeline Coverage Ratio', 3, 'Eligible Late-Stage Candidates', 'Upcoming Hiring Demand',
          'Distinct eligible candidates per due seat.', f'{table}; {pipeline}', basis, COVERAGE, target='Pipeline Coverage Target')
    ratio('Hiring Risk %', 3, 'At Risk Hiring Seats', 'Upcoming Hiring Demand',
          'Share of due seats exposed to thin pipeline or stage delay.', table, basis)
    add('Primary Risk Reason', 3, '''VAR Thin = [Thin Pipeline Seats]
VAR Delay = [Stage Delay Risk Seats]
RETURN SWITCH(TRUE(), [Upcoming Hiring Demand] = 0, BLANK(), Thin > Delay, "Thin pipeline",
    Delay > Thin, "Stage delay", Thin > 0, "Mixed signals", "No risk flagged")''',
        'Most prevalent reason in the selected risk population.', table, basis)
    add('Pipeline Expected Starts', 3, '[Pipeline Based Forecast]',
        'Planning estimate based on candidate supply and approved demand by business unit.', 'Hiring Forecast', basis)
    add('Pipeline Forecast Shortfall', 3, 'MAX(0, [Upcoming Hiring Demand] - [Pipeline Expected Starts])',
        'July due seats above the pipeline-based estimate.', f'{table}; Hiring Forecast', basis)


def funnel():
    table = 'Funnel Cohort'
    basis = 'Application submission month, closed as of operational cutoff'
    for name, column in [('Total Applications', 'applications'), ('Screened Applications', 'screened'),
                         ('Interviewed Applications', 'interviewed'), ('Decided Offers', 'decided_offers'),
                         ('Accepted Offers', 'accepted_offers'), ('Declined Offers', 'declined_offers')]:
        dax = where(total(table, column), only(table, 'cohort_scope', '"closed_as_of"'), only(table, 'as_of_date', SNAPSHOT))
        add(name, 4, dax, f'Distinct application cohort reaching {column.replace("_", " ")}.', table, basis)
    for name, num, den in [
        ('Application to Screen %', 'Screened Applications', 'Total Applications'),
        ('Screen to Interview %', 'Interviewed Applications', 'Screened Applications'),
        ('Interview to Decided Offer %', 'Decided Offers', 'Interviewed Applications'),
        ('Application to Acceptance %', 'Accepted Offers', 'Total Applications'),
        ('Offer Acceptance %', 'Accepted Offers', 'Decided Offers'),
        ('Offer Decline %', 'Declined Offers', 'Decided Offers'),
    ]:
        ratio(name, 5 if name.startswith('Offer') else 4, num, den,
              f'{num} divided by {den.lower()} in the closed cohort.', table, basis,
              target='Offer Acceptance Target' if name == 'Offer Acceptance %' else '')
    add('Funnel Stage Applications', 4, """SWITCH(SELECTEDVALUE('Funnel Stage'[Stage Order]),
    1, [Total Applications], 2, [Screened Applications], 3, [Interviewed Applications],
    4, [Decided Offers], 5, [Accepted Offers])""", 'Distinct applications in the displayed funnel stage.', table, basis)
    add('Funnel Stage Conversion %', 4, """SWITCH(SELECTEDVALUE('Funnel Stage'[Stage Order]),
    2, [Application to Screen %], 3, [Screen to Interview %],
    4, [Interview to Decided Offer %], 5, [Offer Acceptance %])""",
        'Conversion from the prior funnel stage.', table, basis, PERCENT)
    table = 'Offer Outcomes'
    basis = 'Offer response month, fulfillment observed by operational cutoff'
    accepted = only(table, 'offer_response_status', '"accepted"')
    eligible = [accepted, f'{field(table, "offer_response_date")} <= {SNAPSHOT}']
    for name, statuses in [
        ('Started Accepted Offers', '"started"'), ('Resolved Accepted Offers', '"started", "candidate_withdrew", "rescinded"'),
        ('Rescinded Offers', '"rescinded"'), ('Pending Starts', '"pending_start"'),
    ]:
        dax = where(f'COUNTROWS({quote(table)})', *eligible, f'{field(table, "fulfillment_status")} IN {{ {statuses} }}')
        if name == 'Pending Starts':
            dax = f'IF(MIN({field(HISTORY, "date")}) <= {SNAPSHOT}, COALESCE({dax}, 0))'
        add(name, 5, dax, f'Original acceptances with fulfillment status in: {statuses.replace(chr(34), "")}.',
            table, basis)
    ratio('Offer to Start Yield %', 5, 'Started Accepted Offers', 'Resolved Accepted Offers',
          'Observed starts as a share of resolved original acceptances.', table, basis)


def quality():
    table = 'Source Quality'
    basis = 'Actual start cohort month, eligibility evaluated at the operational cutoff'
    for name, col, label in [
        ('Starts by Source', 'total_starts', 'Observed starts attributed to the successful application source.'),
        ('Eligible 60 Day Starts', 'eligible_60d_starts', 'Observed starts with 60 complete days of follow-up.'),
        ('Early Exits Within 60 Days', 'early_exits_60d', 'Eligible employees exiting on days 1 through 60.'),
        ('Retained 60 Day Starts', 'retained_60d', 'Eligible employees retained through day 60.'),
    ]:
        add(name, 6, where(total(table, col), only(table, 'as_of_date', SNAPSHOT)), label, table, basis)
    add('Source Contribution %', 6, """DIVIDE([Starts by Source],
    CALCULATE([Starts by Source], ALLSELECTED('Recruitment Source')))""",
        'Share of starts attributed to this source within the selected comparison population.',
        table, basis, PERCENT, numerator='Starts by Source', denominator='Starts across selected sources')
    for name, num in [('First 60 Day Attrition %', 'Early Exits Within 60 Days'),
                      ('First 60 Day Retention %', 'Retained 60 Day Starts')]:
        ratio(name, 6, num, 'Eligible 60 Day Starts', f'{num} divided by the mature cohort.',
              table, basis, target='Early Attrition Target' if 'Attrition' in name else '',
              limits='Early retention is a hiring quality proxy. Compare cohort size before interpreting differences.')
    add('Eligible Cohort Size', 6, '[Eligible 60 Day Starts]', 'Mature eligible cohort size.', table, basis)
    add('Small Cohort Warning', 6, 'IF([Eligible Cohort Size] > 0 && [Eligible Cohort Size] < 20, "Small cohort", BLANK())',
        'Caution label when there are fewer than 20 eligible employees.', table, basis, '')


def capacity():
    table = 'Capacity Scenario'
    basis = 'July 30-day planning window, snapshot-stamped recruiter × allocation scenario'
    current = only(table, 'scenario_id', '"current_allocation"')
    balanced = only(table, 'scenario_id', '"balanced_allocation"')
    scope = [only(table, 'forecast_month', JULY), only(table, 'as_of_date', SNAPSHOT)]
    for name, col in [
        ('Active Work in Progress Seats', 'assigned_wip_seats'), ('Assigned Workload Points', 'assigned_workload_points'),
        ('Nominal Capacity Points', 'nominal_capacity_points'), ('Effective Capacity Points', 'effective_capacity_points'),
        ('Team Overload Points', 'overload_points'), ('Spare Capacity Points', 'spare_capacity_points'),
    ]:
        add(name, 7, where(total(table, col), *scope, current),
            f'Current allocation sum of {col.replace("_", " ")} at recruiter grain.',
            table, basis, COUNT if col == 'assigned_wip_seats' else POINTS,
            limitations='Recruiter capacity stays team-wide when business unit is selected.')
    add('Individual Overload Points', 7, "IF(HASONEVALUE('Recruiter'[recruiter_id]), [Team Overload Points])",
        'Assigned points above effective capacity for one recruiter.', table, basis, POINTS)
    add('Overloaded Recruiter Count', 7, where(f'COUNTROWS({quote(table)})', *scope, current, f'{field(table, "overload_points")} > 0'),
        'Recruiters over individual effective capacity under current allocation.', table, basis)
    ratio('Capacity Utilization %', 7, 'Assigned Workload Points', 'Effective Capacity Points',
          'Ratio of team workload points to team effective capacity.', table, basis)
    add('Current Allocation Utilization', 7, '[Capacity Utilization %]', 'Current team utilization.', table, basis, PERCENT)
    add('Balanced Allocation Utilization', 7,
        where(f'DIVIDE({total(table, "assigned_workload_points")}, {total(table, "effective_capacity_points")})', *scope, balanced),
        'Balanced workload divided by effective points across the team.', table, basis, PERCENT)
    add('Current Allocation Overload', 7, '[Team Overload Points]', 'Sum of positive recruiter overload under current allocation.', table, basis, POINTS)
    add('Balanced Allocation Overload', 7, where(total(table, 'overload_points'), *scope, balanced),
        'Sum of positive recruiter overload under balanced allocation.', table, basis, POINTS)


def forecast():
    table = 'Hiring Forecast'
    basis = 'Forecast month, inputs known at operational cutoff'
    scope = [only(table, 'as_of_date', SNAPSHOT), only(table, 'forecast_month', JULY)]
    current = only(table, 'scenario_id', '"current_allocation"')
    balanced = only(table, 'scenario_id', '"balanced_allocation"')
    demand = field(table, 'approved_hiring_demand')
    pipeline = field(table, 'pipeline_expected_starts')
    capacity = field(table, 'capacity_expected_starts')
    constrained = f'SUMX({quote(table)}, MIN({demand}, MIN({pipeline}, {capacity})))'
    for name, expression, scenario, label in [
        ('Pipeline Based Forecast', total(table, 'pipeline_expected_starts'), balanced, 'Sum of July pipeline starts capped at approved demand by business unit.'),
        ('Capacity Based Start Estimate', total(table, 'capacity_expected_starts'), balanced, 'July start estimate supported by balanced recruiter capacity.'),
        ('Current Allocation Forecast', constrained, current, 'July demand/pipeline/capacity minimum by unit under current ownership.'),
        ('Balanced Allocation Forecast', constrained, balanced, 'July demand/pipeline/capacity minimum by unit under balanced ownership.'),
        ('July Approved Forecast Demand', total(table, 'approved_hiring_demand'), balanced, 'July approved demand represented once in the balanced allocation scenario.'),
    ]:
        add(name, 8, where(expression, *scope, scenario), label, table, basis,
            limitations='Illustrative planning estimate. Fractional engine results are preserved.')
    for label in ['Current', 'Balanced']:
        ratio(f'{label} Forecast Attainment %', 8, f'{label} Allocation Forecast', 'July Approved Forecast Demand',
              f'July constrained estimate as a share of approved demand, {label.lower()} allocation.', table, basis)
    add('Forecast Improvement', 8, '[Balanced Allocation Forecast] - [Current Allocation Forecast]',
        'Additional July starts supported by the balanced allocation.', table, basis)
    add('Remaining Forecast Gap', 8, '[July Approved Forecast Demand] - [Balanced Allocation Forecast]',
        'Approved July demand above the balanced estimate.', table, basis)
    h2 = [only(table, 'as_of_date', SNAPSHOT), f'{field(table, "forecast_month")} > {JULY}',
          f'{field(table, "forecast_month")} <= DATE(YEAR({SNAPSHOT}), 12, 1)',
          only(table, 'scenario_id', '"h2_base_plan"')]
    for name, july, value in [('H2 Planned Hiring Demand', 'July Approved Forecast Demand', f'SUM({demand})'),
                              ('H2 Forecast Starts', 'Balanced Allocation Forecast', constrained)]:
        add(name, 8, f'[{july}] + ' + where(value, *h2), 'July balanced allocation plus August to December base planning inputs.',
            table, basis, limitations='Forward-looking planning estimates. July alternatives are mutually exclusive.')
    add('H2 Forecast Gap', 8, '[H2 Planned Hiring Demand] - [H2 Forecast Starts]',
        'Approved H2 demand above July balanced plus later base estimates.', table, basis)


def targets():
    table = 'Planning Assumptions'
    basis = 'July illustrative assumptions known at operational cutoff'
    for name, code, fmt in [
        ('Hiring Attainment Target', 'hiring_attainment_target', PERCENT), ('Time to Fill Target', 'time_to_fill_target_days', DAYS),
        ('Pipeline Coverage Target', 'pipeline_coverage_target', COVERAGE), ('Offer Acceptance Target', 'offer_acceptance_target', PERCENT),
        ('Early Attrition Target', 'early_attrition_target', PERCENT),
    ]:
        dax = where(f'SELECTEDVALUE({field(table, "assumption_value")})', only(table, 'assumption_name', f'"{code}"'),
                    only(table, 'known_as_of_date', SNAPSHOT), only(table, 'forecast_month', JULY))
        add(name, 9, dax, f'Target from the assumptions release for {name.lower()}.', table, basis, fmt)
    for name, measure, target, fmt in [
        ('Time to Fill Variance', 'Average Time to Fill', 'Time to Fill Target', DAYS),
        ('Offer Acceptance Variance', 'Offer Acceptance %', 'Offer Acceptance Target', PERCENT),
        ('Early Attrition Variance', 'First 60 Day Attrition %', 'Early Attrition Target', PERCENT),
    ]:
        add(name, 9, f'IF(NOT ISBLANK([{measure}]), [{measure}] - [{target}])',
            'Signed result minus target. Rate differences represent percentage points.',
            f'{measure}; {table}', basis, fmt, target=target)


def executive():
    add('Operational Snapshot Date', 10, 'DATE(2026, 6, 30)', 'Fixed operational and eligibility cutoff.',
        'Release configuration', 'Operational snapshot', 'mmmm d, yyyy')
    add('July Forecast Month', 10, f'EOMONTH({SNAPSHOT}, 0) + 1', 'First planning month following the snapshot.',
        'Release configuration', 'Planning month', 'mmmm yyyy')
    add('Selected Historical Period', 10, """VAR PeriodStart = MIN('Reporting Calendar'[Date])
VAR PeriodEnd = MIN(MAX('Reporting Calendar'[Date]), [Operational Snapshot Date])
VAR SelectedMonths = DISTINCTCOUNT('Reporting Calendar'[Year Month])
RETURN SWITCH(TRUE(),
    SelectedMonths = 1, FORMAT(PeriodStart, "mmm yyyy"),
    SelectedMonths < DATEDIFF(PeriodStart, PeriodEnd, MONTH) + 1, FORMAT(SelectedMonths, "0") & " selected months",
    YEAR(PeriodStart) = YEAR(PeriodEnd), FORMAT(PeriodStart, "mmm") & " – " & FORMAT(PeriodEnd, "mmm yyyy"),
    FORMAT(PeriodStart, "mmm yyyy") & " – " & FORMAT(PeriodEnd, "mmm yyyy"))""",
        'Date range of the selected historical months.', HISTORY, 'Slicer selection', '')
    for name, val, condition, note in [
        ('Attainment', 'Hiring Attainment %', '[Hiring Attainment %] >= [Hiring Attainment Target]',
         'FORMAT([Actual Starts], "#,0") & " of " & FORMAT([Approved Planned Starts], "#,0") & " starts  |  Δ " & FORMAT([Hiring Variance], "+#,0;-#,0;0")'),
        ('Time to Fill', 'Average Time to Fill', '[Average Time to Fill] <= [Time to Fill Target]',
         '"Target " & FORMAT([Time to Fill Target], "0") & " days  |  Δ " & FORMAT([Time to Fill Variance], "+0.0;-0.0;0") & " days"'),
        ('Hiring Risk', 'At Risk Hiring Seats', '[At Risk Hiring Seats] = 0',
         'FORMAT([Hiring Risk %], "0%") & " of " & FORMAT([Upcoming Hiring Demand], "0") & " July seats"'),
        ('Pipeline Coverage', 'Pipeline Coverage Ratio', '[Pipeline Coverage Ratio] >= [Pipeline Coverage Target]',
         'FORMAT([Eligible Late-Stage Candidates], "0") & " candidates  |  target " & FORMAT([Pipeline Coverage Target], "0.0") & "x"'),
        ('Offer Acceptance', 'Offer Acceptance %', '[Offer Acceptance %] >= [Offer Acceptance Target]',
         '"Target " & FORMAT([Offer Acceptance Target], "0%") & "  |  Δ " & FORMAT([Offer Acceptance Variance] * 100, "+0.0;-0.0;0") & " pp"'),
        ('Early Attrition', 'First 60 Day Attrition %', '[First 60 Day Attrition %] <= [Early Attrition Target]',
         'FORMAT([Early Exits Within 60 Days], "0") & " exits / " & FORMAT([Eligible Cohort Size], "0") & " eligible  |  target " & FORMAT([Early Attrition Target], "0%")'),
    ]:
        add(f'{name} KPI Detail', 10, f'IF(NOT ISBLANK([{val}]), {note})',
            f'KPI context for {val}.', val, 'Inherits KPI date basis', '')
        add(f'{name} KPI Color', 10,
            f'SWITCH(TRUE(), ISBLANK([{val}]), "#64748B", {condition}, "#16847B", "#C45449")',
            f'KPI color based on the direction of favorable {name.lower()} performance.', val, 'Inherits KPI date basis', '')
    add('Delivery Trend Detail', 10, '''VAR Gap = [Hiring Variance]
RETURN IF(NOT ISBLANK(Gap), FORMAT(ABS(Gap), "#,0") &
    IF(Gap < 0, " starts below plan", IF(Gap > 0, " starts above plan", " start gap")) & " across selected months")''',
        'Signed historical delivery gap for the selected period.', 'Hiring Delivery', 'Selected historical months', '')
    add('July Risk Detail', 10, '''FORMAT([Upcoming Hiring Demand], "0") & " due  |  " &
FORMAT([At Risk Hiring Seats], "0") & " at risk  |  " &
FORMAT([Pipeline Expected Starts], "0") & " pipeline-based starts"''',
        'July due seats, risk exposure and pipeline estimate.', 'Seat Snapshot; Hiring Forecast', 'July snapshot', '')
    add('Funnel Detail', 10, '''IF(NOT ISBLANK([Total Applications]),
    FORMAT([Application to Acceptance %], "0.0%") & " application to acceptance  |  " &
    FORMAT([Offer Acceptance %], "0.0%") & " offer acceptance vs " & FORMAT([Offer Acceptance Target], "0%") & " target")''',
        'Closed cohort overall conversion and offer acceptance guidance.', 'Funnel Cohort', 'Application submission months', '')
    add('Capacity Planning Detail', 10, '''FORMAT([Forecast Improvement], "+0;-0;0") &
    " estimated starts after reallocation  |  Team capacity across all units  |  Start estimates follow business unit"''',
        'Scenario uplift and scope of the capacity metrics.', 'Capacity Scenario; Hiring Forecast', 'July forecast', '')


def build_measures():
    CATALOG.clear()
    for define in (delivery, efficiency, risk, funnel, quality, capacity, forecast, targets, executive):
        define()
    COLUMNS[MEASURES] = {'Measure Anchor'}
    lines = ['/// Central measure table. Open the display folders to browse business metrics.',
             f'table {quote(MEASURES)}', f'\tlineageTag: {tag(MEASURES)}']
    for row in CATALOG:
        name = row['measure_name']
        lines += ['', description(row['business_definition'], '\t').rstrip()]
        dax_lines = row['dax_expression'].splitlines()
        if len(dax_lines) == 1:
            lines.append(f'\tmeasure {quote(name)} = {dax_lines[0]}')
        else:
            lines.append(f'\tmeasure {quote(name)} =')
            lines.extend('\t\t\t' + line for line in dax_lines)
        if row['format_string']:
            lines.append(f'\t\tformatString: {row["format_string"]}')
        lines += [f'\t\tdisplayFolder: {row["display_folder"]}', f'\t\tlineageTag: {tag(name)}']
    lines += ['', "\tcolumn 'Measure Anchor'", '\t\tdataType: int64', '\t\tisHidden',
              '\t\tsummarizeBy: none', '\t\tsourceColumn: Measure Anchor', '',
              f'\tpartition {quote(MEASURES)} = m', '\t\tmode: import',
              '\t\tsource = #table(type table [#"Measure Anchor" = Int64.Type], {{0}})']
    write(MODEL / 'tables' / f'{MEASURES}.tmdl', '\n'.join(lines) + '\n')
    return CATALOG
