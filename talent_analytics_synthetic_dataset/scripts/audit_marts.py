"""Recompute dashboard, workload and future-planning marts from exported source facts."""

from collections import Counter, defaultdict
from datetime import date
from statistics import mean, median

from audit_integrity import date_range, owner_on
from validate_data import (
    ACTIVE_WIP, CUTOFF, JULY, START, days_after, dec, group_by, index_by, month, ratio,
)


NUMERIC_TOLERANCE = dec('0.000000001')
PERIODS = [f'{year}-{mon:02}-01' for year in (2025, 2026) for mon in range(1, 13)]
DELIVERY_FIELDS = (
    'actual_starts', 'hiring_variance', 'hiring_attainment_rate', 'on_time_starts',
    'hire_on_time_rate', 'accepted_offer_count', 'avg_ttf_days', 'median_ttf_days',
)


def value_matches(expected, actual):
    if expected is None:
        return actual == ''
    if isinstance(expected, str):
        return expected == actual
    return actual != '' and abs(dec(expected) - dec(actual)) <= NUMERIC_TOLERANCE


def compare(results, table, rows, keys, expected, optional_lookup=None):
    indexed = {tuple(row[key] for key in keys): row for row in rows}
    expected_keys, actual_keys = set(expected), set(indexed)
    results.violations(f'derive.{table}.missing', 'Expected grain rows are present',
                       table, sorted(expected_keys - actual_keys))
    unexpected = actual_keys - expected_keys
    if optional_lookup is not None:
        permitted = {key for key in unexpected if optional_lookup(key) is not None}
        expected = {**expected, **{key: optional_lookup(key) for key in permitted}}
        unexpected -= permitted
    results.violations(f'derive.{table}.extra', 'No unexpected grain rows',
                       table, sorted(unexpected))
    mismatched = []
    for key, row in indexed.items():
        for field, expectation in expected.get(key, {}).items():
            if not value_matches(expectation, row[field]):
                mismatched.append((key, field, str(expectation), row[field]))
    results.violations(f'derive.{table}.values', 'Every derived field reconciles to source facts',
                       table, mismatched)


def check_delivery(tables, results, seats, applications, employment):
    units = [item['business_unit_id'] for item in tables['dim_business_unit']]
    reqs = index_by(tables['fct_requisition'], 'requisition_id')
    started_by_plan = index_by(
        [seats[row['seat_id']] for row in tables['fct_employment']], 'plan_seat_id',
    )
    planned = Counter()
    on_time = Counter()
    started = Counter()
    accepted = Counter()
    cycles = defaultdict(list)
    for plan in tables['fct_hiring_plan']:
        if plan['plan_status'] != 'approved':
            continue
        period = month(plan['baseline_planned_start_date'])
        key = (period, plan['business_unit_id'])
        planned[key] += 1
        seat = started_by_plan.get(plan['plan_seat_id'])
        if seat and employment[seat['seat_id']]['actual_start_date'] <= plan['baseline_planned_start_date']:
            on_time[key] += 1
    for start in employment.values():
        started[(month(start['actual_start_date']), start['business_unit_id'])] += 1
    for offer in tables['fct_offer']:
        if offer['offer_response_status'] != 'accepted':
            continue
        app = applications[offer['application_id']]
        req = reqs[app['requisition_id']]
        key = (month(offer['offer_response_date']), req['business_unit_id'])
        accepted[key] += 1
        if offer['fulfillment_status'] in {'pending_start', 'started'} and req['approval_date']:
            cycles[key].append(days_after(offer['offer_response_date'], req['approval_date']))
    expected = {}
    for period in PERIODS:
        for unit in units:
            key = (period, unit)
            actuals = dict.fromkeys(DELIVERY_FIELDS)
            if period < JULY:
                actuals = {
                    'actual_starts': started[key],
                    'hiring_variance': started[key] - planned[key],
                    'hiring_attainment_rate': ratio(started[key], planned[key]),
                    'on_time_starts': on_time[key],
                    'hire_on_time_rate': ratio(on_time[key], planned[key]),
                    'accepted_offer_count': accepted[key],
                    'avg_ttf_days': mean(cycles[key]) if cycles[key] else None,
                    'median_ttf_days': median(cycles[key]) if cycles[key] else None,
                }
            expected[key] = {
                'approved_planned_starts': planned[key],
                'record_type': 'historical_actual' if period < JULY else 'future_plan',
                **actuals,
            }
    table = 'mart_hiring_delivery_monthly'
    compare(results, table, tables[table], ('month_start', 'business_unit_id'), expected)


