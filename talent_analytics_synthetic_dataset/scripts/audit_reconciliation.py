"""Independent business reconciliation from CSV populations and master-prompt targets."""

from collections import Counter, defaultdict
from itertools import accumulate
from statistics import mean

from validate_data import (
    ACTIVE_WIP, CUTOFF, JULY, days_after, dec, group_by, index_by, month, ratio,
)


H1_MONTHS = [f'2026-{n:02}-01' for n in range(1, 7)]
H2_MONTHS = [f'2026-{n:02}-01' for n in range(7, 13)]
H1_PLAN = [25, 30, 30, 35, 40, 40]
H1_STARTS = [24, 27, 27, 29, 32, 29]
H2_PLAN = [40, 32, 36, 38, 34, 30]
SOURCES = {
    'direct sourcing': (66, 40, 3),
    'employee referral': (48, 32, 1),
    'job boards': (36, 23, 3),
    'agency': (18, 12, 1),
}
# Unit, due, WIP, candidates, risk, current owner, proposed owner.
GROUPS = {
    'SAL-A': ('Sales', 8, 13, 10, 4, 1, 1),
    'SAL-B': ('Sales', 8, 13, 10, 4, 1, 6),
    'CS-A': ('Customer Success', 5, 9, 7, 2, 2, 2),
    'CS-B': ('Customer Success', 5, 9, 7, 2, 2, 2),
    'ENG-A': ('Engineering', 4, 8, 8, 1, 3, 3),
    'ENG-B': ('Engineering', 4, 8, 8, 1, 4, 4),
    'OPS-A': ('Operations', 3, 5, 6, 0, 5, 5),
    'OPS-B': ('Operations', 3, 5, 6, 0, 5, 5),
}
# Weight, planning cycle days, complexity.
UNIT_ROLE = {
    'Sales': (dec('1.5'), 45, 'moderate'),
    'Customer Success': (dec('1.0'), 35, 'standard'),
    'Engineering': (dec('2.5'), 50, 'complex'),
    'Operations': (dec('1.0'), 25, 'standard'),
}
# Due, candidates, risk, pipeline starts, current constrained, balanced constrained, both capacities.
UNIT_JULY = {
    'Sales': (16, 20, 8, 10, 8, 10, 8, dec('15.6')),
    'Customer Success': (10, 14, 4, 7, 7, 7, ratio(486, 35), ratio(486, 35)),
    'Engineering': (8, 16, 2, 8, 8, 8, dec('8.64'), dec('8.64')),
    'Operations': (6, 12, 0, 6, 6, 6, dec('10.8'), dec('10.8')),
}
# Current WIP, current points, balanced WIP, balanced points.
RECRUITERS = {
    1: (26, 39, 13, dec('19.5')), 2: (18, 18, 18, 18), 3: (8, 20, 8, 20),
    4: (8, 20, 8, 20), 5: (10, 10, 10, 10), 6: (0, 0, 13, dec('19.5')),
}
ASSUMPTIONS = {
    'planning_horizon_days': 30, 'late_stage_start_probability': dec('.5'),
    'offer_to_start_yield': dec('.9'), 'pipeline_coverage_target': 2,
    'time_to_fill_target_days': 35, 'offer_acceptance_target': dec('.85'),
    'early_attrition_target': dec('.05'), 'hiring_attainment_target': 1,
    'urgent_risk_days_remaining': 14,
}
STAGES = {
    'applied': (1, 5, '0'), 'screened': (2, 7, '0'), 'interviewed': (3, 7, '0'),
    'final_interview': (4, 7, '1'), 'offer_preparation': (5, 5, '1'),
    'offer_extended': (6, 5, '1'), 'offer_accepted': (7, 0, '0'),
}
CURRENT = 'current_allocation'
BALANCED = 'balanced_allocation'
TOLERANCE = '0.000000001'


def h1(day):
    return '2026-01-01' <= day <= CUTOFF


def band_counts(rows, name):
    return Counter(month(row[name]) for row in rows)


def current_owner(rows, day=CUTOFF):
    return [
        row['recruiter_id'] for row in rows
        if row['is_primary_owner'] == '1' and row['assignment_start_date'] <= day
        and (not row['assignment_end_date'] or day < row['assignment_end_date'])
    ]


def assumed_value(assumptions, key):
    return dec(assumptions.get(key, {}).get('assumption_value', ASSUMPTIONS[key]))


def numeric_cell(results, test_id, table, expected, row, column):
    raw = row.get(column, '')
    observed = None if raw == '' else dec(raw)
    results.check(test_id, f'Derived {column}', table, expected, observed,
                  tolerance=TOLERANCE if expected is not None and observed is not None else None)


