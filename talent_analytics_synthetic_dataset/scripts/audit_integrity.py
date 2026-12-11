"""Verify temporal and referential facts independently of generation."""

from collections import Counter, defaultdict
from datetime import date, timedelta

from validate_data import ACTIVE_WIP, CUTOFF, JULY, START, dec, group_by, index_by


ASSIGNMENT_STATES = ACTIVE_WIP | {'on_hold', 'offer_accepted'}
STATUS_EDGES = {
    'planned': {'open', 'in_progress'},
    'open': {'in_progress', 'on_hold', 'offer_accepted', 'filled', 'cancelled'},
    'in_progress': {'open', 'on_hold', 'offer_accepted', 'filled', 'cancelled'},
    'on_hold': {'open', 'in_progress', 'cancelled'},
    'offer_accepted': {'in_progress', 'open', 'filled', 'cancelled'},
    'filled': set(),
    'cancelled': set(),
}


def date_range(start, end):
    day = date.fromisoformat(start)
    stop = date.fromisoformat(end)
    while day <= stop:
        yield day.isoformat()
        day += timedelta(days=1)


def same(left, right, names):
    return all(left[field] == right[field] for field in names.split())


def owner_on(rows, day):
    return [
        row['recruiter_id'] for row in rows
        if row['is_primary_owner'] == '1' and row['assignment_start_date'] <= day
        and (not row['assignment_end_date'] or day < row['assignment_end_date'])
    ]


def check_requisition_lineage(tables, results):
    reqs = index_by(tables['fct_requisition'], 'requisition_id')
    seats = tables['fct_hiring_seat']
    plans = index_by(tables['fct_hiring_plan'], 'plan_seat_id')
    group = index_by(tables['dim_workload_group'], 'workload_group_id')
    roles = index_by(tables['dim_role'], 'role_id')
    seats_by_req = group_by(seats, 'requisition_id')
    req_failures = defaultdict(list)
    for key, req in reqs.items():
        children = seats_by_req[key]
        statuses = {child['seat_status_as_of'] for child in children}
        status = req['requisition_status_as_of']
        if not children or int(req['authorized_seat_count']) != len(children):
            req_failures['span'].append(key)
        seat_numbers = sorted(int(child['seat_number']) for child in children)
        if seat_numbers != list(range(1, len(children) + 1)):
            req_failures['seat_numbers'].append(key)
        chronology = [req[k] for k in ('requested_date', 'approval_date', 'open_date', 'close_date') if req[k]]
        if chronology != sorted(chronology) or req['open_date'] and not req['approval_date']:
            req_failures['chronology'].append(key)
        terminal = status in {'filled', 'cancelled', 'closed_partial'}
        if bool(req['close_date']) != terminal:
            req_failures['closure'].append(key)
        if status == 'planned':
            consistent = statuses == {'planned'}
            target_floor = min((child['current_target_start_date'] for child in children), default='')
            if chronology or not CUTOFF < req['planned_release_date'] <= target_floor:
                req_failures['planned_dates'].append(key)
        elif status in {'filled', 'cancelled'}:
            consistent = statuses == {status}
        elif status == 'closed_partial':
            consistent = statuses == {'filled', 'cancelled'}
        elif status == 'on_hold':
            consistent = 'on_hold' in statuses and statuses <= {'on_hold', 'filled', 'cancelled'}
        else:
            consistent = 'planned' not in statuses and bool(statuses & (ACTIVE_WIP | {'offer_accepted'}))
        if not consistent:
            req_failures['statuses'].append((key, status, sorted(statuses)))
        if req['business_unit_id'] != roles[req['role_id']]['business_unit_id']:
            req_failures['role_unit'].append(key)
    for name, description in (
        ('span', 'Authorized seats reconcile to requisition seat records'),
        ('seat_numbers', 'Seat numbers are contiguous and unique within each requisition'),
        ('chronology', 'Requisition request, approval, opening and closure are chronological'),
        ('closure', 'Requisition actual closure dates occur only on terminal requisitions'),
        ('planned_dates', 'Planned requisitions have only future planning dates'),
        ('statuses', 'Requisition and associated seat statuses are logically consistent'),
        ('role_unit', 'Requisition role and business unit agree'),
    ):
        results.violations(f'integrity.req.{name}', description, 'fct_requisition; fct_hiring_seat',
                           req_failures[name])
    results.check('integrity.req.single_and_multi', 'Both one-seat and multi-seat requisitions exist',
                  'fct_requisition', True, {1} < {len(rows) for rows in seats_by_req.values()})
    results.violations('integrity.seat.redundant_fks', 'Seat unit, role and location match linked parents',
                       'fct_hiring_seat; fct_hiring_plan; fct_requisition', (
                           seat['seat_id'] for seat in seats
                           if not same(seat, reqs[seat['requisition_id']], 'business_unit_id role_id location_id')
                           or not same(seat, plans[seat['plan_seat_id']], 'business_unit_id role_id location_id')
                           or not same(seat, group[seat['workload_group_id']], 'business_unit_id')
                           or not same(seat, roles[seat['role_id']], 'business_unit_id')
                       ))
    results.violations('integrity.seat.baseline', 'Original seat commitment agrees with the frozen Finance plan',
                       'fct_hiring_seat; fct_hiring_plan', (
                           row['seat_id'] for row in seats if row['original_target_start_date']
                           != plans[row['plan_seat_id']]['baseline_planned_start_date']
                       ))
    results.violations('integrity.plan.missing_seat', 'All Finance plan requirements have a linked seat',
                       'fct_hiring_plan; fct_hiring_seat', plans.keys() - {s['plan_seat_id'] for s in seats})
    results.violations('integrity.plan.record', 'Planning information is known by cutoff and FTE equals one',
                       'fct_hiring_plan', (
                           row['plan_seat_id'] for row in plans.values() if dec(row['approved_fte']) != 1
                           or row['plan_published_date'] > row['baseline_planned_start_date']
                       ))
    return reqs


