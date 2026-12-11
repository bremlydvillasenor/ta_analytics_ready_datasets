"""Write the Talent Acquisition PBIP model using the supplied blank project."""
import csv
import json
import shutil
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

PROJECT = Path(__file__).resolve().parents[1]
WORKSPACE = PROJECT.parent
DATASET = WORKSPACE / 'talent_analytics_synthetic_dataset'
STEM = 'Talent Acquisition Report'
MODEL = PROJECT / f'{STEM}.SemanticModel' / 'definition'
REPORT = PROJECT / f'{STEM}.Report' / 'definition'
MEASURES = 'Talent Measures'
HISTORY = 'Reporting Calendar'
FORECAST = 'Forecast Calendar'
DIMENSIONS = {
    HISTORY: 'dim_date', FORECAST: 'dim_date', 'Business Unit': 'dim_business_unit',
    'Recruitment Source': 'dim_source', 'Recruiter': 'dim_recruiter',
}
FACTS = {
    'Hiring Delivery': 'mart_hiring_delivery_monthly',
    'Seat Snapshot': 'mart_seat_snapshot',
    'Pipeline Snapshot': 'mart_pipeline_snapshot',
    'Funnel Cohort': 'mart_funnel_cohort_monthly',
    'Source Quality': 'mart_source_quality_monthly',
    'Capacity Scenario': 'mart_recruiter_capacity_scenario',
    'Hiring Forecast': 'mart_hiring_forecast_monthly',
    'Planning Assumptions': 'fct_planning_assumption',
    'Offer Outcomes': 'fct_offer',
}
DISPLAY = {
    'date': 'Date', 'year': 'Year', 'year_month': 'Year Month', 'month_name': 'Month',
    'business_unit_name': 'Business Unit', 'source_name': 'Recruitment Source',
    'recruiter_name': 'Recruiter', 'scenario_id': 'Scenario',
}
TYPE_MAP = {
    'INT': ('int64', 'Int64.Type'), 'DECIMAL': ('double', 'type number'),
    'DATE': ('dateTime', 'type date'), 'STRING': ('string', 'type text'),
    'BOOL': ('int64', 'Int64.Type'),
}
RELATIONSHIPS = []
COLUMNS = {}
SOURCES = {}


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8', newline='\n')


def write_json(path, content):
    write(path, json.dumps(content, indent=2, ensure_ascii=False) + '\n')