def check_reference(tables, results):
    results.expected('calendar.730', '730 calendar dates', 'dim_date', 730, len(tables['dim_date']))
    results.expected('calendar.first', 'Calendar starts on 2025-01-01', 'dim_date', '2025-01-01',
                     min((row['date'] for row in tables['dim_date']), default=None))
    results.expected('calendar.last', 'Calendar ends on 2026-12-31', 'dim_date', '2026-12-31',
                     max((row['date'] for row in tables['dim_date']), default=None))
    results.expected('units.exact', 'Four specified business units', 'dim_business_unit',
                     sorted(UNIT_ROLE), sorted(row['business_unit_name'] for row in tables['dim_business_unit']))
    results.expected('locations.count', 'Two to four simulated locations', 'dim_location',
                     True, 2 <= len(tables['dim_location']) <= 4)
    results.expected('sources.exact', 'Four specified recruiting sources', 'dim_source',
                     sorted(SOURCES), sorted(row['source_name'].casefold() for row in tables['dim_source']))
    results.expected('recruiters.active', 'Six named active recruiters at the cutoff', 'dim_recruiter',
                     [f'Recruiter {n}' for n in RECRUITERS],
                     sorted(row['recruiter_name'] for row in tables['dim_recruiter'] if row['is_active_as_of'] == '1'))
    actual_stages = {
        row['stage_name']: (int(row['stage_order']), int(row['stage_sla_days']), row['is_late_stage'])
        for row in tables['dim_stage']
    }
    results.expected('stages.contract', 'Expected order, SLA and eligibility of every stage', 'dim_stage',
                     STAGES, actual_stages)


