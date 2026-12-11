"""Generate observed active hiring work and the July capacity-model inputs."""

import calendar
import itertools
from collections import defaultdict
from datetime import date, timedelta
from random import Random


TABLES = (
    "dim_candidate",
    "fct_hiring_plan",
    "fct_requisition",
    "fct_hiring_seat",
    "fct_seat_status_event",
    "fct_recruiter_assignment",
    "fct_application",
    "fct_application_stage_event",
    "fct_interview",
    "fct_offer",
    "fct_recruiter_capacity",
    "fct_scenario_allocation",
    "fct_planning_assumption",
)

ASSUMPTION_NOTES = {
    "planning_horizon_days": ("days", "Normalized July planning horizon used in the Excel model"),
    "late_stage_start_probability": ("ratio", "Expected starts per candidate in the observed late-stage pool"),
    "offer_to_start_yield": ("ratio", "Long-run share of accepted offers reaching an actual start"),
    "pipeline_coverage_target": ("candidates_per_seat", "Eligible candidates required per upcoming hiring seat"),
    "time_to_fill_target_days": ("days", "Target calendar days from requisition approval to offer acceptance"),
    "offer_acceptance_target": ("ratio", "Target share of decided offers accepted"),
    "early_attrition_target": ("ratio", "Target share of eligible employees exiting within sixty days"),
    "hiring_attainment_target": ("ratio", "Target share of approved start demand delivered"),
    "urgent_risk_days_remaining": ("days", "Days remaining within which an overdue stage can threaten the commitment"),
}


def _candidate_trace(rng, stages, cutoff, current_stage, stage_age, delayed=False):
    stage_index = stages.index(current_stage)
    entry = cutoff - timedelta(days=stage_age)
    history = [(current_stage, entry)]
    for stage in reversed(stages[:stage_index]):
        entry -= timedelta(days=rng.randint(2, 5))
        history.append((stage, entry))
    return list(reversed(history)), delayed


def _seat_activity(rng, stages, cutoff, july, allocation, profiles):
    by_month = defaultdict(list)
    for day, profile in allocation["july_seats"]:
        target = july.replace(day=day)
        traces = [
            _candidate_trace(rng, stages, cutoff, stage, age, delayed=profile == "feedback_delay")
            for stage, age in profiles[profile]
        ]
        earlier_stages = ("applied", "screened", "interviewed")
        for _ in range(rng.randint(1, 3)):
            traces.append(_candidate_trace(rng, stages, cutoff, rng.choice(earlier_stages), rng.randint(1, 8)))
        by_month[july].append((target, traces))

    months = (("august_active", july.replace(month=8)), ("september_active", july.replace(month=9)))
    for key, month in months:
        for index in range(allocation[key]):
            target = month.replace(day=rng.randint(5, 27))
            choices = ("applied", "screened", "interviewed")
            if index == 0 and key == "august_active":
                choices += ("final_interview",)
            traces = [
                _candidate_trace(rng, stages, cutoff, rng.choice(choices), rng.randint(1, 9))
                for _ in range(rng.randint(0, 3))
            ]
            by_month[month].append((target, traces))
    return by_month.values()


