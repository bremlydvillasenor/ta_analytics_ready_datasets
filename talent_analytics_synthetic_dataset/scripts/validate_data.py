"""Validate exported synthetic Talent Acquisition CSVs against the master prompt."""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from reference_dimensions import current_business_units


START = '2025-01-01'
CUTOFF = '2026-06-30'
END = '2026-12-31'
JULY = '2026-07-01'
ACTIVE_WIP = {'open', 'in_progress'}
SEAT_STATES = ACTIVE_WIP | {'planned', 'on_hold', 'offer_accepted', 'filled', 'cancelled'}
FALLOUT = (
    'qualification_mismatch screening_failure interview_failure compensation_mismatch '
    'competing_offer lengthy_process candidate_unresponsive candidate_withdrawal '
    'location_mismatch requisition_cancelled other'
)
RECRUITER_SCENARIOS = 'current_allocation balanced_allocation'
ENUMS = {
    'dim_business_unit': {'hiring_priority': 'critical high standard'},
    'dim_location': {'work_arrangement': 'remote hybrid onsite'},
    'dim_role': {
        'job_level': 'entry associate mid senior manager',
        'complexity_tier': 'standard moderate complex',
        'sourcing_difficulty': 'low medium high',
    },
    'dim_recruiter': {'recruiter_level': 'associate recruiter senior lead'},
    'dim_recruiter_skill': {'proficiency_level': 'basic proficient specialist'},
    'dim_source': {'source_category': 'outbound referral inbound agency'},
    'dim_candidate': {'experience_band': '0_2 3_5 6_10 10_plus unknown'},
    'fct_hiring_plan': {
        'plan_status': 'approved forecast_only', 'demand_type': 'growth replacement backfill',
    },
    'fct_requisition': {
        'requisition_status_as_of': 'planned open in_progress on_hold filled cancelled closed_partial',
        'priority': 'critical high standard',
        'requisition_type': 'growth replacement backfill',
    },
    'fct_hiring_seat': {'seat_status_as_of': ' '.join(sorted(SEAT_STATES))},
    'fct_seat_status_event': {
        'event_type': 'status_change target_date_change',
        'previous_status': ' '.join(sorted(SEAT_STATES)),
        'new_status': ' '.join(sorted(SEAT_STATES)),
    },
    'fct_recruiter_assignment': {
        'assignment_reason': 'initial_assignment workload_transfer specialization closure',
    },
    'fct_application': {
        'application_status_as_of': 'active rejected withdrawn offer_declined offer_accepted closed_other',
        'fallout_reason': FALLOUT,
    },
    'fct_application_stage_event': {
        'stage_outcome': 'progressed rejected withdrawn active completed',
    },
    'fct_interview': {
        'interview_type': 'recruiter_screen hiring_manager technical final',
        'interview_status': 'completed cancelled no_show',
        'interview_outcome': 'pass fail pending_feedback',
    },
    'fct_offer': {
        'offer_response_status': 'pending accepted declined withdrawn',
        'fulfillment_status': 'not_applicable pending_start started candidate_withdrew rescinded',
    },
    'fct_employment': {
        'employment_status_as_of': 'active terminated', 'exit_type': 'voluntary involuntary contract_end',
    },
    'fct_recruiter_capacity': {'capacity_record_type': 'historical_actual planning_assumption'},
    'fct_scenario_allocation': {'scenario_id': RECRUITER_SCENARIOS},
    'fct_planning_assumption': {
        'unit': 'days ratio points candidates_per_seat',
        'assumption_type': 'illustrative historically_calibrated',
    },
    'mart_hiring_delivery_monthly': {'record_type': 'historical_actual future_plan'},
    'mart_seat_snapshot': {
        'seat_status': ' '.join(sorted(SEAT_STATES)),
        'primary_risk_reason': 'thin_pipeline stage_delay on_track not_applicable',
    },
    'mart_funnel_cohort_monthly': {'cohort_scope': 'all_observed closed_as_of'},
    'mart_capacity_workload_group': {'primary_risk_signal': 'thin_pipeline stage_delay on_track'},
    'mart_recruiter_capacity_scenario': {'scenario_id': RECRUITER_SCENARIOS},
    'mart_hiring_forecast_monthly': {
        'scenario_id': RECRUITER_SCENARIOS + ' h2_base_plan',
        'binding_constraint': 'demand pipeline capacity multiple',
        'forecast_method': 'snapshot_capacity_heuristic top_down_planning',
    },
}
ACTUAL_DATES = {
    'dim_recruiter': 'employment_start_date employment_end_date',
    'dim_candidate': 'first_seen_date',
    'fct_hiring_plan': 'plan_published_date',
    'fct_requisition': 'requested_date approval_date open_date close_date',
    'fct_hiring_seat': 'actual_start_date cancellation_date',
    'fct_seat_status_event': 'event_date',
    'fct_recruiter_assignment': 'assignment_start_date assignment_end_date',
    'fct_application': 'application_date application_close_date',
    'fct_application_stage_event': 'stage_entry_date stage_exit_date',
    'fct_interview': 'scheduled_date completed_date feedback_date',
    'fct_offer': 'offer_extended_date offer_response_date fulfillment_event_date',
    'fct_employment': 'actual_start_date actual_exit_date',
    'fct_recruiter_capacity': 'known_as_of_date',
    'fct_planning_assumption': 'known_as_of_date',
    'mart_pipeline_snapshot': 'stage_entry_date',
    'mart_funnel_cohort_monthly': 'cohort_month',
    'mart_source_quality_monthly': 'start_cohort_month',
    'mart_recruiter_daily_workload': 'snapshot_date',
}
AS_OF_FIELDS = {'as_of_date', 'scenario_as_of_date', 'forecast_as_of_date'}
RATIO_EXCEPTIONS = {'pipeline_coverage_ratio', 'capacity_utilization', 'hiring_attainment_rate'}
ZERO_OR_POSITIVE = {
    'approved_fte', 'approved_hiring_demand', 'workload_points_per_seat', 'workload_points',
    'nominal_capacity_points', 'effective_capacity_points', 'active_workload_points', 'demand_points',
    'assigned_workload_points', 'overload_points', 'spare_capacity_points', 'approved_planned_starts',
    'projected_late_stage_candidates', 'projected_start_capacity',
}
REPORT_FIELDS = (
    'test_id', 'description', 'expected_value', 'observed_value', 'status',
    'affected_table', 'error_explanation',
)
JOIN_FIELDS = (
    'child_table', 'child_column', 'parent_table', 'parent_column', 'child_rows_before',
    'parent_rows_before', 'nullable_child_rows', 'orphan_rows', 'rows_after_inner_join',
    'rows_after_left_join', 'fanout_rows',
)