def check_seat_history(tables, results, reqs):
    events = group_by(tables['fct_seat_status_event'], 'seat_id')
    applications = group_by(tables['fct_application'], 'seat_id')
    employment = group_by(tables['fct_employment'], 'seat_id')
    assignments = group_by(tables['fct_recruiter_assignment'], 'seat_id')
    eligible = {(row['recruiter_id'], row['business_unit_id']) for row in tables['dim_recruiter_skill']
                if row['is_eligible_for_assignment'] == '1'}
    errors = defaultdict(list)
    for row in tables['fct_hiring_seat']:
        key, state = row['seat_id'], row['seat_status_as_of']
        req = reqs[row['requisition_id']]
        timeline = sorted(events[key], key=lambda item: int(item['event_sequence']))
        ownership = sorted(assignments[key], key=lambda item: item['assignment_start_date'])
        employees = employment[key]
        if state == 'planned':
            if (timeline or ownership or applications[key] or employees or row['current_recruiter_id']
                    or row['actual_start_date'] or row['cancellation_date'] or row['cancellation_reason']
                    or row['current_target_start_date'] <= CUTOFF or req['requisition_status_as_of'] != 'planned'):
                errors['strict_plan'].append(key)
        elif not timeline or not req['open_date'] or timeline[0]['event_date'] < req['open_date']:
            errors['activation'].append(key)
        if timeline:
            sequences = [int(e['event_sequence']) for e in timeline]
            timeline_days = [e['event_date'] for e in timeline]
            if sequences != list(range(1, len(timeline) + 1)) or timeline_days != sorted(timeline_days):
                errors['sequence'].append(key)
            latest = timeline[-1]
            if state != latest['new_status'] or row['current_target_start_date'] != latest['target_start_date_after']:
                errors['snapshot'].append(key)
            previous = None
            for event in timeline:
                before, after = event['previous_status'], event['new_status']
                if previous is None:
                    valid = before in {'', 'planned'} and after in ACTIVE_WIP and event['event_type'] == 'status_change'
                elif event['event_type'] == 'status_change':
                    valid = before == previous['new_status'] and after in STATUS_EDGES[before]
                else:
                    valid = (
                        before == previous['new_status'] == after
                        and after not in {'filled', 'cancelled'}
                        and event['target_start_date_after'] != previous['target_start_date_after']
                    )
                if not valid:
                    errors['transition'].append(event['seat_event_id'])
                previous = event
            last_cancel = next((e for e in reversed(timeline) if e['new_status'] == 'cancelled'), None)
            if last_cancel and row['cancellation_date'] != last_cancel['event_date']:
                errors['cancel_date'].append(key)
            if state == 'filled' and row['actual_start_date'] != latest['event_date']:
                errors['start_date'].append(key)
        if state == 'filled':
            if len(employees) != 1 or row['actual_start_date'] != employees[0]['actual_start_date']:
                errors['employment'].append(key)
        elif employees or row['actual_start_date']:
            errors['employment'].append(key)
        if (state == 'cancelled') != bool(row['cancellation_date']):
            errors['cancel_date'].append(key)
        now = owner_on(ownership, CUTOFF)
        if len(now) > 1 or (state in ACTIVE_WIP and len(now) != 1) or (
            (now or row['current_recruiter_id']) and now != [row['current_recruiter_id']]
        ):
            errors['owner'].append(key)
        previous = None
        for interval in ownership:
            start, end = interval['assignment_start_date'], interval['assignment_end_date']
            if end and start >= end or previous and (
                not previous['assignment_end_date'] or previous['assignment_end_date'] > start
            ):
                errors['assignment_dates'].append(interval['assignment_id'])
            if (interval['recruiter_id'], row['business_unit_id']) not in eligible:
                errors['assignment_skill'].append(interval['assignment_id'])
            previous = interval

    for identifier, note in (
        ('strict_plan', 'Planned seats have no actual activity, ownership, or starts'),
        ('activation', 'Observed seat histories begin on or after requisition activation'),
        ('sequence', 'Seat events use chronological, consecutive sequence numbers'),
        ('transition', 'Lifecycle changes obey allowed edges and preserve prior status'),
        ('snapshot', 'Latest event reproduces seat status and current commitment'),
        ('employment', 'A filled seat has exactly one actual start and other seats have none'),
        ('start_date', 'The filled event agrees with the actual start date'),
        ('cancel_date', 'Seat cancellation dates agree with cancellation state and event'),
        ('owner', 'Snapshot recruiter agrees with recorded primary ownership interval'),
        ('assignment_dates', 'Assignment intervals are nonempty, chronological and do not overlap'),
        ('assignment_skill', 'Actual owners are eligible for the business unit'),
    ):
        results.violations(f'integrity.seat.{identifier}', note,
                           'fct_hiring_seat; fct_seat_status_event; fct_recruiter_assignment',
                           errors[identifier])
    group_lookup = index_by(tables['dim_workload_group'], 'workload_group_id')
    results.violations('integrity.scenario.skill', 'Proposed owners are eligible for the business unit',
                       'fct_scenario_allocation; dim_recruiter_skill', (
                           (row['scenario_id'], row['workload_group_id']) for row in tables['fct_scenario_allocation']
                           if (row['assigned_recruiter_id'],
                               group_lookup[row['workload_group_id']]['business_unit_id']) not in eligible
                       ))