def check_historical(tables, results, seat, application, stages, approved):
    summary_table = 'fct_hiring_plan; fct_employment'
    plan = band_counts(approved, 'baseline_planned_start_date')
    all_starts = tables['fct_employment']
    starts = band_counts(all_starts, 'actual_start_date')
    plan_to_seat = index_by(tables['fct_hiring_seat'], 'plan_seat_id')
    running_plan = running_starts = 0
    for period, expected_plan, expected_starts, cum_plan, cum_actual in zip(
        H1_MONTHS, H1_PLAN, H1_STARTS, accumulate(H1_PLAN), accumulate(H1_STARTS)
    ):
        running_plan += plan[period]
        running_starts += starts[period]
        for metric, expected, observed in (
            ('approved_plan', expected_plan, plan[period]), ('starts', expected_starts, starts[period]),
            ('cumulative_plan', cum_plan, running_plan), ('cumulative_actual', cum_actual, running_starts),
        ):
            results.expected(f'h1.{period[:7]}.{metric}', metric.replace('_', ' '), summary_table,
                             expected, observed)
    for metric, expected, observed in (
        ('plan', 200, running_plan), ('actual_starts', 168, running_starts),
        ('variance', -32, running_starts - running_plan),
        ('attainment', dec('.84'), ratio(running_starts, running_plan)),
    ):
        results.expected(f'h1.{metric}', f'H1 {metric.replace("_", " ")}', summary_table, expected, observed)
    h1_plan_seats = [plan_to_seat[row['plan_seat_id']] for row in approved
                     if row['plan_seat_id'] in plan_to_seat and h1(row['baseline_planned_start_date'])]
    results.expected('h1.unfilled_state', 'H1 unmet demand is cancelled or on hold', 'fct_hiring_seat',
                     32, sum(row['seat_status_as_of'] in {'cancelled', 'on_hold'} for row in h1_plan_seats))
    reqs = index_by(tables['fct_requisition'], 'requisition_id')
    h1_closed = {
        row['application_id'] for row in application.values()
        if h1(row['application_date']) and row['application_status_as_of'] != 'active'
        and row['application_close_date'] and row['application_close_date'] <= CUTOFF
    }
    h1_offer_population = [
        row for row in tables['fct_offer'] if row['application_id'] in h1_closed
    ]
    accepted = [row for row in h1_offer_population if row['offer_response_status'] == 'accepted']
    declined = [row for row in h1_offer_population if row['offer_response_status'] == 'declined']
    screened = sum(any(stages[e['stage_id']]['stage_name'] == 'screened' for e in events)
                   for app_id, events in group_by(tables['fct_application_stage_event'], 'application_id').items()
                   if app_id in h1_closed)
    interviewed = sum(any(stages[e['stage_id']]['stage_name'] == 'interviewed' for e in events)
                      for app_id, events in group_by(tables['fct_application_stage_event'], 'application_id').items()
                      if app_id in h1_closed)
    for metric, expected, observed in (
        ('closed_applications', 1600, len(h1_closed)), ('screened', 640, screened),
        ('interviewed', 320, interviewed), ('decided_offers', 220, len(accepted) + len(declined)),
        ('accepted_offers', 180, len(accepted)), ('declined_offers', 40, len(declined)),
        ('screening_rate', dec('.40'), ratio(screened, len(h1_closed))),
        ('interview_rate', dec('.50'), ratio(interviewed, screened)),
        ('offer_rate', dec('.6875'), ratio(len(accepted) + len(declined), interviewed)),
        ('acceptance_rate', ratio(180, 220), ratio(len(accepted), len(accepted) + len(declined))),
        ('overall_conversion', dec('.1125'), ratio(len(accepted), len(h1_closed))),
    ):
        results.expected(f'funnel.h1.{metric}', f'Closed H1 application cohort {metric.replace("_", " ")}',
                         'fct_application; fct_application_stage_event; fct_offer', expected, observed)
    declines = Counter(row['offer_decline_reason'] for row in declined)
    for reason, expected in {'compensation_mismatch': 16, 'competing_offer': 12,
                             'lengthy_process': 8, 'other': 4}.items():
        results.expected(f'funnel.h1.decline.{reason}', f'Closed H1 declines for {reason}', 'fct_offer',
                         expected, declines[reason])
    failed = [row for row in accepted if row['fulfillment_status'] in {'candidate_withdrew', 'rescinded'}]
    results.expected('h1.unfulfilled_acceptance', 'H1 closed-cohort pre-start withdrawal or rescission',
                     'fct_offer', 12, len(failed))
    h1_starts = [row for row in all_starts if h1(row['actual_start_date'])]
    accepted_index = index_by(accepted, 'offer_id')
    results.violations('h1.start_lineage', 'Every H1 start links to an H1 decided/accepted offer',
                       'fct_employment; fct_offer', (
                           row['employment_id'] for row in h1_starts
                           if row['offer_id'] not in accepted_index
                           or not h1(accepted_index[row['offer_id']]['offer_response_date'])
                           or accepted_index[row['offer_id']]['fulfillment_status'] != 'started'
                       ))
    h1_unmet = {row['seat_id'] for row in h1_plan_seats if row['seat_status_as_of'] in {'cancelled', 'on_hold'}}
    results.violations('h1.failed_lineage', 'Failed H1 acceptances link to unmet H1 plan seats',
                       'fct_offer; fct_hiring_seat', (
                           row['offer_id'] for row in failed
                           if not h1(row['offer_response_date']) or not h1(row['fulfillment_event_date'])
                           or application[row['application_id']]['seat_id'] not in h1_unmet
                       ))
    h1_decisions = [row for row in tables['fct_offer']
                    if row['offer_response_status'] == 'accepted' and h1(row['offer_response_date'])]
    valid = [row for row in h1_decisions if row['fulfillment_status'] in {'started', 'pending_start'}]
    results.expected('ttf.valid_population', 'H1 valid accepted offers contributing to TTF', 'fct_offer',
                     168, len(valid))
    for part, population in (('valid', valid), ('failed', failed), ('gross', h1_decisions)):
        cycles = []
        for offer in population:
            approved_on = reqs[application[offer['application_id']]['requisition_id']]['approval_date']
            if approved_on:
                cycles.append(days_after(offer['offer_response_date'], approved_on))
        results.expected(f'ttf.{part}_mean', f'H1 {part} acceptance mean calendar days',
                         'fct_offer; fct_requisition', 38, mean(cycles) if cycles else None)
        if part == 'valid':
            results.expected('ttf.observed_varied', 'H1 observed TTF values vary', 'fct_offer',
                             True, len(set(cycles)) > 1)

    source = index_by(tables['dim_source'], 'source_id')
    starts_by_source = defaultdict(list)
    for row in h1_starts:
        starts_by_source[source[row['source_id']]['source_name'].casefold()].append(row)
    starts_by_source['all sources'] = h1_starts
    for label, (expected_starts, expected_eligible, expected_exits) in {
        **SOURCES, 'all sources': (168, 107, 8),
    }.items():
        pop = starts_by_source[label]
        mature = [row for row in pop if days_after(CUTOFF, row['actual_start_date']) >= 60]
        early = [row for row in mature if row['actual_exit_date']
                 and 0 < days_after(row['actual_exit_date'], row['actual_start_date']) <= 60]
        key = label.replace(' ', '_')
        for metric, expected, observed in (
            ('starts', expected_starts, len(pop)), ('eligible', expected_eligible, len(mature)),
            ('early_exits', expected_exits, len(early)),
            ('retained', expected_eligible - expected_exits, len(mature) - len(early)),
            ('early_attrition', ratio(expected_exits, expected_eligible), ratio(len(early), len(mature))),
        ):
            results.expected(f'source.h1.{key}.{metric}', f'{label} H1 {metric.replace("_", " ")}',
                             'fct_employment; dim_source', expected, observed)
    results.expected('source.h1.immature', 'Immature H1 starts', 'fct_employment', 61,
                     sum(days_after(CUTOFF, row['actual_start_date']) < 60 for row in h1_starts))
    results.violations('source.h1.may_start_boundary', 'All May starts are after May 1', 'fct_employment',
                       (row['employment_id'] for row in h1_starts if row['actual_start_date'] == '2026-05-01'))