def _append_candidate(tables, rng, counter, seat, role, locations, sources, cutoff, trace, delayed_mode):
    candidate_id = f"ACT-CAND-{counter:04d}"
    application_id = f"ACT-APP-{counter:04d}"
    first_seen = trace[0][1].isoformat()
    last_stage = trace[-1][0]
    location = seat["location_id"] if rng.random() < 0.75 else rng.choice(locations)
    source = rng.choices(sources, weights=(36, 24, 30, 10))[0]
    tables["dim_candidate"].append({
        "candidate_id": candidate_id,
        "candidate_reference": f"Candidate ACT-{counter:04d}",
        "location_id": location,
        "experience_band": rng.choice(("0_2", "3_5", "6_10", "10_plus", "unknown")),
        "first_seen_date": first_seen,
    })
    tables["fct_application"].append({
        "application_id": application_id,
        "candidate_id": candidate_id,
        "seat_id": seat["seat_id"],
        "requisition_id": seat["requisition_id"],
        "source_id": source,
        "application_date": first_seen,
        "current_stage_id": last_stage,
        "application_status_as_of": "active",
        "application_close_date": None,
        "fallout_reason": None,
        "as_of_date": cutoff.isoformat(),
    })
    for position, (stage, entry) in enumerate(trace, 1):
        is_latest = position == len(trace)
        expiry = None if is_latest else trace[position][1]
        tables["fct_application_stage_event"].append({
            "stage_event_id": f"ACT-STG-{counter:04d}-{position:02d}",
            "application_id": application_id,
            "stage_id": stage,
            "stage_entry_date": entry.isoformat(),
            "stage_exit_date": expiry.isoformat() if expiry else None,
            "event_sequence": position,
            "stage_outcome": "active" if is_latest else "progressed",
        })
        if stage in {"interviewed", "final_interview"}:
            is_final = stage == "final_interview"
            feedback = min(entry + timedelta(days=rng.randint(1, 2)), cutoff)
            if delayed_mode and is_final:
                feedback = None if delayed_mode == "pending" else entry + timedelta(days=9)
            interview_type = "technical" if seat["business_unit_id"] == "ENG" else "hiring_manager"
            tables["fct_interview"].append({
                "interview_id": f"ACT-IV-{counter:04d}-{position:02d}",
                "application_id": application_id,
                "interview_round": 2 if is_final else 1,
                "interview_type": "final" if is_final else interview_type,
                "scheduled_date": entry.isoformat(),
                "completed_date": entry.isoformat(),
                "interview_status": "completed",
                "interview_outcome": "pass" if feedback else "pending_feedback",
                "feedback_date": feedback.isoformat() if feedback else None,
            })
    if last_stage == "offer_extended":
        tables["fct_offer"].append({
            "offer_id": f"ACT-OFF-{counter:04d}",
            "application_id": application_id,
            "offer_extended_date": trace[-1][1].isoformat(),
            "offer_response_date": None,
            "offer_response_status": "pending",
            "offer_decline_reason": None,
            "offered_annual_salary": role["annual_salary_reference"] + rng.randint(-30, 50) * 100,
            "currency_code": role["currency_code"],
            "expected_start_date": seat["current_target_start_date"],
            "fulfillment_status": "not_applicable",
            "fulfillment_event_date": None,
            "rescission_reason": None,
        })


def _append_seat_history(tables, index, seat, open_date, progressed, eligible_recruiters):
    original_target = seat["original_target_start_date"]
    current_target = seat["current_target_start_date"]
    events = [(open_date, "status_change", None, "open", original_target, "requisition_opened")]
    if current_target != original_target:
        date_after_open = open_date + timedelta(days=1)
        events.append((date_after_open, "target_date_change", "open", "open", current_target, "team_start_alignment"))
    if progressed:
        events.append((progressed, "status_change", "open", "in_progress", current_target, "candidate_screening"))
    for sequence, (day, kind, before, after, target, reason) in enumerate(events, 1):
        tables["fct_seat_status_event"].append({
            "seat_event_id": f"ACT-EVT-{index:04d}-{sequence:02d}",
            "seat_id": seat["seat_id"],
            "event_date": day.isoformat(),
            "event_sequence": sequence,
            "event_type": kind,
            "previous_status": before,
            "new_status": after,
            "target_start_date_after": target,
            "event_reason": reason,
        })

    current_owner = seat["current_recruiter_id"]
    other_owners = [recruiter for recruiter in eligible_recruiters if recruiter != current_owner]
    intervals = [(current_owner, open_date, None, "initial_assignment")]
    if index % 7 == 0 and other_owners:
        transfer_date = open_date + timedelta(days=8)
        initial_owner = other_owners[index % len(other_owners)]
        intervals = [
            (initial_owner, open_date, transfer_date, "initial_assignment"),
            (current_owner, transfer_date, None, "workload_transfer"),
        ]
    for sequence, (recruiter, start, end, reason) in enumerate(intervals, 1):
        tables["fct_recruiter_assignment"].append({
            "assignment_id": f"ACT-ASN-{index:04d}-{sequence:02d}",
            "seat_id": seat["seat_id"],
            "recruiter_id": recruiter,
            "assignment_start_date": start.isoformat(),
            "assignment_end_date": end.isoformat() if end else None,
            "assignment_reason": reason,
            "is_primary_owner": 1,
        })


