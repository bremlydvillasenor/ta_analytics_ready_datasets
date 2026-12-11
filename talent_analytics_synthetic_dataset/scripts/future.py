"""Generate approved planned staffing demand and aggregate forecast inputs."""

from collections import defaultdict
from datetime import date, timedelta
from random import Random


FORECAST_RATIONALE = {
    "SAL": "Expansion raises approved hiring demand while the qualified sales pool grows more slowly.",
    "CS": "Recruiting has moderate specialist supply limits and steadier generalist conversion.",
    "ENG": "Specialist roles require longer technical evaluation cycles, limiting throughput.",
    "OPS": "Recurring hiring profiles support a steadier candidate pool and predictable throughput.",
}


def _start_date(month, rng):
    target = month.replace(day=rng.randint(20, 28))
    if target.weekday() >= 5:
        target -= timedelta(days=target.weekday() - 4)
    return target


def _planned_requisition(req_id, role, location_id, date_release, as_of, seat_count, priority, demand_type):
    unit = role["business_unit_id"]
    return {
        "requisition_id": req_id,
        "business_unit_id": unit,
        "role_id": role["role_id"],
        "location_id": location_id,
        "requisition_title": role["job_title"],
        "planned_release_date": date_release.isoformat(),
        "requested_date": None,
        "approval_date": None,
        "open_date": None,
        "close_date": None,
        "authorized_seat_count": seat_count,
        "requisition_status_as_of": "planned",
        "priority": priority,
        "requisition_type": demand_type,
        "hiring_manager_id": f"MANAGER-{unit}-01",
        "closure_reason": None,
        "as_of_date": as_of.isoformat(),
    }


def _plan_and_seat(req, role, workload_group, target, known_date, seat_number):
    req_id = req["requisition_id"]
    plan_id = f"{req_id}-D{seat_number:02d}"
    target = target.isoformat()
    common = {
        "business_unit_id": req["business_unit_id"],
        "role_id": req["role_id"],
        "location_id": req["location_id"],
        "plan_seat_id": plan_id,
    }
    plan = {
        **common,
        "plan_published_date": known_date.isoformat(),
        "baseline_planned_start_date": target,
        "plan_status": "approved",
        "demand_type": req["requisition_type"],
        "approved_fte": 1,
        "annual_salary_budget": role["annual_salary_reference"],
        "currency_code": role["currency_code"],
    }
    seat = {
        **common,
        "seat_id": f"{req_id}-S{seat_number:02d}",
        "requisition_id": req_id,
        "workload_group_id": workload_group,
        "seat_number": seat_number,
        "original_target_start_date": target,
        "current_target_start_date": target,
        "seat_status_as_of": "planned",
        "current_recruiter_id": None,
        "actual_start_date": None,
        "cancellation_date": None,
        "cancellation_reason": None,
        "as_of_date": req["as_of_date"],
    }
    return plan, seat


def build_future(config, dimensions, quotas):
    """Return the H2 approved planned seat partition and future forecast inputs."""
    rng = Random(config["seed"])
    as_of = date.fromisoformat(config["as_of_date"])
    earliest_release = as_of + timedelta(days=1)
    roles = defaultdict(list)
    groups = defaultdict(list)
    priorities = {row["business_unit_id"]: row["hiring_priority"] for row in dimensions["dim_business_unit"]}
    locations = [row["location_id"] for row in dimensions["dim_location"]]
    for row in dimensions["dim_role"]:
        roles[row["business_unit_id"]].append(row)
    for row in dimensions["dim_workload_group"]:
        groups[row["business_unit_id"]].append(row["workload_group_id"])

    plans, requisitions, seats, inputs = [], [], [], []
    h2 = quotas["h2_2026"]
    for month_key, counts in sorted(h2["future_planned"].items()):
        month = date.fromisoformat(month_key)
        for unit, left in zip(quotas["business_unit_order"], counts, strict=True):
            if left < 0:
                raise ValueError(f"Planned demand must be nonnegative for {unit} in {month_key}.")
            req_number = 0
            while left:
                req_number += 1
                seat_count = min(left, rng.choices((1, 2, 3), weights=(5, 3, 2))[0])
                left -= seat_count
                role = rng.choice(roles[unit])
                location = rng.choice(locations)
                group = rng.choice(groups[unit])
                targets = sorted(_start_date(month, rng) for _ in range(seat_count))
                lead_time = timedelta(days=role["expected_ttf_days"])
                release = max(earliest_release, targets[0] - lead_time)
                published = as_of - timedelta(days=rng.randrange(22))
                demand_type = rng.choices(("growth", "replacement", "backfill"), weights=(7, 2, 1))[0]
                req_id = f"PLAN-{month:%Y%m}-{unit}-{req_number:02d}"
                req = _planned_requisition(
                    req_id, role, location, release, as_of, seat_count, priorities[unit], demand_type,
                )
                requisitions.append(req)
                for seat_number, target in enumerate(targets, 1):
                    plan, seat = _plan_and_seat(req, role, group, target, published, seat_number)
                    plans.append(plan)
                    seats.append(seat)

    for month_key, units in sorted(h2["future_forecast_inputs"].items()):
        for unit in quotas["business_unit_order"]:
            pool, probability, capacity = units[unit]
            inputs.append({
                "business_unit_id": unit,
                "forecast_month": month_key,
                "projected_late_stage_candidates": pool,
                "assumed_start_probability": probability,
                "projected_start_capacity": capacity,
                "forecast_as_of_date": as_of.isoformat(),
                "assumption_rationale": FORECAST_RATIONALE[unit],
            })

    return {
        "fct_hiring_plan": plans,
        "fct_requisition": requisitions,
        "fct_hiring_seat": seats,
        "fct_future_forecast_input": inputs,
    }
