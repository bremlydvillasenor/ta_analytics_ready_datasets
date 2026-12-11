"""Generate the analytical CSVs from the synthetic hiring plan and operational history."""

import argparse
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


TABLE_DIRECTORIES = {"dimension": "dimensions", "fact": "facts", "mart": "marts"}
SCRIPT_DIR = Path(__file__).resolve().parent


def _runtime_paths():
    parent = SCRIPT_DIR.parent
    if parent.name == ".pipeline_work":
        for directory in ("schema", "historical", "active", "marts"):
            sys.path.append(str(parent / directory))
        return (
            parent / "fact_export",
            parent / "schema" / "generation_config.json",
            parent / "schema" / "schema_contract.json",
            parent / "finance" / "quotas.json",
        )
    config = parent / "config"
    return parent, config / "generation_config.json", config / "schema_contract.json", config / "quotas.json"


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _merge_partition(tables, partition):
    for table, rows in partition.items():
        tables.setdefault(table, []).extend(rows)


def build_tables(config, quotas, facts_only=False):
    """Build conformed dimensions, partitioned facts and, optionally, derived marts."""
    from active import build_active
    from future import build_future
    from historical import build_historical
    from reference_dimensions import current_business_units, generate_reference_dimensions

    dimensions = generate_reference_dimensions(config)
    business_unit_history = dimensions["dim_business_unit"]
    dimensions["dim_business_unit"] = current_business_units(business_unit_history)
    tables = dict(dimensions)
    for build_partition in (build_historical, build_active, build_future):
        _merge_partition(tables, build_partition(config, dimensions, quotas))

    if not facts_only:
        from delivery_marts import build_delivery_marts
        from operations_marts import build_operations_marts

        for build_marts in (build_delivery_marts, build_operations_marts):
            _merge_partition(tables, build_marts(config, tables))
    tables["dim_business_unit"] = business_unit_history
    return tables


def _validate_table_shape(tables, schema):
    missing = sorted(schema.keys() - tables.keys())
    extra = sorted(tables.keys() - schema.keys())
    if missing or extra:
        raise ValueError(f"Unexpected table set. Missing {missing}. Extra {extra}.")

    for table, definition in schema.items():
        columns = {column["name"] for column in definition["columns"]}
        required = {column["name"] for column in definition["columns"] if not column["nullable"]}
        keys = set()
        for row_number, row in enumerate(tables[table], 1):
            missing = sorted(columns - row.keys())
            extra = sorted(row.keys() - columns)
            if missing or extra:
                raise ValueError(f"{table} row {row_number}. Missing columns {missing}. Extra columns {extra}.")
            blanks = sorted(column for column in required if row[column] is None or row[column] == "")
            if blanks:
                raise ValueError(f"{table} row {row_number} has missing required values in {blanks}.")
            key = tuple(row[column] for column in definition["primary_key"])
            if key in keys:
                raise ValueError(f"{table} row {row_number} repeats primary key {key}.")
            keys.add(key)


def _write_table(path, rows, definition):
    columns = [column["name"] for column in definition["columns"]]
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_csv(root, tables, schema):
    """Check record shape and stage the complete export before replacing any CSVs."""
    _validate_table_shape(tables, schema)
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".export-", dir=root) as staging:
        pending = []
        for table, definition in schema.items():
            staged_path = Path(staging) / f"{table}.csv"
            _write_table(staged_path, tables[table], definition)
            category = TABLE_DIRECTORIES[definition["table_type"]]
            destination = root / "data" / category / staged_path.name
            pending.append((staged_path, destination))
        for staged_path, destination in pending:
            destination.parent.mkdir(parents=True, exist_ok=True)
            staged_path.replace(destination)


def main():
    default_root, config_path, schema_path, quotas_path = _runtime_paths()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=default_root, help="Dataset output root")
    parser.add_argument("--facts-only", action="store_true", help="Export dimensions and facts for independent validation")
    args = parser.parse_args()

    config = _load_json(config_path)
    schema = _load_json(schema_path)
    if args.facts_only:
        schema = {table: definition for table, definition in schema.items() if definition["table_type"] != "mart"}
    tables = build_tables(config, _load_json(quotas_path), args.facts_only)
    export_csv(args.root, tables, schema)
    print(f"Exported {len(tables)} analytical tables to {args.root.resolve()}")


if __name__ == "__main__":
    main()