def funnel_fields(counts):
    apps = counts['applications']
    screened = counts['screened']
    interviewed = counts['interviewed']
    decided = counts['decided_offers']
    accepted = counts['accepted_offers']
    return {
        **{key: counts[key] for key in (
            'applications', 'screened', 'interviewed', 'decided_offers', 'accepted_offers', 'declined_offers',
        )},
        'screening_conversion_rate': ratio(screened, apps),
        'interview_conversion_rate': ratio(interviewed, screened),
        'interview_to_offer_rate': ratio(decided, interviewed),
        'offer_acceptance_rate': ratio(accepted, decided),
        'overall_conversion_rate': ratio(accepted, apps),
    }


def check_funnel(tables, results, seats, applications, stage_events):
    by_app = defaultdict(set)
    stages = index_by(tables['dim_stage'], 'stage_id')
    for row in stage_events:
        by_app[row['application_id']].add(stages[row['stage_id']]['stage_name'])
    offers = index_by(tables['fct_offer'], 'application_id')
    cohorts = defaultdict(Counter)
    for app_id, app in applications.items():
        period, unit, source = month(app['application_date']), seats[app['seat_id']]['business_unit_id'], app['source_id']
        offer = offers.get(app_id, {}).get('offer_response_status')
        scopes = ['all_observed']
        if app['application_status_as_of'] != 'active':
            scopes.append('closed_as_of')
        for scope in scopes:
            bucket = cohorts[(period, unit, source, scope)]
            bucket['applications'] += 1
            bucket['screened'] += int('screened' in by_app[app_id])
            bucket['interviewed'] += int('interviewed' in by_app[app_id])
            bucket['decided_offers'] += int(offer in {'accepted', 'declined'})
            bucket['accepted_offers'] += int(offer == 'accepted')
            bucket['declined_offers'] += int(offer == 'declined')
    table = 'mart_funnel_cohort_monthly'
    compare(results, table, tables[table], ('cohort_month', 'business_unit_id', 'source_id', 'cohort_scope'),
            {key: funnel_fields(bucket) for key, bucket in cohorts.items()},
            lambda key: funnel_fields(Counter()) if key[0] in PERIODS and key[0] < JULY else None)
    results.violations('derive.funnel.ordered', 'Funnel stage counts decline or remain unchanged within each scope',
                       table, (
                           key for key, counts in cohorts.items()
                           if not (counts['applications'] >= counts['screened'] >= counts['interviewed']
                                   >= counts['decided_offers'] >= counts['accepted_offers'] >= 0)
                       ))


def source_fields(counts):
    mature = counts['eligible_60d_starts']
    early = counts['early_exits_60d']
    return {
        'total_starts': counts['total_starts'],
        'eligible_60d_starts': mature,
        'early_exits_60d': early,
        'retained_60d': mature - early,
        'early_attrition_60d_rate': ratio(early, mature),
        'retention_60d_rate': ratio(mature - early, mature),
        'small_sample_flag': int(mature < 20),
    }


def check_source(tables, results):
    cohorts = defaultdict(Counter)
    for row in tables['fct_employment']:
        start, exit_ = row['actual_start_date'], row['actual_exit_date']
        bucket = cohorts[(month(start), row['business_unit_id'], row['source_id'])]
        mature = days_after(CUTOFF, start) >= 60
        bucket['total_starts'] += 1
        bucket['eligible_60d_starts'] += int(mature)
        bucket['early_exits_60d'] += int(bool(mature and exit_ and 0 < days_after(exit_, start) <= 60))
    table = 'mart_source_quality_monthly'
    compare(results, table, tables[table], ('start_cohort_month', 'business_unit_id', 'source_id'),
            {key: source_fields(bucket) for key, bucket in cohorts.items()},
            lambda key: source_fields(Counter()) if key[0] in PERIODS and key[0] < JULY else None)


