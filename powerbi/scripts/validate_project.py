"""Validate Microsoft PBIR schemas and locally validate model/report references."""
import json
import re
import tempfile
from itertools import combinations
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from jsonschema.validators import validator_for
from referencing import Registry, Resource

from build_model import MODEL, PROJECT, REPORT, STEM, csv_rows, write_json


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def official_schema(uri):
    url = urlparse(uri)
    if url.netloc not in {'developer.microsoft.com', 'raw.githubusercontent.com'}:
        raise ValueError(f'Unexpected schema host: {uri}')
    folder = Path(tempfile.gettempdir()) / 'talent-acquisition-schemas'
    folder.mkdir(exist_ok=True)
    local = folder / (re.sub(r'[^A-Za-z0-9.-]', '_', uri) + '.json')
    if not local.exists():
        with urlopen(Request(uri, headers={'User-Agent': 'Power BI project schema validator'}), timeout=30) as response:
            local.write_bytes(response.read())
    return read_json(local)


def registry_loader(uri):
    return Resource.from_contents(official_schema(uri))


def items(value, key):
    if isinstance(value, dict):
        for name, sub in value.items():
            if name == key:
                yield sub
            yield from items(sub, key)
    elif isinstance(value, list):
        for sub in value:
            yield from items(sub, key)


def tmdl_inventory():
    inventory = {}
    dax = {}
    for file in sorted((MODEL / 'tables').glob('*.tmdl')):
        content = file.read_text(encoding='utf-8-sig')
        name = re.search(r'^table (.+)$', content, re.MULTILINE)[1].strip("'")
        columns = set()
        measures = set()
        for kind, item in re.findall(r'^\t(column|measure) (.+?)(?: =.*)?$', content, re.MULTILINE):
            (columns if kind == 'column' else measures).add(item.strip("'"))
        inventory[name] = {'Column': columns, 'Measure': measures}
        for measure in measures:
            dax[measure] = name
    return inventory, dax


