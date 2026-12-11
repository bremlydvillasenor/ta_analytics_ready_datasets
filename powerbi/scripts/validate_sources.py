"""Audit the source release without rewriting it and export portfolio reconciliation."""
import json
import re
import subprocess
import sys
from collections import Counter

from build_model import DATASET, PROJECT, csv_rows, write_csv, write_json

VALIDATION = PROJECT / 'validation'


def profile():
    contract = json.loads((DATASET / 'scripts' / 'audit_schema.json').read_text(encoding='utf-8'))
    detail = []
    for name, spec in contract.items():
        path = next((DATASET / 'data').rglob(f'{name}.csv'))
        rows = csv_rows(path)
        duplicates = len(rows) - len({tuple(row.values()) for row in rows})
        for column in spec['columns']:
            field = column['name']
            populated = [row[field] for row in rows if row[field]]
            observed = Counter(populated)
            is_date = bool(populated and all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', value) for value in observed))
            track_values = bool(re.search('status|scenario|scope|record_type|flag', field))
            detail.append({
                'table': name, 'csv': path.relative_to(DATASET).as_posix(), 'row_count': len(rows),
                'column': field, 'contract_type': column.get('type', column.get('data_type')),
                'key_columns': '; '.join(spec['key']), 'foreign_key_table': column.get('foreign_key', ''),
                'nulls': len(rows) - len(populated), 'distinct_nonempty': len(observed),
                'duplicate_rows': duplicates, 'min_date': min(observed) if is_date else '',
                'max_date': max(observed) if is_date else '',
                'observed_status_or_scope_counts': json.dumps(observed, sort_keys=True) if track_values else '',
            })
    write_csv(VALIDATION / 'source_profile.csv', detail)


def main():
    output = VALIDATION / 'source_audit'
    audit = [sys.executable, '-B', str(DATASET / 'scripts' / 'validate_data.py'), '--report-dir', str(output)]
    subprocess.run(audit, check=True)
    profile()
    checks = csv_rows(output / 'reconciliation_summary.csv')
    prefixes = ('h1.', 'ttf.', 'funnel.h1.', 'source.h1.', 'july.')
    write_csv(VALIDATION / 'data_reconciliation.csv', [row for row in checks if row['test_id'].startswith(prefixes)])
    print(f'{len(checks)} independent baseline checks across all source periods; portfolio checks exported')


if __name__ == '__main__':
    main()