def check_daily_workload(tables, results, seats, assignments):
    calendar = list(date_range(START, CUTOFF))
    seats_opened = group_by(tables['fct_seat_status_event'], 'seat_id')
    role_points = {row['role_id']: dec(row['workload_points_per_seat']) for row in tables['dim_role']}
    accepted_counts = Counter()
    start_counts = Counter()
    apps = index_by(tables['fct_application'], 'application_id')
    offers = index_by(tables['fct_offer'], 'offer_id')
    ownerless_accepted = []
    for offer in offers.values():
        if offer['offer_response_status'] == 'accepted':
            seat_id = apps[offer['application_id']]['seat_id']
            day = offer['offer_response_date']
            owners = owner_on(assignments[seat_id], day)
            if len(owners) != 1:
                ownerless_accepted.append(offer['offer_id'])
            for rid in owners:
                accepted_counts[(day, rid, seats[seat_id]['business_unit_id'])] += 1
    for start in tables['fct_employment']:
        acceptance_day = offers[start['offer_id']]['offer_response_date']
        for owner in owner_on(assignments[start['seat_id']], acceptance_day):
            start_counts[(start['actual_start_date'], owner, start['business_unit_id'])] += 1
    wip = Counter()
    points = Counter()
    active_reqs = defaultdict(set)
    ownership_missing = []
    for seat_id, events in seats_opened.items():
        seat = seats[seat_id]
        timeline = sorted(events, key=lambda e: (e['event_date'], int(e['event_sequence'])))
        for index, event in enumerate(timeline):
            if event['new_status'] not in ACTIVE_WIP:
                continue
            first = event['event_date']
            last_inclusive = date.fromisoformat(timeline[index + 1]['event_date']).toordinal() - 1 if (
                index + 1 < len(timeline)
            ) else date.fromisoformat(CUTOFF).toordinal()
            if date.fromisoformat(first).toordinal() > last_inclusive:
                continue
            for day in date_range(first, date.fromordinal(last_inclusive).isoformat()):
                owners = owner_on(assignments[seat_id], day)
                if len(owners) != 1:
                    ownership_missing.append((seat_id, day, len(owners)))
                for owner in owners:
                    key = (day, owner, seat['business_unit_id'])
                    wip[key] += 1
                    points[key] += role_points[seat['role_id']]
                    active_reqs[key].add(seat['requisition_id'])
    recruiters = [row['recruiter_id'] for row in tables['dim_recruiter']]
    units = [row['business_unit_id'] for row in tables['dim_business_unit']]
    expected = {}
    for day in calendar:
        for owner in recruiters:
            for unit in units:
                key = (day, owner, unit)
                expected[key] = {
                    'active_wip_seats': wip[key],
                    'active_workload_points': points[key],
                    'active_requisitions': len(active_reqs[key]),
                    'accepted_offer_throughput': accepted_counts[key],
                    'actual_starts': start_counts[key],
                }
    table = 'mart_recruiter_daily_workload'
    compare(results, table, tables[table], ('snapshot_date', 'recruiter_id', 'business_unit_id'), expected)
    results.violations('derive.workload.acceptance_owner', 'Each acceptance has a recorded event-day owner',
                       'fct_offer; fct_recruiter_assignment', ownerless_accepted)
    results.violations('derive.workload.historical_owner', 'Daily active workload has a unique primary owner',
                       'fct_seat_status_event; fct_recruiter_assignment', ownership_missing)


def check_snapshot_details(tables, results, seats, applications, assignments):
    snapshot = tables['mart_seat_snapshot']
    plans = index_by(tables['fct_requisition'], 'requisition_id')
    role_points = {r['role_id']: dec(r['workload_points_per_seat']) for r in tables['dim_role']}
    coverage = next((dec(row['assumption_value']) for row in tables['fct_planning_assumption']
                     if row['assumption_name'] == 'pipeline_coverage_target' and row['forecast_month'] == JULY), None)
    probability = next((dec(row['assumption_value']) for row in tables['fct_planning_assumption']
                        if row['assumption_name'] == 'late_stage_start_probability' and row['forecast_month'] == JULY), None)
    seat_rows = {}
    for seat_id, row in seats.items():
        owners = owner_on(assignments[seat_id], CUTOFF)
        pre_acceptance = row['seat_status_as_of'] in ACTIVE_WIP
        age = days_after(CUTOFF, plans[row['requisition_id']]['approval_date']) if pre_acceptance else None
        seat_rows[(seat_id, CUTOFF)] = {
            **{field: row[field] for field in ('requisition_id', 'business_unit_id', 'workload_group_id', 'role_id')},
            'recruiter_id': owners[0] if owners else None,
            'seat_status': row['seat_status_as_of'],
            'target_start_date': row['current_target_start_date'],
            'requisition_age_days': age,
            'days_until_target_start': days_after(row['current_target_start_date'], CUTOFF),
            'workload_points': role_points[row['role_id']] if pre_acceptance else 0,
            'coverage_target': coverage,
        }
    compare(results, 'mart_seat_snapshot', snapshot, ('seat_id', 'as_of_date'), seat_rows)
    results.violations('derive.pipeline.lineage', 'Pipeline inherits application and seat keys and model probability',
                       'mart_pipeline_snapshot', (
                           row['application_id'] for row in tables['mart_pipeline_snapshot']
                           if row['candidate_id'] != applications[row['application_id']]['candidate_id']
                           or row['seat_id'] != applications[row['application_id']]['seat_id']
                           or row['business_unit_id'] != seats[row['seat_id']]['business_unit_id']
                           or not value_matches(
                               probability if row['eligible_late_stage_flag'] == '1' else None,
                               row['assumed_july_start_probability'],
                           )
                           or not value_matches(seat_rows[(row['seat_id'], CUTOFF)]['recruiter_id'], row['recruiter_id'])
                       ))