def check_july_and_h2(tables, results, seats, applications, stages, approved):
    units = {row['business_unit_id']: row['business_unit_name'] for row in tables['dim_business_unit']}
    recruiters = {row['recruiter_id']: row['recruiter_name'] for row in tables['dim_recruiter']}
    indexed_roles = index_by(tables['dim_role'], 'role_id')
    groups = index_by(tables['dim_workload_group'], 'workload_group_id')
    history = group_by(tables['fct_seat_status_event'], 'seat_id')
    assignments = group_by(tables['fct_recruiter_assignment'], 'seat_id')
    stage_events = group_by(tables['fct_application_stage_event'], 'application_id')
    offered = index_by(tables['fct_offer'], 'application_id')
    active = set()
    due = set()
    owners = {}
    latest = {}
    for seat_id, row in seats.items():
        entries = history[seat_id]
        if entries:
            last = max(entries, key=lambda e: int(e['event_sequence']))
            latest[seat_id] = last
            if last['new_status'] in ACTIVE_WIP:
                active.add(seat_id)
                owners[seat_id] = current_owner(assignments[seat_id])
                if month(last['target_start_date_after']) == JULY:
                    due.add(seat_id)
    results.expected('july.active_wip', 'Active pre-acceptance seats at cutoff', 'fct_seat_status_event',
                     70, len(active))
    results.expected('july.due_seats', 'July due active pre-acceptance seats', 'fct_seat_status_event',
                     40, len(due))
    results.violations('july.owner', 'Every active seat has one primary owner matching snapshot',
                       'fct_recruiter_assignment; fct_hiring_seat', (
                           seat_id for seat_id in active
                           if owners[seat_id] != [seats[seat_id]['current_recruiter_id']]
                       ))
    assumptions = {row['assumption_name']: row for row in tables['fct_planning_assumption']
                   if row['forecast_month'] == JULY}
    for name, expected in ASSUMPTIONS.items():
        observed = dec(assumptions[name]['assumption_value']) if name in assumptions else None
        results.expected(f'july.config.{name}', f'July assumption {name}', 'fct_planning_assumption',
                         expected, observed)
    probability = assumed_value(assumptions, 'late_stage_start_probability')
    horizon = assumed_value(assumptions, 'planning_horizon_days')
    yield_ = assumed_value(assumptions, 'offer_to_start_yield')
    urgency = assumed_value(assumptions, 'urgent_risk_days_remaining')
    candidates = defaultdict(dict)
    eligible_apps = Counter()
    pipeline_expected = {}
    for app_id, app in applications.items():
        if app['application_status_as_of'] != 'active' or not stage_events[app_id]:
            continue
        event = max(stage_events[app_id], key=lambda e: int(e['event_sequence']))
        age = days_after(CUTOFF, event['stage_entry_date'])
        stage = stages[event['stage_id']]
        breached = age > int(stage['stage_sla_days'])
        linked_due = app['seat_id'] in due
        eligible = (
            linked_due and stage['stage_name'] in {'final_interview', 'offer_preparation', 'offer_extended'}
            and offered.get(app_id, {}).get('offer_response_status') != 'accepted'
        )
        pipeline_expected[app_id] = (event, stage, age, breached, linked_due, eligible)
        if eligible:
            candidates[app['seat_id']][app['candidate_id']] = breached
            eligible_apps[app['candidate_id']] += 1
    results.expected('july.eligible_late_candidates', 'Distinct July late-stage candidates',
                     'fct_application; fct_application_stage_event', 62, len(eligible_apps))
    results.violations('july.unique_candidate', 'Each July candidate has one eligible application',
                       'fct_application', (key for key, count in eligible_apps.items() if count != 1))
    risks = {}
    for seat_id in due:
        candidate_stages = candidates[seat_id]
        thin = len(candidate_stages) < 2
        delayed = not thin and all(candidate_stages.values()) and (
            days_after(latest[seat_id]['target_start_date_after'], CUTOFF) <= urgency
        )
        risks[seat_id] = 'thin_pipeline' if thin else 'stage_delay' if delayed else 'on_track'
    at_risk = sum(reason != 'on_track' for reason in risks.values())
    results.expected('july.risk_count', 'July at-risk seats', 'fct_application_stage_event; fct_hiring_seat',
                     14, at_risk)
    results.expected('july.coverage', 'Eligible candidates divided by July due seats', 'fct_hiring_seat',
                     dec('1.55'), ratio(len(eligible_apps), len(due)))
    results.expected('july.risk_rate', 'At-risk July seats divided by July due seats', 'fct_hiring_seat',
                     dec('.35'), ratio(at_risk, len(due)))
    expected_reasons = {'Sales': {'thin_pipeline': 8, 'on_track': 8},
                        'Customer Success': {'thin_pipeline': 4, 'on_track': 6},
                        'Engineering': {'stage_delay': 2, 'on_track': 6}, 'Operations': {'on_track': 6}}
    for unit, expected in expected_reasons.items():
        by_reason = Counter(risks[seat_id] for seat_id in due
                            if units[seats[seat_id]['business_unit_id']] == unit)
        results.expected(f'july.risk_reason.{unit}', f'{unit} July risk reason breakdown',
                         'fct_hiring_seat; fct_application_stage_event', expected, dict(by_reason))
    results.violations('july.exact_healthy_pools', 'Each Engineering and Operations July seat has 2 candidates',
                       'fct_application; fct_hiring_seat', (
                           seat_id for seat_id in due
                           if units[seats[seat_id]['business_unit_id']] in {'Engineering', 'Operations'}
                           and len(candidates[seat_id]) != 2
                       ))
    h2_population = [row for row in approved if month(row['baseline_planned_start_date']) in H2_MONTHS]
    h2_count = band_counts(h2_population, 'baseline_planned_start_date')
    h2_active = Counter(month(row['baseline_planned_start_date']) for row in h2_population
                        if any(seats[seat_id]['plan_seat_id'] == row['plan_seat_id'] for seat_id in active))
    h2_planned = {row['plan_seat_id'] for row in seats.values() if row['seat_status_as_of'] == 'planned'}
    results.expected('h2.approved', 'Finance-approved H2 seat requirements', 'fct_hiring_plan',
                     210, len(h2_population))
    results.expected('h2.active', 'H2 seats already in active work', 'fct_hiring_plan; fct_hiring_seat',
                     70, sum(h2_active.values()))
    results.expected('h2.planned', 'H2 Finance-approved seats not released to ATS', 'fct_hiring_seat',
                     140, sum(row['plan_seat_id'] in h2_planned for row in h2_population))
    for period, demand, active_count in zip(H2_MONTHS, H2_PLAN, [40, 20, 10, 0, 0, 0]):
        results.expected(f'h2.{period[:7]}.approved', 'Monthly approved H2 requirements',
                         'fct_hiring_plan', demand, h2_count[period])
        results.expected(f'h2.{period[:7]}.active', 'H2 monthly active seats known by cutoff',
                         'fct_hiring_seat', active_count, h2_active[period])

    allocation = {(r['scenario_id'], r['workload_group_id']): r['assigned_recruiter_id']
                  for r in tables['fct_scenario_allocation']}
    by_group = defaultdict(list)
    for seat_id in active:
        by_group[seats[seat_id]['workload_group_id']].append(seat_id)
    group_table = 'fct_hiring_seat; fct_recruiter_assignment; fct_scenario_allocation'
    groups_by_label = {row['workload_group_name']: gid for gid, row in groups.items()}
    for label in GROUPS:
        if label not in groups_by_label and label in groups:
            groups_by_label[label] = label
    results.expected('july.groups', 'Active workload groups match the required baseline',
                     group_table, sorted(groups_by_label.get(label, label) for label in GROUPS),
                     sorted(by_group))
    results.expected('july.allocations', 'One row for each scenario and each baseline group',
                     'fct_scenario_allocation', 16, len(allocation))
    unit_due = Counter()
    unit_candidates = Counter()
    unit_risk = Counter()
    group_facts = {}
    for label, (unit, expected_due, expected_wip, expected_candidates, expected_risk, r1, r2) in GROUPS.items():
        gid = groups_by_label.get(label, label)
        group_seats = by_group[gid]
        group_due = due.intersection(group_seats)
        count = sum(len(candidates[seat_id]) for seat_id in group_due)
        risk = sum(risks[seat_id] != 'on_track' for seat_id in group_due)
        unit_due[unit] += len(group_due)
        unit_candidates[unit] += count
        unit_risk[unit] += risk
        owners_name = sorted({recruiters[rid] for s in group_seats for rid in owners[s]})
        for metric, target, seen in (
            ('unit', unit, units.get(groups.get(gid, {}).get('business_unit_id'))),
            ('due', expected_due, len(group_due)), ('wip', expected_wip, len(group_seats)),
            ('candidates', expected_candidates, count), ('risk', expected_risk, risk),
            ('actual_owner', [f'Recruiter {r1}'], owners_name),
            ('current_owner', f'Recruiter {r1}', recruiters.get(allocation.get((CURRENT, gid)))),
            ('proposed_owner', f'Recruiter {r2}', recruiters.get(allocation.get((BALANCED, gid)))),
        ):
            results.expected(f'july.group.{label}.{metric}', f'{label} {metric.replace("_", " ")}',
                             group_table, target, seen)
        weight, cycle, complexity = UNIT_ROLE[unit]
        results.violations(f'july.group.{label}.role', f'{label} baseline role assumptions', 'dim_role', (
            s for s in group_seats if (
                dec(indexed_roles[seats[s]['role_id']]['workload_points_per_seat']),
                int(indexed_roles[seats[s]['role_id']]['expected_ttf_days']),
                indexed_roles[seats[s]['role_id']]['complexity_tier'],
            ) != (weight, cycle, complexity)
        ))
        group_facts[gid] = (group_seats, group_due, count, risk, weight, cycle, unit)
    forecast = check_capacity(tables, results, group_facts, seats, indexed_roles, recruiters, allocation,
                              unit_due, unit_candidates, unit_risk, probability, horizon, yield_)
    if 'mart_pipeline_snapshot' in tables:
        compare_july_marts(tables, results, pipeline_expected, latest, due, active, risks, candidates, forecast)