def check_recruiting_events(tables, results, reqs):
    seats = index_by(tables['fct_hiring_seat'], 'seat_id')
    apps = index_by(tables['fct_application'], 'application_id')
    stages = index_by(tables['dim_stage'], 'stage_id')
    collections = group_by(tables['fct_application_stage_event'], 'application_id')
    offers = index_by(tables['fct_offer'], 'offer_id')
    offer_by_app = index_by(tables['fct_offer'], 'application_id')
    errors = defaultdict(list)
    stage_days = {}
    first_activity = {}
    for app_id, app in apps.items():
        seat = seats[app['seat_id']]
        req = reqs[app['requisition_id']]
        submitted, closed = app['application_date'], app['application_close_date']
        app_state = app['application_status_as_of']
        if app['requisition_id'] != seat['requisition_id']:
            errors['application_parent'].append(app_id)
        if not req['open_date'] or submitted < req['open_date'] or (closed and closed < submitted):
            errors['application_dates'].append(app_id)
        if bool(closed) == (app_state == 'active'):
            errors['application_close'].append(app_id)
        first_activity[app['candidate_id']] = min(first_activity.get(app['candidate_id'], submitted), submitted)
        history = sorted(collections[app_id], key=lambda e: int(e['event_sequence']))
        if not history:
            errors['stage_presence'].append(app_id)
            continue
        first, last = history[0], history[-1]
        if stages[first['stage_id']]['stage_name'] != 'applied' or first['stage_entry_date'] != submitted:
            errors['stage_first'].append(app_id)
        if last['stage_id'] != app['current_stage_id'] or (last['stage_outcome'] == 'active') != (app_state == 'active'):
            errors['stage_latest'].append(app_id)
        sequences = [int(e['event_sequence']) for e in history]
        if sequences != list(range(1, len(history) + 1)):
            errors['stage_sequence'].append(app_id)
        previous = None
        seen = {}
        for event in history:
            entered, exited = event['stage_entry_date'], event['stage_exit_date']
            name = stages[event['stage_id']]['stage_name']
            stage_order = int(stages[event['stage_id']]['stage_order'])
            reversed_dates = (
                bool(exited and exited < entered) or entered < submitted
                or bool(closed and (entered > closed or exited and exited > closed))
                or bool(previous and (entered < previous['stage_entry_date']
                                      or previous['stage_exit_date'] and entered < previous['stage_exit_date']))
            )
            wrong_order = previous and stage_order < int(stages[previous['stage_id']]['stage_order'])
            needs_prerequisite = (
                name == 'interviewed' and 'screened' not in seen
                or name == 'offer_accepted' and 'offer_extended' not in seen
            )
            if reversed_dates or wrong_order or needs_prerequisite:
                errors['stage_sequence'].append(event['stage_event_id'])
            if event['stage_outcome'] == 'active' and (exited or event is not last):
                errors['stage_active'].append(event['stage_event_id'])
            seen.setdefault(name, entered)
            previous = event
        stage_days[app_id] = seen
        offer = offer_by_app.get(app_id)
        if app_state in {'offer_declined', 'offer_accepted'} and (
            not offer or offer['offer_response_status'] != app_state.removeprefix('offer_')
        ):
            errors['offer_application_status'].append(app_id)
    for person in tables['dim_candidate']:
        if person['first_seen_date'] != first_activity.get(person['candidate_id']):
            errors['candidate_first_seen'].append(person['candidate_id'])
    for interview in tables['fct_interview']:
        app = apps[interview['application_id']]
        complete, feedback = interview['completed_date'], interview['feedback_date']
        scheduled = interview['scheduled_date']
        observed = interview['interview_status'] == 'completed'
        if bool(complete) != observed or scheduled < app['application_date'] or (
            complete and complete < app['application_date']
        ) or (feedback and (not complete or feedback < complete)):
            errors['interview_dates'].append(interview['interview_id'])
    valid_claims = Counter()
    employed = index_by(tables['fct_employment'], 'offer_id')
    for offer_id, offer in offers.items():
        app_id = offer['application_id']
        app = apps[app_id]
        response, response_day = offer['offer_response_status'], offer['offer_response_date']
        fulfill, fulfill_day = offer['fulfillment_status'], offer['fulfillment_event_date']
        extended = offer['offer_extended_date']
        stage_dates = stage_days.get(app_id, {})
        if not (
            stage_dates.get('interviewed', '9999-12-31') <= extended
            and stage_dates.get('offer_extended', '9999-12-31') <= extended
        ) or (response_day and response_day < extended) or extended < app['application_date']:
            errors['offer_dates'].append(offer_id)
        if (response in {'accepted', 'declined'} and not response_day) or (
            response == 'pending' and response_day
        ):
            errors['offer_response'].append(offer_id)
        if response == 'accepted':
            if stage_dates.get('offer_accepted', '9999-12-31') != response_day or (
                app['application_status_as_of'] != 'offer_accepted'
            ):
                errors['offer_application_status'].append(offer_id)
            if fulfill in {'started', 'pending_start'}:
                valid_claims[app['seat_id']] += 1
            if fulfill == 'not_applicable':
                errors['offer_fulfillment'].append(offer_id)
        elif fulfill != 'not_applicable':
            errors['offer_fulfillment'].append(offer_id)
        if fulfill in {'started', 'candidate_withdrew', 'rescinded'} and (
            not fulfill_day or not response_day or fulfill_day < response_day
        ) or (fulfill_day and fulfill not in {'started', 'candidate_withdrew', 'rescinded'}):
            errors['offer_fulfillment'].append(offer_id)
        if fulfill == 'started':
            if offer_id not in employed or employed[offer_id]['actual_start_date'] != fulfill_day:
                errors['offer_employment'].append(offer_id)
        elif offer_id in employed:
            errors['offer_employment'].append(offer_id)
    for seat_id, count in valid_claims.items():
        if count != 1 or seats[seat_id]['seat_status_as_of'] not in {'filled', 'offer_accepted'}:
            errors['accepted_seats'].append(seat_id)
    for seat_id, seat in seats.items():
        if seat['seat_status_as_of'] == 'offer_accepted' and valid_claims[seat_id] != 1:
            errors['accepted_seats'].append(seat_id)
    for employee in employed.values():
        offer, app = offers[employee['offer_id']], apps[employee['application_id']]
        seat = seats[employee['seat_id']]
        start, exit_ = employee['actual_start_date'], employee['actual_exit_date']
        if offer['offer_response_status'] != 'accepted' or not offer['offer_response_date'] or (
            start < offer['offer_response_date']
        ) or (exit_ and exit_ <= start) or bool(exit_) != (employee['employment_status_as_of'] == 'terminated'):
            errors['employment_dates'].append(employee['employment_id'])
        if not same(employee, offer, 'application_id') or not same(employee, app, 'seat_id source_id candidate_id') or (
            not same(employee, seat, 'business_unit_id role_id location_id')
        ):
            errors['employment_lineage'].append(employee['employment_id'])

    for identifier, description, affected_table in (
        ('application_parent', 'Application matches the seat parent requisition', 'fct_application'),
        ('application_dates', 'Applications start after requisition activation and close chronologically', 'fct_application'),
        ('application_close', 'Closed applications have close dates and active applications do not', 'fct_application'),
        ('candidate_first_seen', 'Candidate first seen is the earliest observed candidate application', 'dim_candidate'),
        ('stage_presence', 'Every application has observed stage history', 'fct_application_stage_event'),
        ('stage_first', 'The first observed stage is application submission', 'fct_application_stage_event'),
        ('stage_latest', 'The most recent stage reflects application as-of state', 'fct_application_stage_event'),
        ('stage_sequence', 'Stage ordering and chronology agree with application and terminal bounds',
         'fct_application_stage_event'),
        ('stage_active', 'An active stage is latest and has no end date', 'fct_application_stage_event'),
        ('interview_dates', 'Interview dates and statuses are coherent with application chronology', 'fct_interview'),
        ('offer_dates', 'Offer issuance follows interviewing and response follows issuance', 'fct_offer'),
        ('offer_response', 'Accepted and declined offers have response dates and pending offers do not', 'fct_offer'),
        ('offer_fulfillment', 'Only accepted offers have valid downstream fulfillment activity', 'fct_offer'),
        ('offer_application_status', 'Application outcome and observed stages agree with offer response',
         'fct_application; fct_offer'),
        ('offer_employment', 'Employment starts only from a started accepted offer', 'fct_offer; fct_employment'),
        ('accepted_seats', 'Seat has at most one valid acceptance and pending seat has one valid acceptance',
         'fct_hiring_seat; fct_offer'),
        ('employment_dates', 'Employment follows acceptance and exit follows start', 'fct_employment'),
        ('employment_lineage', 'Employment application, offer, candidate, seat, source and organization agree',
         'fct_employment'),
    ):
        results.violations(f'integrity.event.{identifier}', description, affected_table, errors[identifier])


