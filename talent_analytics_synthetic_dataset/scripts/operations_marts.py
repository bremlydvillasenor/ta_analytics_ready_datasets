"""Build the June 30 operational snapshot, capacity scenarios, and H2 forecast."""

from collections import Counter, defaultdict
from datetime import date
from math import isclose


ACTIVE_SEAT_STATUSES = {"open", "in_progress"}
JULY_SCENARIOS = ("current_allocation", "balanced_allocation")


def _latest_at_cutoff(rows, key, event_date, cutoff):
    latest = {}
    for row in rows:
        if row[event_date] > cutoff:
            continue
        identity = row[key]
        previous = latest.get(identity)
        if previous is None or (row[event_date], row["event_sequence"]) > (
            previous[event_date], previous["event_sequence"]
        ):
            latest[identity] = row
    return latest


def _primary_recruiters(assignments, cutoff):
    recruiters = {}
    for row in assignments:
        start = row["assignment_start_date"]
        end = row["assignment_end_date"]
        if not row["is_primary_owner"] or start > cutoff or (end and cutoff >= end):
            continue
        seat_id = row["seat_id"]
        if seat_id in recruiters:
            raise ValueError(f"More than one primary owner at cutoff for {seat_id}")
        recruiters[seat_id] = row["recruiter_id"]
    return recruiters


def _safe_ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def _seat_snapshot(tables, config, assumptions):
    cutoff = config["as_of_date"]
    as_of = date.fromisoformat(cutoff)
    status_events = _latest_at_cutoff(tables["fct_seat_status_event"], "seat_id", "event_date", cutoff)
    owners = _primary_recruiters(tables["fct_recruiter_assignment"], cutoff)
    requisitions = {row["requisition_id"]: row for row in tables["fct_requisition"]}
    roles = {row["role_id"]: row for row in tables["dim_role"]}

    snapshot = {}
    for seat in tables["fct_hiring_seat"]:
        seat_id = seat["seat_id"]
        requisition_id = seat["requisition_id"]
        event = status_events.get(seat_id)
        if event:
            status, target = event["new_status"], event["target_start_date_after"]
        else:
            status, target = "planned", seat["original_target_start_date"]
        active = status in ACTIVE_SEAT_STATUSES
        july_due = active and config["july_forecast_start"] <= target <= config["july_forecast_end"]
        recruiter = owners.get(seat_id)
        role = roles[seat["role_id"]]
        approval = requisitions[requisition_id]["approval_date"]
        if active and (recruiter is None or approval is None):
            raise ValueError(f"Missing active ownership or approval for {seat_id}")

        snapshot[seat_id] = {
            "seat_id": seat_id,
            "as_of_date": cutoff,
            "requisition_id": requisition_id,
            "business_unit_id": seat["business_unit_id"],
            "workload_group_id": seat["workload_group_id"],
            "recruiter_id": recruiter,
            "role_id": seat["role_id"],
            "seat_status": status,
            "target_start_date": target,
            "requisition_age_days": (as_of - date.fromisoformat(approval)).days if active else None,
            "days_until_target_start": (date.fromisoformat(target) - as_of).days,
            "active_pre_acceptance_flag": int(active),
            "workload_points": role["workload_points_per_seat"] if active else 0,
            "july_due_flag": int(july_due),
            "eligible_late_stage_candidates": 0,
            "coverage_target": assumptions["pipeline_coverage_target"],
            "stage_delay_flag": 0,
            "hiring_risk_flag": 0,
            "primary_risk_reason": "not_applicable",
        }
    return snapshot


