"""Build the conformed reference dimensions used by all generation branches."""

import calendar
from datetime import date, timedelta


MONTH_NAMES = (
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)

BUSINESS_UNITS = (
    ("SAL", "Sales", "Commercial", "high"),
    ("CS", "Customer Success", "Commercial", "high"),
    ("ENG", "Engineering", "Product and Engineering", "critical"),
    ("OPS", "Operations", "Business Operations", "standard"),
)

ROLE_ASSUMPTIONS = {
    "SAL": ("moderate", 1.5, 45, "medium"),
    "CS": ("standard", 1.0, 35, "medium"),
    "ENG": ("complex", 2.5, 50, "high"),
    "OPS": ("standard", 1.0, 25, "low"),
}

ROLE_PROFILES = (
    ("SAL-AE", "SAL", "Account Executive", "Sales", "mid", 85000),
    ("SAL-SDR", "SAL", "Sales Development Representative", "Sales", "entry", 58000),
    ("SAL-MGR", "SAL", "Sales Manager", "Sales", "manager", 113000),
    ("CS-SPEC", "CS", "Customer Success Specialist", "Customer Success", "associate", 65000),
    ("CS-MGR", "CS", "Customer Success Manager", "Customer Success", "manager", 98000),
    ("ENG-SWE", "ENG", "Software Engineer", "Software Engineering", "mid", 122000),
    ("ENG-DE", "ENG", "Data Engineer", "Data Engineering", "senior", 138000),
    ("ENG-QA", "ENG", "QA Engineer", "Quality Engineering", "mid", 99000),
    ("OPS-ASSOC", "OPS", "Operations Associate", "Operations", "associate", 52000),
    ("OPS-ANL", "OPS", "Operations Analyst", "Operations", "mid", 69000),
    ("OPS-SUP", "OPS", "Support Specialist", "Support", "entry", 49000),
)

RECRUITERS = (
    ("R01", "SAL", "lead", {"SAL": "specialist", "CS": "proficient"}),
    ("R02", "CS", "senior", {"CS": "specialist", "SAL": "proficient", "OPS": "proficient"}),
    ("R03", "ENG", "senior", {"ENG": "specialist"}),
    ("R04", "ENG", "recruiter", {"ENG": "proficient"}),
    ("R05", "OPS", "recruiter", {"OPS": "specialist", "CS": "proficient"}),
    ("R06", "SAL", "recruiter", {"SAL": "proficient", "CS": "proficient", "OPS": "proficient"}),
)

LOCATIONS = (
    ("LOC-01", "Alder Campus", "United States", "Central", "hybrid"),
    ("LOC-02", "Juniper Center", "United States", "Eastern", "onsite"),
    ("LOC-03", "Remote United States", "United States", "Distributed", "remote"),
)

SOURCES = (
    ("direct_sourcing", "Direct sourcing", "outbound", 0),
    ("employee_referral", "Employee referral", "referral", 0),
    ("job_boards", "Job boards", "inbound", 1),
    ("agency", "Agency", "agency", 1),
)

STAGES = (
    ("applied", 5, 0),
    ("screened", 7, 0),
    ("interviewed", 7, 0),
    ("final_interview", 7, 1),
    ("offer_preparation", 5, 1),
    ("offer_extended", 5, 1),
    ("offer_accepted", 0, 0),
)


def _calendar_rows(start, end, as_of):
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        last_day = calendar.monthrange(day.year, day.month)[1]
        yield {
            "date": day.isoformat(),
            "year": day.year,
            "quarter": (day.month - 1) // 3 + 1,
            "month_number": day.month,
            "month_name": MONTH_NAMES[day.month],
            "year_month": f"{day.year:04d}-{day.month:02d}",
            "month_start": day.replace(day=1).isoformat(),
            "month_end": day.replace(day=last_day).isoformat(),
            "day_of_week": day.isoweekday(),
            "is_weekend": int(day.isoweekday() > 5),
            "is_month_end": int(day.day == last_day),
            "is_after_snapshot": int(day > as_of),
        }