def check_capacity(tables, results, groups, seats, roles, recruiters, allocation,
                   unit_due, unit_candidates, unit_risk, probability, horizon, yield_):
    capacity = {row['recruiter_id']: row for row in tables['fct_recruiter_capacity']
                if row['capacity_month'] == JULY}
    capacities = {rid: dec(row['nominal_capacity_points']) * dec(row['productive_availability_pct'])
                  for rid, row in capacity.items()}
    team_capacity = sum(capacities.values())
    results.expected('july.team_capacity', 'Team effective capacity', 'fct_recruiter_capacity',
                     120, team_capacity)
    for rid, name in recruiters.items():
        row = capacity.get(rid)
        for metric, target, value in (
            ('nominal_capacity_points', 25, dec(row['nominal_capacity_points']) if row else None),
            ('productive_availability_pct', dec('.80'), dec(row['productive_availability_pct']) if row else None),
            ('effective_capacity_points', 20, dec(row['effective_capacity_points']) if row else None),
        ):
            results.expected(f'july.recruiter.{name}.{metric}', f'{name} July {metric.replace("_", " ")}',
                             'fct_recruiter_capacity', target, value)
    scenario_values = {}
    for scenario in (CURRENT, BALANCED):
        balanced = scenario == BALANCED
        workload = Counter()
        points = Counter()
        group_points = {}
        for gid, (group_seats, _, _, _, _, _, _) in groups.items():
            group_points[gid] = sum(dec(roles[seats[s]['role_id']]['workload_points_per_seat'])
                                    for s in group_seats)
            rid = allocation.get((scenario, gid))
            workload[rid] += len(group_seats)
            points[rid] += group_points[gid]
        results.expected(f'july.{scenario}.workload', 'Scenario conserves 70 WIP seats',
                         'fct_scenario_allocation', 70, sum(workload.values()))
        results.expected(f'july.{scenario}.points', 'Scenario conserves 107 assigned points',
                         'fct_scenario_allocation', 107, sum(points.values()))
        results.expected(f'july.{scenario}.utilization', 'Team points divided by team capacity',
                         'fct_scenario_allocation; fct_recruiter_capacity',
                         ratio(107, 120), ratio(sum(points.values()), team_capacity))
        factors = {}
        for rid, name in recruiters.items():
            idx = int(name.removeprefix('Recruiter ')) if name.removeprefix('Recruiter ').isdigit() else 0
            expected = RECRUITERS.get(idx, (None, None, None, None))
            factors[rid] = min(1, ratio(capacities.get(rid, 0), points[rid])) if points[rid] else 1
            offset = 2 if balanced else 0
            results.expected(f'july.{scenario}.{name}.wip', f'{name} assigned WIP',
                             'fct_scenario_allocation', expected[offset], workload[rid])
            results.expected(f'july.{scenario}.{name}.points', f'{name} workload points',
                             'fct_scenario_allocation', expected[offset + 1], points[rid])
            if idx in {1, 6}:
                results.expected(f'july.{scenario}.{name}.utilization', f'{name} capacity utilization',
                                 'fct_scenario_allocation; fct_recruiter_capacity',
                                 ratio(expected[offset + 1], 20), ratio(points[rid], capacities.get(rid)))
        overload = sum(max(0, points[rid] - capacities.get(rid, 0)) for rid in recruiters)
        results.expected(f'july.{scenario}.overload', 'Sum of individual overload points',
                         'fct_scenario_allocation; fct_recruiter_capacity', 0 if balanced else 19, overload)
        unit_capacity = Counter()
        starts_by_recruiter = Counter()
        for gid, (group_seats, _, _, _, _, _, unit) in groups.items():
            rid = allocation.get((scenario, gid))
            for seat_id in group_seats:
                ttf = int(roles[seats[seat_id]['role_id']]['expected_ttf_days'])
                projected = dec(factors.get(rid, 0)) * horizon * yield_ / dec(ttf)
                unit_capacity[unit] += projected
                starts_by_recruiter[rid] += projected
        scenario_values[scenario] = {}
        for unit, expected in UNIT_JULY.items():
            expected_due, expected_candidates, expected_risk, expected_pipeline, current, proposed, cap, bal = expected
            pipeline = min(unit_due[unit], unit_candidates[unit] * probability)
            bound = min(unit_due[unit], pipeline, unit_capacity[unit])
            for metric, target, value in (
                ('due', expected_due, unit_due[unit]), ('candidates', expected_candidates, unit_candidates[unit]),
                ('at_risk', expected_risk, unit_risk[unit]), ('coverage', ratio(expected_candidates, expected_due),
                 ratio(unit_candidates[unit], unit_due[unit])), ('pipeline', expected_pipeline, pipeline),
                ('capacity', bal if balanced else cap, unit_capacity[unit]),
                ('constrained', proposed if balanced else current, bound),
            ):
                tolerance = TOLERANCE if metric in {'capacity', 'constrained'} else None
                results.expected(f'july.{scenario}.{unit}.{metric}', f'{unit} {metric}',
                                 'fct_hiring_seat; fct_recruiter_capacity; fct_scenario_allocation',
                                 target, value, tolerance=tolerance)
            scenario_values[scenario][unit] = (unit_due[unit], unit_candidates[unit], unit_risk[unit],
                                                pipeline, unit_capacity[unit], bound)
        if 'mart_recruiter_capacity_scenario' in tables:
            indexed = {(row['recruiter_id'], row['scenario_id']): row
                       for row in tables['mart_recruiter_capacity_scenario']}
            for rid, name in recruiters.items():
                row = indexed.get((rid, scenario), {})
                for column, value in (
                    ('assigned_wip_seats', workload[rid]), ('assigned_workload_points', points[rid]),
                    ('effective_capacity_points', capacities.get(rid)),
                    ('capacity_utilization', ratio(points[rid], capacities.get(rid))),
                    ('capacity_factor', factors[rid]), ('start_capacity', starts_by_recruiter[rid]),
                ):
                    numeric_cell(results, f'mart.july.{scenario}.{name}.{column}',
                                 'mart_recruiter_capacity_scenario', value, row, column)
    pipeline_total = sum(metrics[3] for metrics in scenario_values[CURRENT].values())
    current_total = sum(metrics[5] for metrics in scenario_values[CURRENT].values())
    balanced_total = sum(metrics[5] for metrics in scenario_values[BALANCED].values())
    total_demand = sum(unit_due.values())
    for name, expected, observed in (
        ('pipeline', 31, pipeline_total), ('pipeline_gap', 9, total_demand - pipeline_total),
        ('current', 29, current_total), ('balanced', 31, balanced_total),
        ('improvement', 2, balanced_total - current_total),
        ('balanced_gap', 9, total_demand - balanced_total),
        ('balanced_attainment', dec('.775'), ratio(balanced_total, total_demand)),
    ):
        results.expected(f'july.forecast.{name}', f'Team July {name.replace("_", " ")}',
                         'fct_scenario_allocation; fct_hiring_seat; fct_recruiter_capacity',
                         expected, observed, tolerance=TOLERANCE)
    return scenario_values