def _pipeline_snapshot(tables, snapshot, cutoff, assumptions):
    as_of = date.fromisoformat(cutoff)
    stages = {row["stage_id"]: row for row in tables["dim_stage"]}
    entries = _latest_at_cutoff(tables["fct_application_stage_event"], "application_id", "stage_entry_date", cutoff)
    responses = {row["application_id"]: row for row in tables["fct_offer"]}
    eligible_candidates = set()
    eligibility_by_seat = defaultdict(list)

    output = []
    for application in tables["fct_application"]:
        if application["application_status_as_of"] != "active" or application["application_date"] > cutoff:
            continue
        app_id = application["application_id"]
        candidate = application["candidate_id"]
        seat = snapshot[application["seat_id"]]
        entry = entries[app_id]
        stage = stages[entry["stage_id"]]
        age = (as_of - date.fromisoformat(entry["stage_entry_date"])).days
        breach = age > stage["stage_sla_days"]
        offer = responses.get(app_id)
        accepted = (
            offer is not None and offer["offer_response_status"] == "accepted"
            and offer["offer_response_date"] is not None and offer["offer_response_date"] <= cutoff
        )
        eligible = seat["july_due_flag"] and stage["is_late_stage"] and not accepted
        if eligible:
            if candidate in eligible_candidates:
                raise ValueError(f"Duplicate eligible July application for {candidate}")
            eligible_candidates.add(candidate)
            eligibility_by_seat[seat["seat_id"]].append(breach)

        output.append({
            "application_id": app_id,
            "as_of_date": cutoff,
            "candidate_id": candidate,
            "seat_id": seat["seat_id"],
            "business_unit_id": seat["business_unit_id"],
            "recruiter_id": seat["recruiter_id"],
            "stage_id": stage["stage_id"],
            "stage_entry_date": entry["stage_entry_date"],
            "stage_age_days": age,
            "stage_sla_days": stage["stage_sla_days"],
            "sla_breach_flag": int(breach),
            "july_due_flag": seat["july_due_flag"],
            "eligible_late_stage_flag": int(eligible),
            "assumed_july_start_probability": assumptions["late_stage_start_probability"] if eligible else None,
        })
    return output, eligibility_by_seat


def _add_seat_risk(snapshot, eligibility_by_seat, assumptions):
    urgency = assumptions["urgent_risk_days_remaining"]
    for seat in snapshot.values():
        if not seat["july_due_flag"]:
            continue
        candidate_breaches = eligibility_by_seat.get(seat["seat_id"], ())
        candidate_count = len(candidate_breaches)
        reason = "on_track"
        if candidate_count < seat["coverage_target"]:
            reason = "thin_pipeline"
        elif all(candidate_breaches) and seat["days_until_target_start"] <= urgency:
            reason = "stage_delay"
        seat["eligible_late_stage_candidates"] = candidate_count
        seat["stage_delay_flag"] = int(reason == "stage_delay")
        seat["hiring_risk_flag"] = int(reason != "on_track")
        seat["primary_risk_reason"] = reason


def _capacity_workload_groups(tables, snapshot, cutoff, july):
    roles = {row["role_id"]: row for row in tables["dim_role"]}
    in_group = defaultdict(list)
    for seat in snapshot.values():
        if seat["active_pre_acceptance_flag"]:
            in_group[seat["workload_group_id"]].append(seat)
    allocations = {
        (row["workload_group_id"], row["scenario_id"]): row["assigned_recruiter_id"]
        for row in tables["fct_scenario_allocation"]
        if row["scenario_as_of_date"] == cutoff and row["forecast_month"] == july
    }

    output = []
    for group in tables["dim_workload_group"]:
        group_id = group["workload_group_id"]
        seats = in_group.get(group_id)
        if not seats:
            continue
        points = {roles[seat["role_id"]]["workload_points_per_seat"] for seat in seats}
        cycles = {roles[seat["role_id"]]["expected_ttf_days"] for seat in seats}
        owners = {seat["recruiter_id"] for seat in seats}
        if len(points) != 1 or len(cycles) != 1 or len(owners) != 1:
            raise ValueError(f"Inconsistent baseline roles or ownership in {group_id}")
        owner = next(iter(owners))
        if owner != allocations[group_id, "current_allocation"]:
            raise ValueError(f"Current allocation differs from seat ownership in {group_id}")

        signals = {seat["primary_risk_reason"] for seat in seats}
        risk_signal = next((signal for signal in ("thin_pipeline", "stage_delay") if signal in signals), "on_track")
        output.append({
            "workload_group_id": group_id,
            "as_of_date": cutoff,
            "business_unit_id": group["business_unit_id"],
            "july_due_seats": sum(seat["july_due_flag"] for seat in seats),
            "active_wip_seats": len(seats),
            "late_stage_candidates": sum(seat["eligible_late_stage_candidates"] for seat in seats),
            "at_risk_seats": sum(seat["hiring_risk_flag"] for seat in seats),
            "primary_risk_signal": risk_signal,
            "current_recruiter_id": owner,
            "proposed_recruiter_id": allocations[group_id, "balanced_allocation"],
            "workload_points_per_seat": next(iter(points)),
            "expected_ttf_days": next(iter(cycles)),
            "demand_points": sum(seat["workload_points"] for seat in seats),
        })
    return output