def _capacity_rows(rng, config, dimensions, cutoff, july):
    months = [date.fromisoformat(row["date"]) for row in dimensions["dim_date"] if row["date"].endswith("-01")]
    for month in months:
        month_end = month.replace(day=calendar.monthrange(month.year, month.month)[1])
        workdays = sum(
            month.replace(day=day).weekday() < 5
            for day in range(1, month_end.day + 1)
        )
        observed = month_end <= cutoff
        for recruiter in dimensions["dim_recruiter"]:
            leave = rng.choice((0.0, 0.5, 1.0, 1.5, 2.0, 3.0))
            non_recruiting_days = rng.choice((2.0, 2.5, 3.0, 3.5, 4.0))
            availability = (workdays - leave - non_recruiting_days) / workdays
            if month == july:
                availability = config["july_productive_availability_pct"]
            nominal = recruiter["nominal_capacity_points"]
            yield {
                "recruiter_id": recruiter["recruiter_id"],
                "capacity_month": month.isoformat(),
                "nominal_capacity_points": nominal,
                "scheduled_work_days": workdays,
                "leave_days": leave,
                "productive_availability_pct": availability,
                "effective_capacity_points": nominal * availability,
                "capacity_record_type": "historical_actual" if observed else "planning_assumption",
                "known_as_of_date": (month_end if observed else cutoff).isoformat(),
            }


def _append_planning(tables, rng, config, dimensions, snapshot, cutoff, july):
    tables["fct_recruiter_capacity"].extend(_capacity_rows(rng, config, dimensions, cutoff, july))

    for group, allocation in snapshot["group_allocations"].items():
        for scenario, owner_key in (("current_allocation", "current_owner"), ("balanced_allocation", "balanced_owner")):
            description = "Observed seat ownership on June 30"
            if scenario == "balanced_allocation":
                description = "Hypothetical transfer of SAL-B from Recruiter 1 to Recruiter 6"
            tables["fct_scenario_allocation"].append({
                "scenario_id": scenario,
                "workload_group_id": group,
                "assigned_recruiter_id": allocation[owner_key],
                "scenario_as_of_date": cutoff.isoformat(),
                "forecast_month": july.isoformat(),
                "scenario_description": description,
            })

    for name, value in config["july_illustrative_assumptions"].items():
        unit, rationale = ASSUMPTION_NOTES[name]
        tables["fct_planning_assumption"].append({
            "assumption_name": name,
            "forecast_month": july.isoformat(),
            "assumption_value": value,
            "unit": unit,
            "known_as_of_date": cutoff.isoformat(),
            "rationale": rationale,
            "assumption_type": "illustrative",
        })