def main():
    validations = []

    def check(label, status, detail=''):
        validations.append({'check': label, 'passed': bool(status), 'detail': detail})

    base = REPORT.parent
    schemas = Registry(retrieve=registry_loader)
    for path in sorted(item for item in base.rglob('*') if item.is_file() and '.pbi' not in item.parts and
                       (item.suffix == '.json' or item.name == '.platform')):
        doc = read_json(path)
        uri = doc.get('$schema')
        if path.name == 'TalentAcquisition.json':
            uri = ('https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/'
                   'Report%20Theme%20JSON%20Schema/reportThemeSchema-2.160.json')
        if uri:
            try:
                schema = official_schema(uri)
                validator = validator_for(schema)(schema, registry=schemas)
                errors = [f'{error.json_path}: {error.message}' for error in validator.iter_errors(doc)]
            except Exception as error:
                errors = [str(error)]
            check(f'Schema {path.relative_to(PROJECT)}', not errors, '; '.join(errors))

    model_reference = read_json(base / 'definition.pbir')['datasetReference']['byPath']['path']
    entry_reference = read_json(PROJECT / f'{STEM}.pbip')['artifacts'][0]['report']['path']
    check('PBIP entry resolves to PBIR folder', (PROJECT / entry_reference).resolve() == base.resolve())
    check('PBIR resolves to local model folder', (base / model_reference).resolve() == MODEL.parent.resolve())
    inventory, dax = tmdl_inventory()
    catalog = csv_rows(PROJECT / 'documentation' / 'measure_catalog.csv')
    check('DAX catalog matches TMDL inventory', set(dax) == {row['measure_name'] for row in catalog})
    for row in catalog:
        clean = re.sub(r'"(?:[^"]|"")*"', '', row['dax_expression'])
        references = set(re.findall(r"'([^']+)'\[([^\]]+)\]", clean))
        missing = [(table, field) for table, field in references
                   if field not in inventory.get(table, {}).get('Column', ())]
        clean = re.sub(r"'[^']+'\[[^\]]+\]", '', clean)
        missing += [name for name in re.findall(r'\[([^\]]+)\]', clean) if name not in dax and not name.startswith('@')]
        check('DAX references ' + row['measure_name'], not missing, repr(missing) if missing else '')

    relation = (MODEL / 'relationships.tmdl').read_text(encoding='utf-8-sig')
    relationships = re.split(r'^relationship ', relation.strip(), flags=re.MULTILINE)[1:]
    relationship_ids = {block.splitlines()[0] for block in relationships}
    check('Unique relationship IDs', bool(relationship_ids) and len(relationship_ids) == len(relationships))
    endpoint_pattern = r"^\s*(fromColumn|toColumn): ('(?:[^']|'')+'|[\w$]+)\.('(?:[^']|'')+'|[\w$]+)$"
    for block in relationships:
        identifier = block.splitlines()[0]
        endpoints = re.findall(endpoint_pattern, block, re.MULTILINE)
        check(f'Relationship has two endpoints {identifier}', {side for side, *_ in endpoints} == {'fromColumn', 'toColumn'})
        for side, table, column in endpoints:
            table = table.strip("'").replace("''", "'")
            column = column.strip("'").replace("''", "'")
            check(f'Relationship {identifier} {side} {table}.{column}',
                  column in inventory.get(table, {}).get('Column', ()))

    pages = read_json(REPORT / 'pages' / 'pages.json')
    page_paths = list((REPORT / 'pages').glob('*/page.json'))
    check('One visible page and valid page metadata',
          len(page_paths) == 1 and [p.parent.name for p in page_paths] == pages['pageOrder'] and
          pages['activePageName'] in pages['pageOrder'])
    for path in page_paths:
        page = read_json(path)
        visuals = {file.parent.name: read_json(file) for file in path.parent.glob('visuals/*/visual.json')}
        check('Unique visual IDs and deterministic tab order',
              all(name == doc['name'] for name, doc in visuals.items()) and
              len({doc['position']['tabOrder'] for doc in visuals.values()}) == len(visuals))
        roles = {'card': {'Values'}, 'slicer': {'Values'}, 'lineChart': {'Category', 'Y'},
                 'barChart': {'Category', 'Y'}, 'pivotTable': {'Rows', 'Values'},
                 'textbox': set(), 'actionButton': set()}
        for name, visual in visuals.items():
            config = visual['visual']
            kind = config['visualType']
            query = config.get('query', {}).get('queryState', {})
            check(f'Native visual type and required roles {name}', kind in roles and roles[kind] <= set(query))
            box = visual['position']
            check(f'Visual is inside canvas {name}', box['x'] >= 0 and box['y'] >= 0 and
                  box['x'] + box['width'] <= page['width'] and box['y'] + box['height'] <= page['height'])
        overlaps = []
        for (left_id, left), (right_id, right) in combinations(visuals.items(), 2):
            a, b = left['position'], right['position']
            overlap = (a['x'] < b['x'] + b['width'] and b['x'] < a['x'] + a['width'] and
                       a['y'] < b['y'] + b['height'] and b['y'] < a['y'] + a['height'])
            if overlap:
                overlaps.append(f'{left_id}, {right_id}')
        check('Visuals do not overlap', not overlaps, '; '.join(overlaps))
        for item in page.get('visualInteractions', []):
            check('Visual interaction resolves', item['source'] in visuals and item['target'] in visuals and
                  item['source'] != item['target'])
        for name, document in [('page', page), *visuals.items()]:
            for kind in ('Measure', 'Column'):
                for binding in items(document, kind):
                    if not isinstance(binding, dict) or 'Property' not in binding:
                        continue
                    table = binding.get('Expression', {}).get('SourceRef', {}).get('Entity')
                    if table:
                        col = binding['Property']
                        check(f'Visual binding {name} {table}.{col}', col in inventory.get(table, {}).get(kind, ()))
        bookmark_dir = REPORT / 'bookmarks'
        bookmark_list = read_json(bookmark_dir / 'bookmarks.json')
        bookmark_files = {doc['name']: doc for doc in map(read_json, bookmark_dir.glob('*.bookmark.json'))}
        check('Bookmark index matches stored files',
              {item['name'] for item in bookmark_list['items']} == set(bookmark_files))
        for name, bookmark in bookmark_files.items():
            state = bookmark['explorationState']
            check(f'Bookmark active page exists {name}', state['activeSection'] in pages['pageOrder'])
            for section, saved in state.get('sections', {}).items():
                check(f'Bookmark section exists {name} {section}', section in pages['pageOrder'])
                if section == page['name']:
                    check(f'Bookmark visual state resolves {name}', set(saved.get('visualContainers', {})) <= set(visuals))
    report = read_json(REPORT / 'report.json')
    for pack in report['resourcePackages']:
        for item in pack['items']:
            resource = base / 'StaticResources' / pack['type'] / item['path']
            check(f'Resource {resource.name}', resource.is_file())

    failures = [item for item in validations if not item['passed']]
    write_json(PROJECT / 'validation' / 'schema_validation_report.json', {
        'checks': len(validations), 'failures': len(failures), 'results': validations,
    })
    for failure in failures:
        print(failure['check'], failure['detail'])
    print(f'{len(validations)} schema and project checks, {len(failures)} failures')
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
