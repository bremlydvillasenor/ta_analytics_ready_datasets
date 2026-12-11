"""Generate historical Finance, ATS and HRIS records by reserving seat outcomes first."""

import calendar
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random


TABLES = (
    "dim_candidate", "fct_hiring_plan", "fct_requisition", "fct_hiring_seat",
    "fct_seat_status_event", "fct_recruiter_assignment", "fct_application",
    "fct_application_stage_event", "fct_interview", "fct_offer", "fct_employment",
)
STAGES = (
    "applied", "screened", "interviewed", "final_interview",
    "offer_preparation", "offer_extended", "offer_accepted",
)
ROLE_CYCLE_DAYS = {"SAL": (25, 57), "CS": (22, 46), "ENG": (33, 67), "OPS": (16, 37)}
SOURCE_WEIGHTS = (36, 24, 29, 11)


def days(value):
    return timedelta(days=value)


def iso(value):
    return value.isoformat() if value is not None else None


def month_end(month):
    return month.replace(day=calendar.monthrange(month.year, month.month)[1])


@dataclass
class SeatDesign:
    status: str
    ttf_days: int | None = None
    source: str | None = None
    early_exit: bool = False
    failed_fulfillment: str | None = None


@dataclass
class SeatTimeline:
    row: dict
    month: date
    role: dict
    status: str
    open_date: date
    recruiting_from: date
    decision_before: date
    terminal_date: date
    start_date: date | None
    acceptance_date: date | None
    failed_date: date | None


def _quota_outcomes(rng, quotas, horizon):
    history = quotas["historical_2025"]
    h1 = quotas["historical_h1_2026"]
    units, sources = quotas["business_unit_order"], quotas["source_order"]
    successful_cycles = [int(value) for value, count in h1["successful_ttf_days_frequency"].items() for _ in range(count)]
    unsuccessful_cycles = list(h1["failed_accept_ttf_days"])
    failed_fulfillments = [status for status, count in h1["failed_accept_fulfillment"].items() for _ in range(count)]
    for items in (successful_cycles, unsuccessful_cycles, failed_fulfillments):
        rng.shuffle(items)

    legacy_unfilled_keys = [
        (month, unit, index)
        for month, row in history["months"].items()
        for unit, planned, actual in zip(units, row["plan"], row["starts"], strict=True)
        for index in range(planned - actual)
    ]
    legacy_holds = set(rng.sample(legacy_unfilled_keys, history["unfilled_outcomes"]["on_hold"]))
    for month_key, row in history["months"].items():
        month = date.fromisoformat(month_key)
        failed_unit = rng.choice([
            unit for unit, planned, actual in zip(units, row["plan"], row["starts"], strict=True) if planned > actual
        ])
        for unit, planned, actual in zip(units, row["plan"], row["starts"], strict=True):
            low, high = (12, 20) if month.month == 1 else ROLE_CYCLE_DAYS[unit]
            high = min(high, (month_end(month) - days(5) - horizon).days)
            designs = [SeatDesign("filled", rng.randint(low, high)) for _ in range(actual)]
            for index in range(planned - actual):
                status = "on_hold" if (month_key, unit, index) in legacy_holds else "cancelled"
                if unit == failed_unit and index == 0:
                    fulfillment = rng.choice(("rescinded", "candidate_withdrew"))
                    designs.append(SeatDesign(status, rng.randint(low, high), failed_fulfillment=fulfillment))
                else:
                    designs.append(SeatDesign(status))
            yield month, unit, designs

    for month_key, row in h1["months"].items():
        month = date.fromisoformat(month_key)
        source_outcomes = [
            (source, index < early)
            for source, count, early in zip(sources, row["starts_by_source"], row["early_exits_by_source"], strict=True)
            for index in range(count)
        ]
        rng.shuffle(source_outcomes)
        for unit, planned, actual, held, failed in zip(
            units, row["plan"], row["starts"], row["on_hold"], row["failed_accepts"], strict=True
        ):
            designs = []
            for _ in range(actual):
                source, early_exit = source_outcomes.pop()
                designs.append(SeatDesign("filled", successful_cycles.pop(), source, early_exit))
            unresolved = ["on_hold"] * held + ["cancelled"] * (planned - actual - held)
            rng.shuffle(unresolved)
            for index, status in enumerate(unresolved):
                if index < failed:
                    designs.append(SeatDesign(status, unsuccessful_cycles.pop(), failed_fulfillment=failed_fulfillments.pop()))
                else:
                    designs.append(SeatDesign(status))
            yield month, unit, designs