def check_capacity_mart_details(tables, results, seats, assignments):
    group_rows = group_by(tables['mart_seat_snapshot'], 'workload_group_id')
    dim_groups = index_by(tables['dim_workload_group'], 'workload_group_id')
    roles = index_by(tables['dim_role'], 'role_id')
    allocation = {(row['scenario_id'], row['workload_group_id']): row['assigned_recruiter_id']
                  for row in tables['fct_scenario_allocation']}
    active_groups = {group: [row for row in rows if row['active_pre_acceptance_flag'] == '1']
                     for group, rows in group_rows.items()}
    expected = {}
    for gid, rows in active_groups.items():
        if not rows:
            continue
        role = roles[seats[rows[0]['seat_id']]['role_id']]
        reasons = {row['primary_risk_reason'] for row in rows}
        label = next(reason for reason in ('thin_pipeline', 'stage_delay', 'on_track')
                     if reason == 'on_track' or reason in reasons)
        expected[(gid, CUTOFF)] = {
            'business_unit_id': dim_groups[gid]['business_unit_id'],
            'july_due_seats': sum(int(row['july_due_flag']) for row in rows),
            'active_wip_seats': len(rows),
            'late_stage_candidates': sum(int(row['eligible_late_stage_candidates']) for row in rows),
            'at_risk_seats': sum(int(row['hiring_risk_flag']) for row in rows),
            'primary_risk_signal': label,
            'current_recruiter_id': owner_on(assignments[rows[0]['seat_id']], CUTOFF)[0],
            'proposed_recruiter_id': allocation.get(('balanced_allocation', gid)),
            'workload_points_per_seat': dec(role['workload_points_per_seat']),
            'expected_ttf_days': dec(role['expected_ttf_days']),
            'demand_points': sum(dec(row['workload_points']) for row in rows),
        }
    table = 'mart_capacity_workload_group'
    compare(results, table, tables[table], ('workload_group_id', 'as_of_date'), expected)
    capacity = {row['recruiter_id']: row for row in tables['fct_recruiter_capacity'] if row['capacity_month'] == JULY}
    scenarios = ('current_allocation', 'balanced_allocation')
    assumed = {r['assumption_name']: dec(r['assumption_value']) for r in tables['fct_planning_assumption']
               if r['forecast_month'] == JULY}
    expected_capacity = {}
    for rid, cap in capacity.items():
        effective = dec(cap['nominal_capacity_points']) * dec(cap['productive_availability_pct'])
        for scenario in scenarios:
            assigned_groups = [group for (gid, _), group in expected.items() if allocation.get((scenario, gid)) == rid]
            assigned_points = sum(group['demand_points'] for group in assigned_groups)
            assigned_wip = sum(group['active_wip_seats'] for group in assigned_groups)
            factor = min(1, ratio(effective, assigned_points)) if assigned_points else 1
            offer_capacity = sum(group['active_wip_seats'] * dec(factor) * assumed['planning_horizon_days']
                                 / group['expected_ttf_days'] for group in assigned_groups)
            expected_capacity[(rid, scenario, JULY)] = {
                'nominal_capacity_points': dec(cap['nominal_capacity_points']),
                'availability_pct': dec(cap['productive_availability_pct']),
                'effective_capacity_points': effective,
                'assigned_wip_seats': assigned_wip,
                'assigned_workload_points': assigned_points,
                'capacity_utilization': ratio(assigned_points, effective),
                'overload_points': max(0, assigned_points - effective),
                'spare_capacity_points': max(0, effective - assigned_points),
                'capacity_factor': factor,
                'effective_wip_seats': assigned_wip * dec(factor),
                'accepted_offer_capacity': offer_capacity,
                'start_capacity': offer_capacity * assumed['offer_to_start_yield'],
            }
    table = 'mart_recruiter_capacity_scenario'
    compare(results, table, tables[table], ('recruiter_id', 'scenario_id', 'forecast_month'), expected_capacity)