def build_active(config, dimensions, quotas):
    """Return the June 30 active cohort and six recruiters' planning and capacity facts."""
    tables = {name: [] for name in TABLES}
    rng = Random(config["seed"])
    cutoff = date.fromisoformat(config["as_of_date"])
    july = date.fromisoformat(config["july_forecast_start"])
    snapshot = quotas["july_snapshot"]
    stages = [row["stage_id"] for row in sorted(dimensions["dim_stage"], key=lambda row: row["stage_order"])]
    locations = [row["location_id"] for row in dimensions["dim_location"]]
    sources = quotas["source_order"]
    roles_by_unit = defaultdict(list)
    for role in dimensions["dim_role"]:
        roles_by_unit[role["business_unit_id"]].append(role)
    eligible_by_unit = defaultdict(list)
    for skill in dimensions["dim_recruiter_skill"]:
        if skill["is_eligible_for_assignment"]:
            eligible_by_unit[skill["business_unit_id"]].append(skill["recruiter_id"])

    requisition_ids, seat_ids, candidate_ids = itertools.count(1), itertools.count(1), itertools.count(1)
    for group, allocation in snapshot["group_allocations"].items():
        unit = allocation["business_unit_id"]
        activity_by_month = _seat_activity(rng, stages, cutoff, july, allocation, snapshot["late_stage_candidate_profiles"])
        for activity in activity_by_month:
            for offset in range(0, len(activity), 2):
                seats = activity[offset:offset + 2]
                requisition_number = next(requisition_ids)
                requisition_id = f"ACT-REQ-{requisition_number:04d}"
                role = roles_by_unit[unit][(requisition_number - 1) % len(roles_by_unit[unit])]
                demand_type = rng.choice(("growth", "growth", "growth", "backfill", "replacement"))
                location = rng.choice(locations)
                earliest_entry = min((trace[0][1] for _, traces in seats for trace, _ in traces), default=cutoff)
                open_date = min(earliest_entry - timedelta(days=3), cutoff - timedelta(days=rng.randint(22, 91)))
                approval_date = open_date - timedelta(days=rng.randint(1, 5))
                requested_date = approval_date - timedelta(days=rng.randint(2, 9))
                statuses = []
                for seat_number, (target, traces) in enumerate(seats, 1):
                    index = next(seat_ids)
                    original_target = target
                    if index % 5 == 0:
                        original_target = target.replace(day=target.day - 2)
                    progressed = min((trace[1][1] for trace, _ in traces if len(trace) > 1), default=None)
                    status = "in_progress" if progressed else "open"
                    statuses.append(status)
                    business_keys = {"business_unit_id": unit, "role_id": role["role_id"], "location_id": location}
                    plan_seat_id = f"ACT-PLAN-{index:04d}"
                    tables["fct_hiring_plan"].append({
                        "plan_seat_id": plan_seat_id,
                        **business_keys,
                        "plan_published_date": (requested_date - timedelta(days=rng.randint(3, 12))).isoformat(),
                        "baseline_planned_start_date": original_target.isoformat(),
                        "plan_status": "approved",
                        "demand_type": demand_type,
                        "approved_fte": 1,
                        "annual_salary_budget": role["annual_salary_reference"],
                        "currency_code": role["currency_code"],
                    })
                    seat = {
                        "seat_id": f"ACT-SEAT-{index:04d}",
                        "requisition_id": requisition_id,
                        "plan_seat_id": plan_seat_id,
                        **business_keys,
                        "workload_group_id": group,
                        "seat_number": seat_number,
                        "original_target_start_date": original_target.isoformat(),
                        "current_target_start_date": target.isoformat(),
                        "seat_status_as_of": status,
                        "current_recruiter_id": allocation["current_owner"],
                        "actual_start_date": None,
                        "cancellation_date": None,
                        "cancellation_reason": None,
                        "as_of_date": cutoff.isoformat(),
                    }
                    tables["fct_hiring_seat"].append(seat)
                    _append_seat_history(tables, index, seat, open_date, progressed, eligible_by_unit[unit])
                    delayed_modes = iter(("received_late", "pending"))
                    for trace, delayed in traces:
                        delayed_mode = next(delayed_modes) if delayed else None
                        _append_candidate(tables, rng, next(candidate_ids), seat, role, locations, sources, cutoff, trace, delayed_mode)

                tables["fct_requisition"].append({
                    "requisition_id": requisition_id,
                    "business_unit_id": unit,
                    "role_id": role["role_id"],
                    "location_id": location,
                    "requisition_title": role["job_title"],
                    "planned_release_date": None,
                    "requested_date": requested_date.isoformat(),
                    "approval_date": approval_date.isoformat(),
                    "open_date": open_date.isoformat(),
                    "close_date": None,
                    "authorized_seat_count": len(seats),
                    "requisition_status_as_of": "in_progress" if "in_progress" in statuses else "open",
                    "priority": rng.choice(("standard", "high", "high", "critical")),
                    "requisition_type": demand_type,
                    "hiring_manager_id": f"ACT-MGR-{unit}-{(requisition_number - 1) % 4 + 1:02d}",
                    "closure_reason": None,
                    "as_of_date": cutoff.isoformat(),
                })

    _append_planning(tables, rng, config, dimensions, snapshot, cutoff, july)
    return tables
