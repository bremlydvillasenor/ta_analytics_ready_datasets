"""Derive hiring delivery, funnel, retention, and recruiter workload reporting tables."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from statistics import mean, median


VALID_ACCEPTANCE = {"started", "pending_start"}
PRE_ACCEPTANCE = {"open", "in_progress"}
COHORT_SCOPES = ("all_observed", "closed_as_of")


def month_start(value):
    return value[:7] + "-01"


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def day_delta(end, start):
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def index_by(rows, key):
    return {row[key]: row for row in rows}


def hiring_delivery(tables, cutoff, units):
    seats_by_plan = index_by(tables["fct_hiring_seat"], "plan_seat_id")
    starts_by_seat = index_by(tables["fct_employment"], "seat_id")
    applications = index_by(tables["fct_application"], "application_id")
    requisitions = index_by(tables["fct_requisition"], "requisition_id")
    approved_counts, start_counts, on_time_counts, accepted_counts = (Counter() for _ in range(4))
    cycles = defaultdict(list)

    for plan in tables["fct_hiring_plan"]:
        if plan["plan_status"] != "approved":
            continue
        commitment = plan["baseline_planned_start_date"]
        key = (month_start(commitment), plan["business_unit_id"])
        approved_counts[key] += 1
        seat_id = seats_by_plan[plan["plan_seat_id"]]["seat_id"]
        employment = starts_by_seat.get(seat_id)
        if employment and employment["actual_start_date"] <= min(commitment, cutoff):
            on_time_counts[key] += 1

    for employment in tables["fct_employment"]:
        actual = employment["actual_start_date"]
        if actual <= cutoff:
            start_counts[(month_start(actual), employment["business_unit_id"])] += 1

    for offer in tables["fct_offer"]:
        response = offer["offer_response_date"]
        if offer["offer_response_status"] != "accepted" or response is None or response > cutoff:
            continue
        application = applications[offer["application_id"]]
        requisition = requisitions[application["requisition_id"]]
        key = (month_start(response), requisition["business_unit_id"])
        accepted_counts[key] += 1
        if offer["fulfillment_status"] in VALID_ACCEPTANCE:
            cycles[key].append(day_delta(response, requisition["approval_date"]))

    month_starts = sorted({row["month_start"] for row in tables["dim_date"]})
    result = []
    for month in month_starts:
        actual = month <= cutoff
        for unit in units:
            key = (month, unit)
            planned = approved_counts[key]
            starts, on_time = start_counts[key], on_time_counts[key]
            results = cycles[key]
            result.append({
                "month_start": month, "business_unit_id": unit, "approved_planned_starts": planned,
                "actual_starts": starts if actual else None,
                "hiring_variance": starts - planned if actual else None,
                "hiring_attainment_rate": ratio(starts, planned) if actual else None,
                "on_time_starts": on_time if actual else None,
                "hire_on_time_rate": ratio(on_time, planned) if actual else None,
                "accepted_offer_count": accepted_counts[key] if actual else None,
                "avg_ttf_days": mean(results) if actual and results else None,
                "median_ttf_days": median(results) if actual and results else None,
                "record_type": "historical_actual" if actual else "future_plan",
            })
    return result


def funnel_cohorts(tables, cutoff):
    seats = index_by(tables["fct_hiring_seat"], "seat_id")
    stage_names = {row["stage_id"]: row["stage_name"] for row in tables["dim_stage"]}
    stages_by_application = defaultdict(set)
    for event in tables["fct_application_stage_event"]:
        if event["stage_entry_date"] <= cutoff:
            stages_by_application[event["application_id"]].add(stage_names[event["stage_id"]])
    offer_outcomes = {
        row["application_id"]: row["offer_response_status"] for row in tables["fct_offer"]
        if row["offer_response_date"] and row["offer_response_date"] <= cutoff
    }

    counts = defaultdict(Counter)
    cohorts = set()
    for application in tables["fct_application"]:
        submission_date = application["application_date"]
        if submission_date > cutoff:
            continue
        app_id = application["application_id"]
        seat = seats[application["seat_id"]]
        cohort = (month_start(submission_date), seat["business_unit_id"], application["source_id"])
        closed = application["application_close_date"]
        closed_as_of = closed and closed <= cutoff and application["application_status_as_of"] != "active"
        cohorts.add(cohort)
        reached = stages_by_application[app_id]
        offer_outcome = offer_outcomes.get(app_id)
        scopes = COHORT_SCOPES if closed_as_of else COHORT_SCOPES[:1]
        for scope in scopes:
            group = counts[(*cohort, scope)]
            group["applications"] += 1
            group["screened"] += "screened" in reached
            group["interviewed"] += "interviewed" in reached
            group["decided_offers"] += offer_outcome in {"accepted", "declined"}
            group["accepted_offers"] += offer_outcome == "accepted"
            group["declined_offers"] += offer_outcome == "declined"

    result = []
    for month, unit, source in sorted(cohorts):
        for scope in COHORT_SCOPES:
            group = counts[(month, unit, source, scope)]
            total, screened, interviewed = (group[field] for field in ("applications", "screened", "interviewed"))
            decided, accepted, declined = (group[field] for field in ("decided_offers", "accepted_offers", "declined_offers"))
            result.append({
                "cohort_month": month, "business_unit_id": unit, "source_id": source, "cohort_scope": scope,
                "as_of_date": cutoff, "applications": total, "screened": screened, "interviewed": interviewed,
                "decided_offers": decided, "accepted_offers": accepted, "declined_offers": declined,
                "screening_conversion_rate": ratio(screened, total), "interview_conversion_rate": ratio(interviewed, screened),
                "interview_to_offer_rate": ratio(decided, interviewed), "offer_acceptance_rate": ratio(accepted, decided),
                "overall_conversion_rate": ratio(accepted, total),
            })
    return result


def source_quality(tables, cutoff):
    maturity_date = (date.fromisoformat(cutoff) - timedelta(days=60)).isoformat()
    counts = defaultdict(Counter)
    for employment in tables["fct_employment"]:
        start = employment["actual_start_date"]
        if start > cutoff:
            continue
        key = (month_start(start), employment["business_unit_id"], employment["source_id"])
        group = counts[key]
        group["starts"] += 1
        if start <= maturity_date:
            group["eligible"] += 1
            exit_date = employment["actual_exit_date"]
            if exit_date and exit_date <= cutoff and 0 < day_delta(exit_date, start) <= 60:
                group["exits"] += 1

    result = []
    for (month, unit, source), group in sorted(counts.items()):
        eligible, exits = group["eligible"], group["exits"]
        retained = eligible - exits
        result.append({
            "start_cohort_month": month, "business_unit_id": unit, "source_id": source, "as_of_date": cutoff,
            "total_starts": group["starts"], "eligible_60d_starts": eligible, "early_exits_60d": exits,
            "retained_60d": retained, "early_attrition_60d_rate": ratio(exits, eligible),
            "retention_60d_rate": ratio(retained, eligible), "small_sample_flag": int(eligible < 20),
        })
    return result


def daily_workload(tables, cutoff, units):
    seats = index_by(tables["fct_hiring_seat"], "seat_id")
    role_points = {row["role_id"]: row["workload_points_per_seat"] for row in tables["dim_role"]}
    application_seats = {row["application_id"]: row["seat_id"] for row in tables["fct_application"]}
    recruiters = [row["recruiter_id"] for row in tables["dim_recruiter"]]
    events_by_day, ownership_begins, ownership_ends = (defaultdict(list) for _ in range(3))
    acceptances, starts = defaultdict(list), defaultdict(list)

    seat_events = sorted(tables["fct_seat_status_event"], key=lambda row: (row["event_date"], row["event_sequence"]))
    for event in seat_events:
        events_by_day[event["event_date"]].append(event)
    for assignment in tables["fct_recruiter_assignment"]:
        if assignment["is_primary_owner"]:
            ownership_begins[assignment["assignment_start_date"]].append(assignment)
            if assignment["assignment_end_date"]:
                ownership_ends[assignment["assignment_end_date"]].append(assignment["seat_id"])
    for offer in tables["fct_offer"]:
        if offer["offer_response_status"] == "accepted" and offer["offer_response_date"]:
            acceptances[offer["offer_response_date"]].append(offer)
    for employment in tables["fct_employment"]:
        starts[employment["actual_start_date"]].append(employment)

    status_by_seat, owner_by_seat, owner_at_acceptance = {}, {}, {}
    result = []
    calendar = sorted(row["date"] for row in tables["dim_date"] if row["date"] <= cutoff)
    for day in calendar:
        for event in events_by_day[day]:
            status_by_seat[event["seat_id"]] = event["new_status"]
        for seat_id in ownership_ends[day]:
            owner_by_seat.pop(seat_id, None)
        for assignment in ownership_begins[day]:
            owner_by_seat[assignment["seat_id"]] = assignment["recruiter_id"]

        wip, throughput, start_counts = Counter(), Counter(), Counter()
        points, active_reqs = defaultdict(int), defaultdict(set)
        for seat_id, status in status_by_seat.items():
            if status not in PRE_ACCEPTANCE:
                continue
            seat = seats[seat_id]
            key = (owner_by_seat[seat_id], seat["business_unit_id"])
            wip[key] += 1
            points[key] += role_points[seat["role_id"]]
            active_reqs[key].add(seat["requisition_id"])

        for offer in acceptances[day]:
            seat_id = application_seats[offer["application_id"]]
            owner = owner_by_seat[seat_id]
            key = (owner, seats[seat_id]["business_unit_id"])
            throughput[key] += 1
            if offer["fulfillment_status"] in VALID_ACCEPTANCE:
                owner_at_acceptance[offer["offer_id"]] = owner
        for employment in starts[day]:
            key = (owner_at_acceptance[employment["offer_id"]], employment["business_unit_id"])
            start_counts[key] += 1

        for recruiter in recruiters:
            for unit in units:
                key = (recruiter, unit)
                result.append({
                    "snapshot_date": day, "recruiter_id": recruiter, "business_unit_id": unit,
                    "active_wip_seats": wip[key], "active_workload_points": points[key],
                    "active_requisitions": len(active_reqs[key]), "accepted_offer_throughput": throughput[key],
                    "actual_starts": start_counts[key],
                })
    return result


def build_delivery_marts(config, tables):
    """Return the four reporting mart tables at their declared grains."""
    cutoff = config["as_of_date"]
    units = [row["business_unit_id"] for row in tables["dim_business_unit"]]
    return {
        "mart_hiring_delivery_monthly": hiring_delivery(tables, cutoff, units),
        "mart_funnel_cohort_monthly": funnel_cohorts(tables, cutoff),
        "mart_source_quality_monthly": source_quality(tables, cutoff),
        "mart_recruiter_daily_workload": daily_workload(tables, cutoff, units),
    }