def _capacity_scenarios(tables, groups, cutoff, july, assumptions):
    capacity = {
        row["recruiter_id"]: row for row in tables["fct_recruiter_capacity"]
        if row["capacity_month"] == july and row["known_as_of_date"] <= cutoff
    }
    plan_days = assumptions["planning_horizon_days"]
    yield_rate = assumptions["offer_to_start_yield"]
    capacity_by_unit = defaultdict(float)
    output = []
    for scenario, owner_key in zip(JULY_SCENARIOS, ("current_recruiter_id", "proposed_recruiter_id")):
        by_owner = defaultdict(list)
        for group in groups:
            by_owner[group[owner_key]].append(group)
        for recruiter in tables["dim_recruiter"]:
            recruiter_id = recruiter["recruiter_id"]
            budget = capacity[recruiter_id]
            assigned_groups = by_owner[recruiter_id]
            assigned_seats = sum(group["active_wip_seats"] for group in assigned_groups)
            assigned_points = sum(group["demand_points"] for group in assigned_groups)
            nominal = budget["nominal_capacity_points"]
            availability = budget["productive_availability_pct"]
            effective_capacity = nominal * availability
            factor = min(1.0, effective_capacity / assigned_points) if assigned_points else 1.0
            offer_capacity = 0.0
            for group in assigned_groups:
                group_accepted_capacity = group["active_wip_seats"] * factor * plan_days / group["expected_ttf_days"]
                offer_capacity += group_accepted_capacity
                capacity_by_unit[scenario, group["business_unit_id"]] += group_accepted_capacity * yield_rate

            output.append({
                "recruiter_id": recruiter_id,
                "scenario_id": scenario,
                "forecast_month": july,
                "as_of_date": cutoff,
                "nominal_capacity_points": nominal,
                "availability_pct": availability,
                "effective_capacity_points": effective_capacity,
                "assigned_wip_seats": assigned_seats,
                "assigned_workload_points": assigned_points,
                "capacity_utilization": _safe_ratio(assigned_points, effective_capacity),
                "overload_points": max(0, assigned_points - effective_capacity),
                "spare_capacity_points": max(0, effective_capacity - assigned_points),
                "capacity_factor": factor,
                "effective_wip_seats": assigned_seats * factor,
                "accepted_offer_capacity": offer_capacity,
                "start_capacity": offer_capacity * yield_rate,
            })
    return output, capacity_by_unit