def _role_rows(currency_code):
    for role_id, unit, title, family, level, annual_salary in ROLE_PROFILES:
        complexity, points, ttf, sourcing = ROLE_ASSUMPTIONS[unit]
        yield {
            "role_id": role_id,
            "business_unit_id": unit,
            "job_title": title,
            "job_family": family,
            "job_level": level,
            "complexity_tier": complexity,
            "workload_points_per_seat": points,
            "expected_ttf_days": ttf,
            "sourcing_difficulty": sourcing,
            "annual_salary_reference": annual_salary,
            "currency_code": currency_code,
        }


def _business_unit_rows(start, end):
    change_date = date(2026, 4, 1)
    for index, (unit, name, function, priority) in enumerate(BUSINESS_UNITS, 1):
        versions = [(start, None, function)]
        if unit == "CS" and change_date <= end:
            new_function = "Customer Experience"
            versions = [(max(start, change_date), None, new_function)]
            if start < change_date:
                versions.insert(0, (start, change_date, function))

        for effective_start, effective_end, function_name in versions:
            yield {
                "business_unit_id": unit,
                "business_unit_name": name,
                "function_name": function_name,
                "cost_center_code": f"CC-{index:02d}",
                "business_unit_leader": f"LDR-{index:02d}",
                "hiring_priority": priority,
                "business_unit_version_id": f"{unit}-{effective_start.isoformat()}",
                "effective_start_date": effective_start.isoformat(),
                "effective_end_date": effective_end.isoformat() if effective_end else None,
            }


def current_business_units(rows):
    """Return the open-ended version of each business unit."""
    return [row for row in rows if not row["effective_end_date"]]


def generate_reference_dimensions(config):
    """Return the nine reference tables as lists of flat CSV-ready row dictionaries."""
    start = date.fromisoformat(config["horizon_start"])
    end = date.fromisoformat(config["horizon_end"])
    as_of = date.fromisoformat(config["as_of_date"])

    return {
        "dim_date": list(_calendar_rows(start, end, as_of)),
        "dim_business_unit": list(_business_unit_rows(start, end)),
        "dim_location": [
            {
                "location_id": location,
                "location_name": name,
                "country": country,
                "region": region,
                "work_arrangement": arrangement,
            }
            for location, name, country, region, arrangement in LOCATIONS
        ],
        "dim_role": list(_role_rows(config["currency_code"])),
        "dim_recruiter": [
            {
                "recruiter_id": recruiter,
                "recruiter_name": f"Recruiter {index}",
                "primary_business_unit_id": unit,
                "recruiter_level": level,
                "employment_start_date": start.isoformat(),
                "employment_end_date": None,
                "is_active_as_of": 1,
                "nominal_capacity_points": config["recruiter_nominal_capacity_points"],
            }
            for index, (recruiter, unit, level, _) in enumerate(RECRUITERS, 1)
        ],
        "dim_recruiter_skill": [
            {
                "recruiter_id": recruiter,
                "business_unit_id": unit,
                "proficiency_level": skills.get(unit, "basic"),
                "is_eligible_for_assignment": int(unit in skills),
            }
            for recruiter, _, _, skills in RECRUITERS
            for unit, _, _, _ in BUSINESS_UNITS
        ],
        "dim_source": [
            {
                "source_id": source,
                "source_name": name,
                "source_category": category,
                "is_paid_source": paid,
            }
            for source, name, category, paid in SOURCES
        ],
        "dim_stage": [
            {
                "stage_id": stage,
                "stage_name": stage,
                "stage_order": order,
                "stage_sla_days": sla_days,
                "is_late_stage": late_stage,
            }
            for order, (stage, sla_days, late_stage) in enumerate(STAGES, 1)
        ],
        "dim_workload_group": [
            {
                "workload_group_id": f"{unit}-{group}",
                "business_unit_id": unit,
                "workload_group_name": f"{name} {group}",
                "description": f"{name} workload and recruiter ownership group {group}",
            }
            for unit, name, _, _ in BUSINESS_UNITS
            for group in ("A", "B")
        ],
    }