def compare_july_marts(tables, results, pipeline, latest, due, active, risks, candidates, forecast):
    rows = index_by(tables['mart_pipeline_snapshot'], 'application_id')
    results.check('mart.pipeline.population', 'Pipeline contains precisely the active application population',
                  'mart_pipeline_snapshot', set(pipeline), set(rows))
    results.violations('mart.pipeline.details', 'Observed stage, age, breach, due and eligibility recompute',
                       'mart_pipeline_snapshot', (
                           app for app, (event, stage, age, breach, july, eligible) in pipeline.items()
                           if app in rows and (
                               rows[app]['stage_id'] != event['stage_id']
                               or rows[app]['stage_entry_date'] != event['stage_entry_date']
                               or int(rows[app]['stage_age_days']) != age
                               or int(rows[app]['stage_sla_days']) != int(stage['stage_sla_days'])
                               or int(rows[app]['sla_breach_flag']) != breach
                               or int(rows[app]['july_due_flag']) != july
                               or int(rows[app]['eligible_late_stage_flag']) != eligible
                           )
                       ))
    snapshot = index_by(tables['mart_seat_snapshot'], 'seat_id')
    results.check('mart.snapshot.population', 'Snapshot contains every seat', 'mart_seat_snapshot',
                  {row['seat_id'] for row in tables['fct_hiring_seat']}, set(snapshot))
    results.violations('mart.snapshot.details', 'Snapshot status, pipeline and risk match reconstructed facts',
                       'mart_seat_snapshot', (
                           s for s, row in snapshot.items() if (
                               (s in latest and row['seat_status'] != latest[s]['new_status'])
                               or int(row['active_pre_acceptance_flag']) != (s in active)
                               or int(row['july_due_flag']) != (s in due)
                               or int(row['eligible_late_stage_candidates']) != len(candidates[s])
                               or int(row['stage_delay_flag']) != (risks.get(s) == 'stage_delay')
                               or int(row['hiring_risk_flag']) != (s in due and risks[s] != 'on_track')
                               or row['primary_risk_reason'] != risks.get(s, 'not_applicable')
                           )
                       ))
    unit_names = {r['business_unit_id']: r['business_unit_name'] for r in tables['dim_business_unit']}
    indexed = {(unit_names[row['business_unit_id']], row['scenario_id']): row
               for row in tables['mart_hiring_forecast_monthly'] if row['forecast_month'] == JULY}
    for scenario, values in forecast.items():
        for unit, (demand, late, risk, pipeline_starts, cap_starts, expected) in values.items():
            row = indexed.get((unit, scenario), {})
            for column, value in (
                ('approved_hiring_demand', demand), ('observed_late_stage_candidates', late),
                ('observed_at_risk_seats', risk), ('pipeline_expected_starts', pipeline_starts),
                ('capacity_expected_starts', cap_starts), ('constrained_expected_starts', expected),
                ('expected_hiring_gap', demand - expected),
            ):
                numeric_cell(results, f'mart.july.{scenario}.{unit}.{column}',
                             'mart_hiring_forecast_monthly', value, row, column)
    delivery = tables['mart_hiring_delivery_monthly']
    actual_fields = (
        'actual_starts', 'hiring_variance', 'hiring_attainment_rate', 'on_time_starts',
        'hire_on_time_rate', 'accepted_offer_count', 'avg_ttf_days', 'median_ttf_days',
    )
    results.violations('mart.future.actual_null', 'Future actuals and performance fields are blank',
                       'mart_hiring_delivery_monthly', (
                           (row['month_start'], row['business_unit_id'], field)
                           for row in delivery if row['month_start'] >= JULY
                           for field in actual_fields if row[field] != ''
                       ))


def check_reconciliations(tables, results):
    check_reference(tables, results)
    approved = [plan for plan in tables['fct_hiring_plan'] if plan['plan_status'] == 'approved']
    seats = index_by(tables['fct_hiring_seat'], 'seat_id')
    applications = index_by(tables['fct_application'], 'application_id')
    stages = index_by(tables['dim_stage'], 'stage_id')
    check_historical(tables, results, seats, applications, stages, approved)
    check_july_and_h2(tables, results, seats, applications, stages, approved)