def _forecast_row(month, unit, scenario, cutoff, demand, observed, projected, probability, capacity, risk):
    pool = observed if observed is not None else projected
    uncapped_pipeline = pool * probability
    pipeline = min(demand, uncapped_pipeline)
    constraints = {"demand": demand, "pipeline": uncapped_pipeline, "capacity": capacity}
    constrained = min(constraints.values())
    binding = [name for name, value in constraints.items() if isclose(value, constrained, rel_tol=1e-12, abs_tol=1e-12)]
    return {
        "forecast_month": month,
        "business_unit_id": unit,
        "scenario_id": scenario,
        "as_of_date": cutoff,
        "approved_hiring_demand": demand,
        "observed_late_stage_candidates": observed,
        "projected_late_stage_candidates": projected,
        "pipeline_coverage_ratio": _safe_ratio(pool, demand),
        "assumed_start_probability": probability,
        "pipeline_expected_starts": pipeline,
        "capacity_expected_starts": capacity,
        "constrained_expected_starts": constrained,
        "expected_hiring_gap": demand - constrained,
        "forecast_attainment_rate": _safe_ratio(constrained, demand),
        "observed_at_risk_seats": risk,
        "binding_constraint": "multiple" if len(binding) > 1 else binding[0],
        "forecast_method": "snapshot_capacity_heuristic" if observed is not None else "top_down_planning",
    }


def _hiring_forecast(tables, groups, capacity_by_unit, config, assumptions):
    cutoff = config["as_of_date"]
    july = config["july_forecast_start"]
    demand = Counter(
        (row["baseline_planned_start_date"][:7] + "-01", row["business_unit_id"])
        for row in tables["fct_hiring_plan"]
        if row["plan_status"] == "approved" and row["plan_published_date"] <= cutoff
        and config["h2_planning_start"] <= row["baseline_planned_start_date"] <= config["h2_planning_end"]
    )
    july_pool = Counter()
    july_risk = Counter()
    for group in groups:
        july_pool[group["business_unit_id"]] += group["late_stage_candidates"]
        july_risk[group["business_unit_id"]] += group["at_risk_seats"]

    output = []
    for scenario in JULY_SCENARIOS:
        for unit in tables["dim_business_unit"]:
            unit_id = unit["business_unit_id"]
            output.append(_forecast_row(
                july, unit_id, scenario, cutoff, demand[july, unit_id], july_pool[unit_id], None,
                assumptions["late_stage_start_probability"], capacity_by_unit[scenario, unit_id], july_risk[unit_id],
            ))
    for projection in tables["fct_future_forecast_input"]:
        month = projection["forecast_month"]
        if not july < month <= config["h2_planning_end"] or projection["forecast_as_of_date"] > cutoff:
            continue
        unit_id = projection["business_unit_id"]
        output.append(_forecast_row(
            month, unit_id, "h2_base_plan", cutoff, demand[month, unit_id], None,
            projection["projected_late_stage_candidates"], projection["assumed_start_probability"],
            projection["projected_start_capacity"], None,
        ))
    return output


def build_operations_marts(config, tables):
    """Return the seat, pipeline, workload, capacity, and forecast marts as row lists."""
    cutoff = config["as_of_date"]
    july = config["july_forecast_start"]
    assumptions = {
        row["assumption_name"]: row["assumption_value"] for row in tables["fct_planning_assumption"]
        if row["forecast_month"] == july and row["known_as_of_date"] <= cutoff
    }
    snapshot = _seat_snapshot(tables, config, assumptions)
    pipeline, eligibility = _pipeline_snapshot(tables, snapshot, cutoff, assumptions)
    _add_seat_risk(snapshot, eligibility, assumptions)
    groups = _capacity_workload_groups(tables, snapshot, cutoff, july)
    capacity, capacity_by_unit = _capacity_scenarios(tables, groups, cutoff, july, assumptions)
    forecast = _hiring_forecast(tables, groups, capacity_by_unit, config, assumptions)
    return {
        "mart_seat_snapshot": list(snapshot.values()),
        "mart_pipeline_snapshot": pipeline,
        "mart_capacity_workload_group": groups,
        "mart_recruiter_capacity_scenario": capacity,
        "mart_hiring_forecast_monthly": forecast,
    }