def group_by(rows, field):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[field]].append(row)
    return grouped


def index_by(rows, field):
    return {row[field]: row for row in rows}


def dec(value):
    return Decimal(str(value))


def ratio(numerator, denominator):
    return dec(numerator) / dec(denominator) if denominator else None


def month(day):
    return day[:7] + '-01'


def days_after(later, earlier):
    return (date.fromisoformat(later) - date.fromisoformat(earlier)).days


def printable(value):
    return 'null' if value is None else str(value)


class Results:
    def __init__(self):
        self.rows = []
        self.reconciliations = []
        self.join_rows = []

    def check(self, test_id, description, affected_table, expected, observed,
              *, tolerance=None, reconciliation=False, error=''):
        if tolerance is None:
            passed = observed == expected
        else:
            passed = (observed is not None and expected is not None
                      and abs(dec(observed) - dec(expected)) <= dec(tolerance))
        row = {
            'test_id': test_id, 'description': description, 'expected_value': printable(expected),
            'observed_value': printable(observed), 'status': 'PASS' if passed else 'FAIL',
            'affected_table': affected_table,
            'error_explanation': '' if passed else error or 'Observed value differs from expected.',
        }
        self.rows.append(row)
        if reconciliation:
            self.reconciliations.append(row)
        return passed

    def expected(self, test_id, description, affected_table, expected, observed, *, tolerance=None):
        return self.check(test_id, description, affected_table, expected, observed,
                          tolerance=tolerance, reconciliation=True)

    def violations(self, test_id, description, affected_table, failures):
        failures = list(failures)
        sample = '; '.join(str(item) for item in failures[:4])
        return self.check(test_id, description, affected_table, 0, len(failures), error=sample)

    @property
    def failures(self):
        return sum(row['status'] == 'FAIL' for row in self.rows)

    def write(self, root):
        root.mkdir(parents=True, exist_ok=True)
        for name, fields, rows in (
            ('validation_report.csv', REPORT_FIELDS, self.rows),
            ('reconciliation_summary.csv', REPORT_FIELDS, self.reconciliations),
            ('join_audit.csv', JOIN_FIELDS, self.join_rows),
        ):
            with (root / name).open('w', newline='', encoding='utf-8') as output:
                writer = csv.DictWriter(output, fields)
                writer.writeheader()
                writer.writerows(rows)