class HistoricalRecords:
    def __init__(self, config, dimensions, quotas):
        self.rng = Random(config["seed"])
        self.cutoff = date.fromisoformat(config["as_of_date"])
        self.horizon = date.fromisoformat(config["horizon_start"])
        self.h1_start = date.fromisoformat(config["executive_period_start"])
        self.mature_limit = date.fromisoformat(quotas["historical_h1_2026"]["last_mature_start_date"])
        self.currency = config["currency_code"]
        self.rows = {name: [] for name in TABLES}
        self.counters = Counter()
        self.roles = defaultdict(list)
        self.groups = defaultdict(list)
        self.eligible_recruiters = defaultdict(list)
        self.specialists = defaultdict(list)
        self.placements = []
        self.candidates_by_location = defaultdict(list)
        self.candidate_seats = defaultdict(set)
        self.sources = [row["source_id"] for row in dimensions["dim_source"]]
        self.locations = [row["location_id"] for row in dimensions["dim_location"]]
        self.priorities = {row["business_unit_id"]: row["hiring_priority"] for row in dimensions["dim_business_unit"]}
        for role in dimensions["dim_role"]:
            self.roles[role["business_unit_id"]].append(role)
        for group in dimensions["dim_workload_group"]:
            self.groups[group["business_unit_id"]].append(group["workload_group_id"])
        for skill in dimensions["dim_recruiter_skill"]:
            if skill["is_eligible_for_assignment"]:
                self.eligible_recruiters[skill["business_unit_id"]].append(skill["recruiter_id"])
        for recruiter in dimensions["dim_recruiter"]:
            self.specialists[recruiter["primary_business_unit_id"]].append(recruiter["recruiter_id"])

    def new_id(self, tag):
        self.counters[tag] += 1
        return f"HIST-{tag}-{self.counters[tag]:06d}"

    def between(self, low, high):
        if high < low:
            raise ValueError(f"No historical date is available between {low} and {high}")
        return low + days(self.rng.randint(0, (high - low).days))

    def source(self):
        return self.rng.choices(self.sources, weights=SOURCE_WEIGHTS, k=1)[0]

    def approval_bounds(self, month, designs):
        period_start = self.horizon if month.year == 2025 else self.h1_start
        earliest_acceptance = max(period_start + days(10), month - days(10))
        latest_acceptance = month_end(month) - days(5)
        cycles = [item.ttf_days for item in designs if item.ttf_days is not None]
        if cycles:
            return max(self.horizon, earliest_acceptance - days(min(cycles))), latest_acceptance - days(max(cycles))
        return max(self.horizon, month - days(70)), month - days(8) if month > self.horizon else self.horizon + days(4)

    def create_requisitions(self, month, unit, designs):
        self.rng.shuffle(designs)
        while designs:
            size = self.rng.choices((1, 2, 3), weights=(51, 33, 16), k=1)[0]
            group = designs[:size]
            low, high = self.approval_bounds(month, group)
            if low > high:
                group = designs[:1]
                low, high = self.approval_bounds(month, group)
            del designs[:len(group)]
            approval = self.between(low, high)
            self.create_requisition(month, unit, group, approval)

    def create_requisition(self, month, unit, designs, approval):
        role = self.rng.choice(self.roles[unit])
        location = self.rng.choice(self.locations)
        request = max(self.horizon, approval - days(self.rng.randint(0, 6)))
        opened = approval + days(self.rng.randint(0, 2))
        demand_type = self.rng.choices(("growth", "replacement", "backfill"), weights=(57, 28, 15), k=1)[0]
        requisition_id = self.new_id("REQ")
        seats = [
            self.create_seat(month, role, location, requisition_id, number, request, approval, opened, demand_type, design)
            for number, design in enumerate(designs, 1)
        ]
        statuses = {seat.status for seat in seats}
        if "on_hold" in statuses:
            status, closure, reason = "on_hold", None, None
        elif statuses == {"filled"}:
            status, closure, reason = "filled", max(seat.terminal_date for seat in seats), "authorized_seats_filled"
        elif statuses == {"cancelled"}:
            status, closure, reason = "cancelled", max(seat.terminal_date for seat in seats), "demand_cancelled"
        else:
            status, closure, reason = "closed_partial", max(seat.terminal_date for seat in seats), "remaining_demand_cancelled"
        priority = self.priorities[unit] if self.rng.random() < 0.80 else "standard"
        self.rows["fct_requisition"].append({
            "requisition_id": requisition_id, "business_unit_id": unit, "role_id": role["role_id"],
            "location_id": location, "requisition_title": role["job_title"], "planned_release_date": None,
            "requested_date": iso(request), "approval_date": iso(approval), "open_date": iso(opened),
            "close_date": iso(closure), "authorized_seat_count": len(seats), "requisition_status_as_of": status,
            "priority": priority, "requisition_type": demand_type, "hiring_manager_id": f"HIST-MGR-{role['role_id']}",
            "closure_reason": reason, "as_of_date": iso(self.cutoff),
        })

    def create_seat(self, month, role, location, requisition_id, number, request, approval, opened, demand_type, design):
        unit = role["business_unit_id"]
        role_id = role["role_id"]
        plan_id, seat_id = self.new_id("PLAN"), self.new_id("SEAT")
        target = month.replace(day=self.rng.randint(12, 28))
        revised = target + days(self.rng.randint(2, 6)) if self.rng.random() < 0.13 else target
        accepted = approval + days(design.ttf_days) if design.ttf_days is not None else None
        started, failed = None, None
        pause = None
        recruiting_from = opened
        if design.status == "filled":
            first_start = month if month.month != 5 or month.year != 2026 else self.mature_limit + days(1)
            started = max(first_start, min(month_end(month), accepted + days(self.rng.randint(3, 14))))
            terminal = started
        elif design.failed_fulfillment is not None:
            failed = accepted + days(self.rng.randint(1, 3))
            terminal = min(month_end(month), max(month.replace(day=15), failed + days(self.rng.randint(1, 7))))
        else:
            terminal = max(opened + days(17), month.replace(day=self.rng.randint(16, 27)))
            if self.rng.random() < 0.20:
                pause = (opened + days(3), opened + days(7))
                recruiting_from = pause[1]

        preferred = self.specialists[unit] if self.rng.random() < 0.72 else self.eligible_recruiters[unit]
        initial_recruiter = self.rng.choice(preferred)
        recruiter = initial_recruiter
        change = None
        if self.rng.random() < 0.18:
            recruiter = self.rng.choice([candidate for candidate in self.eligible_recruiters[unit] if candidate != initial_recruiter])
            change = self.between(opened + days(3), min(opened + days(12), (accepted or terminal) - days(1)))

        self.rows["fct_hiring_plan"].append({
            "plan_seat_id": plan_id, "business_unit_id": unit, "role_id": role_id, "location_id": location,
            "plan_published_date": iso(max(self.horizon, request - days(self.rng.randint(2, 15)))),
            "baseline_planned_start_date": iso(target), "plan_status": "approved", "demand_type": demand_type,
            "approved_fte": 1, "annual_salary_budget": round(role["annual_salary_reference"] * self.rng.uniform(0.98, 1.10), 2),
            "currency_code": self.currency,
        })
        cancel_reason = None
        if design.status == "cancelled":
            cancel_reason = self.rng.choice(("budget_reprioritized", "scope_changed", "position_reallocated", "insufficient_pipeline"))
        seat = {
            "seat_id": seat_id, "requisition_id": requisition_id, "plan_seat_id": plan_id,
            "business_unit_id": unit, "role_id": role_id, "location_id": location,
            "workload_group_id": self.rng.choice(self.groups[unit]), "seat_number": number,
            "original_target_start_date": iso(target), "current_target_start_date": iso(revised),
            "seat_status_as_of": design.status, "current_recruiter_id": recruiter if design.status == "on_hold" else None,
            "actual_start_date": None, "cancellation_date": iso(terminal) if cancel_reason else None,
            "cancellation_reason": cancel_reason, "as_of_date": iso(self.cutoff),
        }
        self.rows["fct_hiring_seat"].append(seat)
        timeline = SeatTimeline(
            seat, month, role, design.status, opened, recruiting_from,
            (accepted or terminal) - days(1), terminal, started, accepted, failed,
        )
        self.placements.append(timeline)
        self.add_seat_events(timeline, target, revised, pause)
        if change:
            self.add_assignment(seat_id, initial_recruiter, opened, change, "initial_assignment")
        end = None if design.status == "on_hold" else terminal
        self.add_assignment(seat_id, recruiter, change or opened, end, "workload_transfer" if change else "initial_assignment")
        if accepted is not None:
            application, offer = self.add_application(timeline, "accepted", accepted, source=design.source, design=design)
            if started is not None:
                seat["actual_start_date"] = self.add_employment(timeline, application, offer, design.early_exit)
        return timeline

    def add_assignment(self, seat_id, recruiter, start, end, reason):
        self.rows["fct_recruiter_assignment"].append({
            "assignment_id": self.new_id("ASSIGN"), "seat_id": seat_id, "recruiter_id": recruiter,
            "assignment_start_date": iso(start), "assignment_end_date": iso(end),
            "assignment_reason": reason, "is_primary_owner": 1,
        })

    def add_seat_events(self, timeline, target, revised, pause):
        opened = timeline.open_date
        statuses = [(opened, "open", "recruiting_activated"), (opened + days(1), "in_progress", "sourcing_started")]
        if pause:
            statuses += [(pause[0], "on_hold", "scope_review"), (pause[1], "in_progress", "scope_confirmed")]
        if timeline.acceptance_date is not None:
            statuses.append((timeline.acceptance_date, "offer_accepted", "candidate_accepted"))
        if timeline.failed_date is not None:
            statuses.append((timeline.failed_date, "in_progress", "accepted_offer_unfulfilled"))
        final_reason = timeline.row["cancellation_reason"] or ("employee_started" if timeline.status == "filled" else "hiring_paused")
        statuses.append((timeline.terminal_date, timeline.status, final_reason))
        if revised != target:
            statuses.append((opened + days(2), None, "business_commitment_updated"))
        previous = None
        for sequence, (event_date, status, reason) in enumerate(sorted(statuses, key=lambda item: item[0]), 1):
            if status is None:
                target = revised
            self.rows["fct_seat_status_event"].append({
                "seat_event_id": self.new_id("SEVT"), "seat_id": timeline.row["seat_id"],
                "event_date": iso(event_date), "event_sequence": sequence,
                "event_type": "target_date_change" if status is None else "status_change",
                "previous_status": previous, "new_status": status or previous,
                "target_start_date_after": iso(target), "event_reason": reason,
            })
            previous = status or previous

    def candidate(self, seat, applied, allow_repeat):
        seat_id, location = seat.row["seat_id"], seat.row["location_id"]
        previous_candidates = self.candidates_by_location[location]
        candidate = None
        if allow_repeat and previous_candidates and self.rng.random() < 0.065:
            eligible = [
                row for row in previous_candidates
                if seat_id not in self.candidate_seats[row["candidate_id"]]
            ]
            if eligible:
                candidate = self.rng.choice(eligible)
        if candidate is None:
            candidate_id = self.new_id("CAND")
            experience = self.rng.choices(("0_2", "3_5", "6_10", "10_plus", "unknown"), weights=(24, 35, 23, 13, 5), k=1)[0]
            candidate = {
                "candidate_id": candidate_id, "candidate_reference": f"Fictional candidate {candidate_id}",
                "location_id": location, "experience_band": experience, "first_seen_date": iso(applied),
            }
            self.rows["dim_candidate"].append(candidate)
            if allow_repeat:
                previous_candidates.append(candidate)
        candidate["first_seen_date"] = min(candidate["first_seen_date"], iso(applied))
        self.candidate_seats[candidate["candidate_id"]].add(seat_id)
        return candidate["candidate_id"]

    def first_possible_application(self, seat):
        cohort_start = self.horizon if seat.month.year == 2025 else self.h1_start
        return max(cohort_start, seat.recruiting_from)

    def stage_dates(self, stages, earliest, closed, response_status):
        if response_status in {"accepted", "declined"}:
            before_offer = stages.index("offer_extended")
            extended = max(earliest + days(before_offer), closed - days(self.rng.randint(1, 4)))
            if extended >= closed:
                raise ValueError(f"An offer decision on {closed} has no room for an earlier extension")
            window_start = max(earliest, extended - days(32))
            first_dates = sorted(self.rng.sample(range((extended - window_start).days), before_offer))
            result = [window_start + days(offset) for offset in first_dates] + [extended]
            if response_status == "accepted":
                result.append(closed)
            return result
        window_start = max(earliest, closed - days(self.rng.randint(9, 31)))
        offsets = sorted(self.rng.sample(range((closed - window_start).days), len(stages)))
        return [window_start + days(offset) for offset in offsets]

    def application_path(self, outcome):
        if outcome == "accepted":
            return STAGES, "offer_accepted", None
        if outcome == "declined":
            return STAGES[:6], "offer_declined", None
        branch = {
            "interviewed": ((3, 4), ("interview_failure", "candidate_withdrawal", "competing_offer")),
            "screened": ((2,), ("screening_failure", "location_mismatch", "candidate_unresponsive")),
            "applied": ((1,), ("qualification_mismatch", "candidate_withdrawal", "location_mismatch")),
        }
        lengths, reasons = branch[outcome]
        status = self.rng.choices(("rejected", "withdrawn", "closed_other"), weights=(78, 19, 3), k=1)[0]
        if status == "withdrawn":
            fallout = self.rng.choice(("candidate_withdrawal", "candidate_unresponsive", "competing_offer"))
        elif status == "closed_other":
            fallout = "other"
        else:
            fallout = reasons[0]
        return STAGES[:self.rng.choice(lengths)], status, fallout

    def add_application(self, seat, outcome, closed, *, source=None, decline_reason=None, design=None):
        stages, status, fallout = self.application_path(outcome)
        if decline_reason is not None:
            fallout = decline_reason
        stage_dates = self.stage_dates(stages, self.first_possible_application(seat), closed, outcome)
        applied = stage_dates[0]
        application_id = self.new_id("APP")
        candidate_id = self.candidate(seat, applied, allow_repeat=outcome != "accepted")
        application = {
            "application_id": application_id, "candidate_id": candidate_id, "seat_id": seat.row["seat_id"],
            "requisition_id": seat.row["requisition_id"], "source_id": source or self.source(),
            "application_date": iso(applied), "current_stage_id": stages[-1], "application_status_as_of": status,
            "application_close_date": iso(closed), "fallout_reason": fallout, "as_of_date": iso(self.cutoff),
        }
        self.rows["fct_application"].append(application)
        exit_dates = stage_dates[1:] + [closed]
        for index, (stage, entered, exited) in enumerate(zip(stages, stage_dates, exit_dates, strict=True), 1):
            stage_outcome = "progressed"
            if index == len(stages):
                stage_outcome = status if status in {"rejected", "withdrawn"} else "completed"
            self.rows["fct_application_stage_event"].append({
                "stage_event_id": self.new_id("STAGE"), "application_id": application_id, "stage_id": stage,
                "stage_entry_date": iso(entered), "stage_exit_date": iso(exited), "event_sequence": index,
                "stage_outcome": stage_outcome,
            })
        by_stage = dict(zip(stages, stage_dates, strict=True))
        self.add_interviews(seat, application, by_stage, closed)
        offer = None
        if outcome in {"accepted", "declined"}:
            offer = self.add_offer(seat, application, by_stage["offer_extended"], closed, outcome, decline_reason, design)
        return application, offer

    def add_interviews(self, seat, application, by_stage, closed):
        rounds = []
        if "screened" in by_stage and self.rng.random() < 0.56:
            rounds.append(("recruiter_screen", "screened"))
        if "interviewed" in by_stage:
            kind = "technical" if seat.row["business_unit_id"] == "ENG" else "hiring_manager"
            rounds.append((kind, "interviewed"))
        if "final_interview" in by_stage:
            rounds.append(("final", "final_interview"))
        for index, (kind, stage) in enumerate(rounds, 1):
            completed = by_stage[stage]
            result = "pass"
            if stage == application["current_stage_id"] and application["application_status_as_of"] == "rejected":
                result = "fail"
            feedback_limit = closed
            for stage_key, entered in by_stage.items():
                if STAGES.index(stage_key) > STAGES.index(stage):
                    feedback_limit = entered
                    break
            feedback = min(completed + days(self.rng.randint(0, 4)), feedback_limit)
            self.rows["fct_interview"].append({
                "interview_id": self.new_id("INT"), "application_id": application["application_id"],
                "interview_round": index, "interview_type": kind, "scheduled_date": iso(completed),
                "completed_date": iso(completed), "interview_status": "completed", "interview_outcome": result,
                "feedback_date": iso(feedback),
            })
        if application["current_stage_id"] == "screened" and self.rng.random() < 0.13:
            scheduled = min(closed, by_stage["screened"] + days(self.rng.randint(1, 4)))
            self.rows["fct_interview"].append({
                "interview_id": self.new_id("INT"), "application_id": application["application_id"],
                "interview_round": len(rounds) + 1, "interview_type": "hiring_manager",
                "scheduled_date": iso(scheduled), "completed_date": None,
                "interview_status": self.rng.choice(("cancelled", "no_show")), "interview_outcome": None,
                "feedback_date": None,
            })

    def add_offer(self, seat, application, extended, closed, outcome, decline_reason, design):
        salary_ratio = self.rng.uniform(0.92, 1.12)
        if decline_reason == "compensation_mismatch":
            salary_ratio = self.rng.uniform(0.84, 0.98)
        fulfillment, fulfillment_date, expected_start, failed_reason = "not_applicable", None, None, None
        if outcome == "accepted":
            fulfillment = design.failed_fulfillment or "started"
            fulfillment_date = seat.start_date or seat.failed_date
            expected_start = seat.start_date or max(closed + days(10), date.fromisoformat(seat.row["original_target_start_date"]))
            if design.failed_fulfillment == "rescinded":
                failed_reason = self.rng.choice(("approval_reversed", "prehire_requirement_unmet", "budget_hold"))
        row = {
            "offer_id": self.new_id("OFFER"), "application_id": application["application_id"],
            "offer_extended_date": iso(extended), "offer_response_date": iso(closed), "offer_response_status": outcome,
            "offer_decline_reason": decline_reason, "offered_annual_salary": round(seat.role["annual_salary_reference"] * salary_ratio, 2),
            "currency_code": self.currency, "expected_start_date": iso(expected_start), "fulfillment_status": fulfillment,
            "fulfillment_event_date": iso(fulfillment_date), "rescission_reason": failed_reason,
        }
        self.rows["fct_offer"].append(row)
        return row

    def add_employment(self, seat, application, offer, must_exit_early):
        start = seat.start_date
        source = application["source_id"]
        legacy_early_rates = dict(zip(self.sources, (0.08, 0.045, 0.11, 0.07), strict=True))
        early_exit = must_exit_early or (start.year == 2025 and self.rng.random() < legacy_early_rates[source])
        exit_date = None
        if early_exit:
            exit_date = self.between(start + days(8), min(start + days(60), self.cutoff))
        elif start <= self.cutoff - days(70) and self.rng.random() < (0.18 if start.year == 2025 else 0.065):
            exit_date = self.between(start + days(61), min(start + days(260), self.cutoff))
        exit_type, exit_reason = None, None
        if exit_date:
            exit_type = self.rng.choices(("voluntary", "involuntary", "contract_end"), weights=(74, 22, 4), k=1)[0]
            reasons = {
                "voluntary": ("role_expectation_mismatch", "manager_or_team_fit", "onboarding_experience", "personal_reasons", "compensation"),
                "involuntary": ("performance", "other"),
                "contract_end": ("contract_completion",),
            }
            exit_reason = self.rng.choice(reasons[exit_type])
        start_value = iso(start)
        self.rows["fct_employment"].append({
            "employment_id": self.new_id("EMPLOY"), "employee_id": self.new_id("EMP"),
            "candidate_id": application["candidate_id"], "application_id": application["application_id"],
            "offer_id": offer["offer_id"], "seat_id": seat.row["seat_id"], "business_unit_id": seat.row["business_unit_id"],
            "role_id": seat.row["role_id"], "location_id": seat.row["location_id"], "source_id": source,
            "actual_start_date": start_value, "actual_exit_date": iso(exit_date),
            "employment_status_as_of": "terminated" if exit_date else "active", "exit_type": exit_type,
            "exit_reason": exit_reason, "as_of_date": iso(self.cutoff),
        })
        return start_value

    def background_applications(self, placements, counts, decline_reasons):
        minimum_duration = {"applied": 2, "screened": 3, "interviewed": 5, "declined": 7}
        for outcome, count in counts.items():
            duration = days(minimum_duration[outcome])
            choices = [
                seat for seat in placements
                if self.first_possible_application(seat) + duration <= seat.decision_before
            ]
            for _ in range(count):
                seat = self.rng.choice(choices)
                low = self.first_possible_application(seat) + duration
                closed = self.between(low, seat.decision_before)
                reason = decline_reasons.pop() if outcome == "declined" else None
                self.add_application(seat, outcome, closed, decline_reason=reason)