def check_capacity_records(tables, results):
    recruiters = {r['recruiter_id'] for r in tables['dim_recruiter']}
    month_keys = {f'{year}-{month:02}-01' for year in (2025, 2026) for month in range(1, 13)}
    capacity = tables['fct_recruiter_capacity']
    keys = {(row['recruiter_id'], row['capacity_month']) for row in capacity}
    results.violations('integrity.capacity.coverage', 'Monthly capacity covers six recruiters × 24 months exactly',
                       'fct_recruiter_capacity', keys ^ {(rid, mon) for rid in recruiters for mon in month_keys})
    results.violations('integrity.capacity.calculation', 'Effective points equal nominal points times availability',
                       'fct_recruiter_capacity', (
                           (r['recruiter_id'], r['capacity_month']) for r in capacity
                           if abs(dec(r['effective_capacity_points']) - dec(r['nominal_capacity_points'])
                                  * dec(r['productive_availability_pct'])) > dec('0.000000001')
                       ))
    results.violations('integrity.capacity.planning_type', 'Future capacity records are planning assumptions',
                       'fct_recruiter_capacity', (
                           (r['recruiter_id'], r['capacity_month']) for r in capacity
                           if r['capacity_month'] >= JULY and r['capacity_record_type'] != 'planning_assumption'
                       ))
    business_units = {r['business_unit_id'] for r in tables['dim_business_unit']}
    expected = {(unit, f'2026-{month:02}-01') for unit in business_units for month in range(8, 13)}
    future = tables['fct_future_forecast_input']
    seen = {(row['business_unit_id'], row['forecast_month']) for row in future}
    results.violations('integrity.future_inputs.coverage', 'Aggregate forecast inputs cover every unit Aug–Dec',
                       'fct_future_forecast_input', expected ^ seen)
    results.violations('integrity.assumptions.as_of', 'July assumptions carry the fixed as-of date',
                       'fct_planning_assumption', (
                           row['assumption_name'] for row in tables['fct_planning_assumption']
                           if row['forecast_month'] == JULY and row['known_as_of_date'] != CUTOFF
                       ))


def check_integrity(tables, results):
    reqs = check_requisition_lineage(tables, results)
    check_seat_history(tables, results, reqs)
    check_recruiting_events(tables, results, reqs)
    check_capacity_records(tables, results)