def valid_value(value, kind):
    if kind == 'STRING':
        return bool(value.strip())
    if kind == 'INT':
        return bool(re.fullmatch(r'-?[0-9]+', value))
    if kind == 'BOOL':
        return value in {'0', '1'}
    if kind == 'DATE':
        try:
            return date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False
    if kind == 'DECIMAL':
        try:
            return dec(value).is_finite() and bool(re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?', value))
        except InvalidOperation:
            return False
    raise ValueError(f'Unknown audit type {kind}')


def csv_path(root, table):
    folder = {'dim': 'dimensions', 'fct': 'facts', 'mart': 'marts'}[table.split('_', 1)[0]]
    return root / 'data' / folder / f'{table}.csv'


def load_tables(root, schema, results):
    tables = {}
    for table, contract in schema.items():
        path = csv_path(root, table)
        if not results.check(f'file.{table}', 'Required UTF-8 table CSV exists', table, True, path.is_file()):
            continue
        try:
            with path.open(newline='', encoding='utf-8-sig') as source:
                reader = csv.DictReader(source, strict=True)
                columns = [field['name'] for field in contract['columns']]
                if not results.check(f'columns.{table}', 'Exact ordered column names', table, columns,
                                     reader.fieldnames):
                    continue
                rows = list(reader)
                sizes_ok = results.violations(f'width.{table}', 'Complete CSV records', table,
                                              (i for i, row in enumerate(rows, 2)
                                               if None in row or None in row.values()))
                if sizes_ok:
                    tables[table] = rows
        except (UnicodeError, csv.Error, OSError) as exc:
            results.check(f'read.{table}', 'Valid UTF-8 CSV encoding and syntax', table, True, False,
                          error=str(exc))
    return tables


def check_column(rows, table, field, results):
    name, kind = field['name'], field['type']
    tag = f'{table}.{name}'
    nonblank = [(i, row[name]) for i, row in enumerate(rows, 2) if row[name] != '']
    if not field.get('nullable'):
        results.violations(f'null.{tag}', 'Required values are populated', table,
                           (i for i, row in enumerate(rows, 2) if not row[name]))
    invalid = [(i, value) for i, value in nonblank if not valid_value(value, kind)]
    if not results.violations(f'type.{tag}', f'Non-null values have type {kind}', table, invalid):
        return
    enum = ENUMS.get(table, {}).get(name)
    if enum:
        allowed = set(enum.split())
        results.violations(f'enum.{tag}', f'Allowed values are {enum}', table,
                           ((i, value) for i, value in nonblank if value not in allowed))
    if kind == 'DATE':
        low, high = START, END
        if name in ACTUAL_DATES.get(table, '').split():
            high = CUTOFF
        if name in AS_OF_FIELDS:
            low = high = CUTOFF
        results.violations(f'date_bounds.{tag}', f'Date is in [{low}, {high}]', table,
                           ((i, value) for i, value in nonblank if not low <= value <= high))
    if kind in {'INT', 'DECIMAL'}:
        bounded_ratio = name.startswith('assumed_start_probability') or name == 'capacity_factor' or (
            name.endswith(('_rate', '_probability', '_pct')) and name not in RATIO_EXCEPTIONS
        )
        if bounded_ratio:
            results.violations(f'ratio.{tag}', 'Ratio between 0 and 1', table,
                               ((i, value) for i, value in nonblank if not 0 <= dec(value) <= 1))
        if name in ZERO_OR_POSITIVE:
            results.violations(f'positive.{tag}', 'Value is nonnegative', table,
                               ((i, value) for i, value in nonblank if dec(value) < 0))
        if name == 'expected_ttf_days':
            results.violations(f'positive.{tag}', 'Expected time to fill is positive', table,
                               ((i, value) for i, value in nonblank if dec(value) <= 0))


def check_business_unit_history(rows, results):
    invalid = []
    for unit, versions in group_by(rows, 'business_unit_id').items():
        versions.sort(key=lambda row: row['effective_start_date'])
        expected_start = START
        for version in versions:
            start, end = version['effective_start_date'], version['effective_end_date']
            if start != expected_start or (end and end <= start):
                invalid.append(version['business_unit_version_id'])
            expected_start = end
        if expected_start:
            invalid.append(f'{unit} has no open-ended version')
    results.violations('scd.dim_business_unit', 'Business unit versions cover the calendar without gaps or overlaps',
                       'dim_business_unit', invalid)


def check_keys_and_joins(tables, schema, results):
    for table, rows in tables.items():
        contract = schema[table]
        keys = [tuple(row[col] for col in contract['key']) for row in rows]
        results.violations(f'pk_null.{table}', 'Primary keys are populated', table,
                           (key for key in keys if not all(key)))
        results.violations(f'pk_unique.{table}', 'Primary keys are unique', table,
                           (key for key, count in Counter(keys).items() if count > 1))
        for field in contract['columns']:
            check_column(rows, table, field, results)
            child_col = field['name']
            parent = field.get('foreign_key')
            if field.get('unique'):
                results.violations(f'unique.{table}.{child_col}', 'Alternate key is unique', table,
                                   (key for key, count in Counter(
                                       row[child_col] for row in rows if row[child_col]
                                   ).items() if count > 1))
            if not parent or parent not in tables:
                continue
            parent_rows = tables[parent]
            if parent == 'dim_business_unit':
                parent_col = 'business_unit_id'
                parent_rows = current_business_units(parent_rows)
            else:
                parent_col, = schema[parent]['key']
            parent_counts = Counter(row[parent_col] for row in parent_rows)
            child_values = [row[child_col] for row in rows]
            orphans = [key for key in child_values if key and key not in parent_counts]
            fanout = sum(max(parent_counts[value] - 1, 0) for value in child_values if value)
            results.violations(f'fk.{table}.{child_col}', f'References {parent}.{parent_col}', table, orphans)
            results.check(f'fanout.{table}.{child_col}', 'Dimension or parent lookup adds no duplicate rows',
                          table, 0, fanout)
            results.join_rows.append({
                'child_table': table, 'child_column': child_col, 'parent_table': parent,
                'parent_column': parent_col, 'child_rows_before': len(rows),
                'parent_rows_before': len(parent_rows), 'nullable_child_rows': child_values.count(''),
                'orphan_rows': len(orphans),
                'rows_after_inner_join': sum(parent_counts[value] for value in child_values if value),
                'rows_after_left_join': len(rows) + fanout, 'fanout_rows': fanout,
            })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1],
                        help='Dataset folder containing data and validation directories')
    parser.add_argument('--report-dir', type=Path, help='Optional separate output directory')
    parser.add_argument('--facts-only', action='store_true', help='Validate the pre-mart export')
    args = parser.parse_args()
    from audit_integrity import check_integrity
    from audit_marts import check_marts
    from audit_reconciliation import check_reconciliations

    results = Results()
    schema = json.loads(Path(__file__).with_name('audit_schema.json').read_text(encoding='utf-8'))
    if args.facts_only:
        schema = {name: item for name, item in schema.items() if not name.startswith('mart_')}
    tables = load_tables(args.root, schema, results)
    check_keys_and_joins(tables, schema, results)
    if 'dim_business_unit' in tables:
        check_business_unit_history(tables['dim_business_unit'], results)
    if not results.failures:
        tables['dim_business_unit'] = current_business_units(tables['dim_business_unit'])
        check_integrity(tables, results)
        check_reconciliations(tables, results)
        if not args.facts_only and not results.failures:
            check_marts(tables, results)
    results.write(args.report_dir or args.root / 'validation')
    print(f'{len(results.rows)} checks, {results.failures} failures, '
          f'{len(results.join_rows)} joins audited')
    return bool(results.failures)


if __name__ == '__main__':
    raise SystemExit(main())