def build_historical(config, dimensions, quotas):
    """Return the historical branch as CSV-stem keys and flat row dictionaries."""
    records = HistoricalRecords(config, dimensions, quotas)
    for month, unit, designs in _quota_outcomes(records.rng, quotas, records.horizon):
        records.create_requisitions(month, unit, designs)

    placements_by_month = defaultdict(list)
    for seat in records.placements:
        placements_by_month[iso(seat.month)].append(seat)
    decline_weights = quotas["historical_h1_2026"]["decline_reasons"]
    for month, design in quotas["historical_2025"]["months"].items():
        placements = placements_by_month[month]
        count = design["applications"] - sum(seat.acceptance_date is not None for seat in placements)
        declined, interviewed, screened = count // 19, count // 13, count // 5
        counts = {"declined": declined, "interviewed": interviewed, "screened": screened,
                  "applied": count - declined - interviewed - screened}
        reasons = records.rng.choices(list(decline_weights), weights=list(decline_weights.values()), k=declined)
        records.background_applications(placements, counts, reasons)

    h1 = quotas["historical_h1_2026"]["closed_application_outcomes"]
    h1_placements = [seat for seat in records.placements if seat.month.year == 2026]
    reasons = [reason for reason, count in decline_weights.items() for _ in range(count)]
    records.rng.shuffle(reasons)
    records.background_applications(h1_placements, {
        "declined": h1["offer_declined"], "interviewed": h1["interviewed_without_decided_offer"],
        "screened": h1["screened_without_interview"], "applied": h1["applied_without_screen"],
    }, reasons)
    return records.rows