def write_csv(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8-sig') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


DICTIONARY = csv_rows(DATASET / 'documentation' / 'data_dictionary.csv')


def tag(value):
    return str(uuid5(NAMESPACE_URL, f'talent-acquisition-project/{value}'))


def quote(identifier):
    return f"'{identifier.replace(chr(39), chr(39) * 2)}'"


def description(text, indentation=''):
    return f'{indentation}/// {" ".join(text.split())}\n'


def model_name(column):
    return DISPLAY.get(column, column)


def field(table, column):
    return f'{quote(table)}[{model_name(column)}]'


def seed():
    # The supplied report and semantic model keep their original relative identity and schema versions.
    entry = PROJECT / f'{STEM}.pbip'
    if entry.exists():
        return
    for suffix in ('.Report', '.SemanticModel'):
        name = STEM + suffix
        shutil.copytree(WORKSPACE / name, PROJECT / name, ignore=shutil.ignore_patterns('.pbi'))
    shutil.copy2(WORKSPACE / entry.name, entry)
    write(PROJECT / '.gitignore', '**/.pbi/\n**/__pycache__/\n')


def metadata(table):
    return [row for row in DICTIONARY if row['table_name'] == table]


def source_path(table):
    prefix = {'dim': 'dimensions', 'mart': 'marts', 'fct': 'facts'}[table.split('_')[0]]
    return f'{prefix}/{table}.csv'


def offer_query(typed):
    """Add conformed keys and approval date without changing the offer grain."""
    return typed + """,
    Applications = Table.TransformColumnTypes(ReadCsv("facts/fct_application.csv"),
        {{"application_date", type date}}, "en-US"),
    Requisitions = Table.TransformColumnTypes(ReadCsv("facts/fct_requisition.csv"),
        {{"approval_date", type date}}, "en-US"),
    ApplicationJoin = Table.NestedJoin(Typed, {"application_id"}, Applications, {"application_id"}, "Application", JoinKind.LeftOuter),
    ApplicationFields = Table.ExpandTableColumn(ApplicationJoin, "Application", {"requisition_id", "application_date", "source_id"}),
    RequisitionJoin = Table.NestedJoin(ApplicationFields, {"requisition_id"}, Requisitions, {"requisition_id"}, "Requisition", JoinKind.LeftOuter),
    Result = Table.ExpandTableColumn(RequisitionJoin, "Requisition", {"approval_date", "business_unit_id", "role_id", "location_id"})
in
    Result"""


def import_table(name, dataset_table):
    rows = metadata(dataset_table)
    if name == 'Offer Outcomes':
        extra = [('fct_application', ['requisition_id', 'application_date', 'source_id']),
                 ('fct_requisition', ['approval_date', 'business_unit_id', 'role_id', 'location_id'])]
    else:
        extra = []
    fields = rows + [row for table, fields in extra for row in metadata(table) if row['column_name'] in fields]
    date_types = {'DATE': 'yyyy-MM-dd'}
    primary = [row['column_name'] for row in fields if row['is_primary_key'] == '1']
    key = 'business_unit_id' if name == 'Business Unit' else primary[0] if len(primary) == 1 else None
    table_desc = rows[0]['table_grain']
    if name == 'Business Unit':
        table_desc = 'One current version per business unit. Historical facts use stable business unit IDs.'
    if name in (HISTORY, FORECAST):
        table_desc += ' Historical event date role.' if name == HISTORY else ' Independent planning month date role.'
    lines = [description(table_desc).rstrip(), f'table {quote(name)}',
             f'\tlineageTag: {tag(name)}']
    if name in FACTS or name == FORECAST:
        lines.append('\tisHidden')
    if name in (HISTORY, FORECAST):
        lines.append('\tdataCategory: Time')
    COLUMNS[name] = set()
    SOURCES[name] = source_path(dataset_table)
    for row in fields:
        original = row['column_name']
        column = model_name(original)
        dtype = row['data_type']
        tabular_type = TYPE_MAP[dtype][0]
        COLUMNS[name].add(column)
        lines += ['', description(row['column_description'], '\t').rstrip(),
                  f'\tcolumn {quote(column)}', f'\t\tdataType: {tabular_type}',
                  f'\t\tlineageTag: {tag(name + "/" + column)}']
        if name in FACTS or original not in DISPLAY or original == 'scenario_id':
            lines.append('\t\tisHidden')
        if original == key:
            lines.append('\t\tisKey')
        if dtype in date_types:
            lines.append(f'\t\tformatString: {date_types[dtype]}')
        if original == 'month_name':
            lines.append('\t\tsortByColumn: month_number')
        if original == 'year_month':
            lines.append('\t\tsortByColumn: month_start')
        lines += ['\t\tsummarizeBy: none', f'\t\tsourceColumn: {original}']
    types = ', '.join(f'{{"{row["column_name"]}", {TYPE_MAP[row["data_type"]][1]}}}' for row in rows)
    typed = f'let\n    Source = ReadCsv("{source_path(dataset_table)}"),\n    Typed = Table.TransformColumnTypes(Source, {{{types}}}, "en-US")'
    query = offer_query(typed) if name == 'Offer Outcomes' else typed + '\nin\n    Typed'
    if name == 'Business Unit':
        query = typed + ',\n    Current = Table.SelectRows(Typed, each [effective_end_date] = null)\nin\n    Current'
    lines += ['', f'\tpartition {quote(name)} = m', '\t\tmode: import', '\t\tsource =']
    lines += ['\t\t\t\t' + line for line in query.splitlines()]
    write(MODEL / 'tables' / f'{name}.tmdl', '\n'.join(lines) + '\n')


def funnel_stages():
    name = 'Funnel Stage'
    COLUMNS[name] = {'Stage', 'Stage Order'}
    write(MODEL / 'tables' / f'{name}.tmdl', f"""/// Ordered labels for application cohort stages.
table '{name}'
	lineageTag: {tag(name)}

	column Stage
		dataType: string
		sortByColumn: 'Stage Order'
		summarizeBy: none
		sourceColumn: Stage

	column 'Stage Order'
		dataType: int64
		isHidden
		isKey
		summarizeBy: none
		sourceColumn: Stage Order

	partition '{name}' = m
		mode: import
		source =
				#table(type table [Stage = text, #"Stage Order" = Int64.Type],
				    {{{{"Applications", 1}}, {{"Screened", 2}}, {{"Interviewed", 3}},
				      {{"Decided offers", 4}}, {{"Accepted offers", 5}}}})
""")


def relationship(child, foreign_key, dimension, key, active=True):
    assert model_name(foreign_key) in COLUMNS[child]
    assert model_name(key) in COLUMNS[dimension]
    RELATIONSHIPS.append((child, model_name(foreign_key), dimension, model_name(key), active))


def relationships():
    for table in ('Hiring Delivery', 'Seat Snapshot', 'Pipeline Snapshot', 'Funnel Cohort',
                  'Source Quality', 'Hiring Forecast', 'Offer Outcomes'):
        relationship(table, 'business_unit_id', 'Business Unit', 'business_unit_id')
    for table in ('Funnel Cohort', 'Source Quality', 'Offer Outcomes'):
        relationship(table, 'source_id', 'Recruitment Source', 'source_id')
    relationship('Capacity Scenario', 'recruiter_id', 'Recruiter', 'recruiter_id')
    for table, date in [('Hiring Delivery', 'month_start'), ('Funnel Cohort', 'cohort_month'),
                        ('Source Quality', 'start_cohort_month'), ('Offer Outcomes', 'offer_response_date')]:
        relationship(table, date, HISTORY, 'date')
    for table in ('Hiring Forecast', 'Planning Assumptions', 'Capacity Scenario'):
        relationship(table, 'forecast_month', FORECAST, 'date')
    for date in ('approval_date', 'application_date'):
        relationship('Offer Outcomes', date, HISTORY, 'date', False)
    relationship('Seat Snapshot', 'target_start_date', FORECAST, 'date', False)
    blocks = []
    for child, foreign_key, dimension, key, active in RELATIONSHIPS:
        settings = [f'relationship {tag(child + "/" + foreign_key + "/" + dimension)}']
        if not active:
            settings += ['\tisActive: false']
        settings += [f'\tfromColumn: {quote(child)}.{quote(foreign_key)}',
                     f'\ttoColumn: {quote(dimension)}.{quote(key)}']
        blocks.append('\n'.join(settings))
    write(MODEL / 'relationships.tmdl', '\n\n'.join(blocks) + '\n')


def expressions():
    root = str(DATASET / 'data').replace('"', '""')
    write(MODEL / 'expressions.tmdl', f"""/// Local root of the validated CSV release. Set this parameter after cloning.
expression pDataRoot = "{root}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
	lineageTag: {tag('pDataRoot')}
	queryGroup: 'Source settings'

/// UTF-8 CSV reader with normalized empty fields.
expression ReadCsv =
		(relativePath as text) as table =>
		let
		    Path = Text.TrimEnd(pDataRoot, {{"/", Character.FromNumber(92)}}) & "/" & relativePath,
		    Raw = Csv.Document(File.Contents(Path), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
		    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
		    Normalized = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers))
		in
		    Normalized
	lineageTag: {tag('ReadCsv')}
	queryGroup: 'Source settings'
""")


def build():
    from measures import build_measures

    seed()
    for name, table in (DIMENSIONS | FACTS).items():
        import_table(name, table)
    funnel_stages()
    relationships()
    expressions()
    measure_catalog = build_measures()
    model = (WORKSPACE / f'{STEM}.SemanticModel' / 'definition' / 'model.tmdl').read_text(encoding='utf-8-sig')
    model += '\nqueryGroup \'Source settings\'\n\n'
    model += '\n'.join(f'ref table {quote(name)}' for name in COLUMNS) + '\n'
    write(MODEL / 'model.tmdl', model)
    write_csv(PROJECT / 'documentation' / 'measure_catalog.csv', measure_catalog)
    print(f'{len(DIMENSIONS) + len(FACTS)} CSV-import tables, {len(RELATIONSHIPS)} relationships, {len(measure_catalog)} DAX measures')


if __name__ == '__main__':
    # Import by its canonical module name so the measure writer shares metadata.
    from build_model import build as build_project
    build_project()