def check_future_mart(tables, results):
    demand = Counter((month(row['baseline_planned_start_date']), row['business_unit_id'])
                     for row in tables['fct_hiring_plan'] if row['plan_status'] == 'approved')
    forecast = tables['mart_hiring_forecast_monthly']
    expected = {}
    futures = [row for row in forecast if row['forecast_month'] > JULY]
    for row in tables['fct_future_forecast_input']:
        period, unit = row['forecast_month'], row['business_unit_id']
        seats_due = demand[(period, unit)]
        projected = dec(row['projected_late_stage_candidates'])
        probability = dec(row['assumed_start_probability'])
        uncapped_pipeline = projected * probability
        pipeline = min(uncapped_pipeline, seats_due)
        capacity = dec(row['projected_start_capacity'])
        constrained = min(seats_due, pipeline, capacity)
        # A display cap at demand does not create another independent constraint.
        binds = [name for name, value in (('demand', seats_due), ('pipeline', uncapped_pipeline), ('capacity', capacity))
                 if abs(value - constrained) <= NUMERIC_TOLERANCE]
        expected[(period, unit, 'h2_base_plan')] = {
            'approved_hiring_demand': seats_due,
            'observed_late_stage_candidates': None,
            'projected_late_stage_candidates': projected,
            'pipeline_coverage_ratio': ratio(projected, seats_due),
            'assumed_start_probability': probability,
            'pipeline_expected_starts': pipeline,
            'capacity_expected_starts': capacity,
            'constrained_expected_starts': constrained,
            'expected_hiring_gap': seats_due - constrained,
            'forecast_attainment_rate': ratio(constrained, seats_due),
            'observed_at_risk_seats': None,
            'binding_constraint': binds[0] if len(binds) == 1 else 'multiple',
            'forecast_method': 'top_down_planning',
        }
    table = 'mart_hiring_forecast_monthly'
    compare(results, table, futures, ('forecast_month', 'business_unit_id', 'scenario_id'), expected)
    july = [row for row in forecast if row['forecast_month'] == JULY]
    units = [row['business_unit_id'] for row in tables['dim_business_unit']]
    probability = next((dec(row['assumption_value']) for row in tables['fct_planning_assumption']
                        if row['assumption_name'] == 'late_stage_start_probability' and row['forecast_month'] == JULY), None)
    actual_july = {(row['business_unit_id'], row['scenario_id']): row for row in july}
    july_keys = {(unit, scenario) for unit in units for scenario in ('current_allocation', 'balanced_allocation')}
    results.violations('derive.july_scenarios.scope', 'July scenarios are alternative forecasts of the same four units',
                       table, sorted(july_keys ^ actual_july.keys()))
    violations = []
    for row in july:
        due = int(row['approved_hiring_demand'])
        pipe = dec(row['pipeline_expected_starts'])
        raw_candidates = row['observed_late_stage_candidates']
        uncapped_pipeline = int(raw_candidates) * probability if raw_candidates and probability is not None else pipe
        cap = dec(row['capacity_expected_starts'])
        fit = dec(row['constrained_expected_starts'])
        bound = min(due, pipe, cap)
        bindings = [name for name, val in (('demand', due), ('pipeline', uncapped_pipeline), ('capacity', cap))
                    if abs(val - bound) <= NUMERIC_TOLERANCE]
        for field, target in (
            ('projected_late_stage_candidates', None),
            ('pipeline_coverage_ratio', ratio(int(row['observed_late_stage_candidates']), due)
             if row['observed_late_stage_candidates'] else None),
            ('assumed_start_probability', probability),
            ('forecast_attainment_rate', ratio(fit, due)),
            ('constrained_expected_starts', bound),
            ('binding_constraint', bindings[0] if len(bindings) == 1 else 'multiple'),
            ('forecast_method', 'snapshot_capacity_heuristic'),
        ):
            if not value_matches(target, row[field]):
                violations.append((row['business_unit_id'], row['scenario_id'], field, target, row[field]))
    results.violations('derive.july_scenarios.definitions', 'July coverage, binding constraints and methods reconcile',
                       table, violations)


def check_marts(tables, results):
    seats = index_by(tables['fct_hiring_seat'], 'seat_id')
    applications = index_by(tables['fct_application'], 'application_id')
    employment = index_by(tables['fct_employment'], 'seat_id')
    stage_events = tables['fct_application_stage_event']
    assignments = group_by(tables['fct_recruiter_assignment'], 'seat_id')
    check_delivery(tables, results, seats, applications, employment)
    check_funnel(tables, results, seats, applications, stage_events)
    check_source(tables, results)
    check_daily_workload(tables, results, seats, assignments)
    check_snapshot_details(tables, results, seats, applications, assignments)
    check_capacity_mart_details(tables, results, seats, assignments)
    check_future_mart(tables, results)
