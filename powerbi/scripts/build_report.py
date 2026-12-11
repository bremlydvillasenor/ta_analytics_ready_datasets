"""Generate native PBIR visuals on the blank project's existing page."""
import json

from build_model import HISTORY, MEASURES, PROJECT, REPORT, tag, write_csv, write_json

SCHEMAS = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition'
NAVY, TEAL, SLATE = '#173B50', '#197D8C', '#94A3B8'
INK, MUTED, BORDER, CANVAS, WHITE = '#1E293B', '#64748B', '#E2E8F0', '#F1F5F9', '#FFFFFF'
GOOD, WARN, BAD = '#16847B', '#D19A45', '#C45449'
FONT = 'Segoe UI'
MONTHS = [f'2026-{month:02d}' for month in range(1, 7)]
HISTORICAL_MONTHS = [f'2025-{month:02d}' for month in range(1, 13)] + MONTHS
VISUALS = {}
CATALOG = []


def schema(kind, version):
    return f'{SCHEMAS}/{kind}/{version}/schema.json'


def id_for(key):
    return tag('report/' + key).replace('-', '')[:20]


def lit(value):
    if isinstance(value, bool):
        encoded = str(value).lower()
    elif isinstance(value, int | float):
        encoded = f'{value}D'
    else:
        encoded = "'" + value.replace("'", "''") + "'"
    return {'expr': {'Literal': {'Value': encoded}}}


def field(entity, name, kind='Column'):
    return {kind: {'Expression': {'SourceRef': {'Entity': entity}}, 'Property': name}}


def measure(name):
    return {'expr': field(MEASURES, name, 'Measure')}


def color(value):
    return {'solid': {'color': lit(value) if isinstance(value, str) else value}}


def obj(**properties):
    return [{'properties': properties}]


def padding(left, top, right, bottom):
    return obj(left=lit(left), top=lit(top), right=lit(right), bottom=lit(bottom))


def projection(entity, name, display=None, kind='Column', active=None):
    result = {'field': field(entity, name, kind), 'queryRef': f'{entity}.{name}',
              'nativeQueryRef': display or name}
    if display:
        result['displayName'] = display
    if active is not None:
        result['active'] = active
    return result


def m(name, display=None):
    return projection(MEASURES, name, display, kind='Measure')


def ordered(entity, name, direction='Ascending', kind='Column'):
    return {'sort': [{'field': field(entity, name, kind), 'direction': direction}], 'isDefaultSort': False}


def make(key, title, visual_type, box, *, roles=None, objects=None, subtitle=None, description='',
         sort=None, baseline='', card=True, font_size=17, bg=WHITE, filters=None, custom=None):
    x, y, width, height = box
    name = id_for(key)
    ordinal = len(VISUALS)
    formatting = {
        'title': obj(show=lit(bool(title)), text=lit(title), fontColor=color(NAVY),
                     fontFamily=lit(FONT), bold=lit(True), fontSize=lit(font_size)),
        'background': obj(show=lit(card), color=color(bg), transparency=lit(0)),
        'border': obj(show=lit(card), color=color(BORDER), radius=lit(10)),
        'visualHeader': obj(show=lit(visual_type in ('slicer', 'pivotTable', 'barChart', 'lineChart'))),
        'padding': padding(12, 6, 12, 4),
    }
    if subtitle:
        formatting['subTitle'] = obj(show=lit(True), text=subtitle if isinstance(subtitle, dict) else lit(subtitle),
                                     fontColor=color(MUTED), fontFamily=lit(FONT), fontSize=lit(12))
    if description and visual_type not in ('textbox', 'slicer'):
        formatting['general'] = obj(altText=lit(description))
    formatting.update(custom or {})
    visual = {'visualType': visual_type, 'visualContainerObjects': formatting, 'drillFilterOtherVisuals': False}
    if roles:
        visual['query'] = {'queryState': {role: {'projections': values} for role, values in roles.items()}}
        if sort:
            visual['query']['sortDefinition'] = sort
    if objects:
        visual['objects'] = objects
    out = {'$schema': schema('visualContainer', '2.13.0'), 'name': name,
           'position': dict(x=x, y=y, width=width, height=height, z=ordinal * 1000, tabOrder=ordinal * 1000),
           'visual': visual}
    if filters:
        out['filterConfig'] = {'filters': filters}
    VISUALS[key] = out
    bindings = [next(iter(item['field'].items())) for projections in (roles or {}).values() for item in projections]
    CATALOG.append(dict(
        visual_id=name, page_name='Talent Acquisition Executive Overview', visual_title=title or key.replace('_', ' ').title(),
        visual_type=visual_type,
        measures='; '.join(info['Property'] for kind, info in bindings if kind == 'Measure'),
        dimensions='; '.join(info['Expression']['SourceRef']['Entity'] + '.' + info['Property']
                             for kind, info in bindings if kind == 'Column'),
        filters='; '.join(item['field']['Column']['Property'] for item in (filters or [])),
        sort_order='; '.join(next(iter(item['field'].values()))['Property'] + ' ' + item['direction']
                             for item in (sort or {}).get('sort', [])),
        visual_position=f'x={x}, y={y}, width={width}, height={height}',
        business_question=description, expected_baseline_value=baseline,
    ))
    return out


def text(key, box, lines, *, bg=None):
    paragraphs = []
    for line in lines:
        runs = [{'value': value, 'textStyle': {'fontFamily': FONT, 'fontSize': f'{size}pt',
                 'color': tint, 'fontWeight': 'bold' if bold else 'normal'}}
                for value, size, tint, bold in line]
        paragraphs.append({'textRuns': runs})
    return make(key, '', 'textbox', box, objects={'general': obj(paragraphs=paragraphs)},
                card=bool(bg), bg=bg or WHITE, custom={'padding': padding(14, 5, 12, 0)})


def categorical_filter(entity, name, values):
    column = {'Column': {'Expression': {'SourceRef': {'Source': 'd'}}, 'Property': name}}
    literals = [[{'Literal': {'Value': str(value) + 'L' if isinstance(value, int) else f"'{value}'"}}] for value in values]
    return {'Version': 2, 'From': [{'Name': 'd', 'Entity': entity, 'Type': 0}],
            'Where': [{'Condition': {'In': {'Expressions': [column], 'Values': literals}}}]}


def slicer(key, title, box, entity, column, defaults=None):
    objects = {
        'data': obj(mode=lit('Dropdown')),
        'header': obj(show=lit(True), text=lit(title), fontColor=color(NAVY), textSize=lit(12)),
        'items': obj(fontColor=color(INK), textSize=lit(13)),
        'selection': obj(singleSelect=lit(False), selectAllCheckboxEnabled=lit(True)),
    }
    if defaults:
        objects['general'] = obj(filter={'filter': categorical_filter(entity, column, defaults)})
    return make(key, '', 'slicer', box, objects=objects,
                roles={'Values': [projection(entity, column, active=True)]},
                sort=ordered(entity, column), description=f'Filter by {title.lower()}.',
                baseline=', '.join(defaults) if defaults else 'All',
                custom={'padding': padding(8, 2, 8, 2)})


def card(key, title, box, metric, baseline, detail=None, kpi_color=None, size=29, description=''):
    fill = measure(kpi_color) if kpi_color else NAVY
    objects = {'labels': obj(color=color(fill), fontSize=lit(size), fontFamily=lit(FONT), labelDisplayUnits=lit(1)),
               'categoryLabels': obj(show=lit(False))}
    return make(key, title, 'card', box, roles={'Values': [m(metric)]}, objects=objects,
                subtitle=measure(detail) if detail else None, description=description, baseline=baseline,
                font_size=15 if detail else 13, custom={'padding': padding(10, 0, 10, 0)})


def matrix_objects(columns):
    return {
        'columnWidth': [{'properties': {'value': lit(width)}, 'selector': {'metadata': reference}}
                        for reference, width in columns],
        'grid': obj(gridHorizontal=lit(True), gridHorizontalColor=color(BORDER), rowPadding=lit(1)),
        'rowHeaders': obj(fontColor=color(INK), fontFamily=lit(FONT), fontSize=lit(11)),
        'columnHeaders': obj(fontColor=color(NAVY), backColor=color(CANVAS), fontFamily=lit(FONT),
                             bold=lit(True), fontSize=lit(11), autoSizeColumnWidth=lit(False)),
        'values': obj(fontColorPrimary=color(INK), backColorPrimary=color(WHITE),
                      backColorSecondary=color('#F8FAFC'), fontFamily=lit(FONT), fontSize=lit(11)),
        'subTotals': obj(rowSubtotals=lit(True), columnSubtotals=lit(True)),
    }


def conditional(columns):
    return [
        {'properties': {'fontColor': color(measure(metric))},
         'selector': {'data': [{'dataViewWildcard': {'matchingOption': 0}}],
                      'metadata': f'{MEASURES}.{column}'}}
        for column, metric in columns
    ]


def header_and_slicers():
    text('report_header', (24, 24, 1872, 76), [
        [('Talent Acquisition Performance & Hiring Risk', 26, WHITE, True)],
        [('Hiring delivery  |  Forward-looking risk  |  Funnel health  |  Early retention', 12, '#DDEBF2', False)],
    ], bg=NAVY)
    slicer('historical_period', 'Historical reporting period', (24, 108, 300, 66), HISTORY, 'Year Month', MONTHS)
    slicer('business_unit', 'Business unit', (336, 108, 228, 66), 'Business Unit', 'Business Unit')
    slicer('recruitment_source', 'Recruitment source', (576, 108, 260, 66), 'Recruitment Source', 'Recruitment Source')
    text('reporting_context', (848, 108, 585, 66), [
        [('SYNTHETIC PORTFOLIO DATA', 10, TEAL, True)],
        [('Snapshot  Jun 30, 2026  |  Outlook  Jul 1–31  |  H2  Jul–Dec', 12, NAVY, False)],
    ])
    make('historical_context', 'Reporting period', 'textbox', (1445, 108, 229, 66),
         subtitle=measure('Selected Historical Period'), card=False, font_size=14)
    label = obj(text=lit('Reset to baseline'), fontColor=color(WHITE), fontFamily=lit(FONT),
                fontSize=lit(12), horizontalAlignment=lit('center'))
    label[0]['selector'] = {'id': 'default'}
    fill = obj(fillColor=color(TEAL))
    fill[0]['selector'] = {'id': 'default'}
    button = make('reset_filters', '', 'actionButton', (1686, 119, 210, 44), card=False, objects={
        'text': obj(show=lit(True)) + label,
        'icon': obj(show=lit(False)),
        'outline': obj(show=lit(False)),
        'fill': obj(show=lit(True)) + fill,
    })
    button['visual']['visualContainerObjects']['visualLink'] = obj(
        show=lit(True), type=lit('Bookmark'), bookmark=lit(id_for('baseline_bookmark')))


def executive_kpis():
    for index, (key, title, metric, group, baseline, question) in enumerate([
        ('attainment', 'Hiring attainment', 'Hiring Attainment %', 'Attainment', '84.0%', 'How much of the approved demand started?'),
        ('time_to_fill', 'Average time to fill', 'Average Time to Fill', 'Time to Fill', '38 days', 'How long did valid seat acceptances take from approval?'),
        ('hiring_risk', 'Upcoming hiring risk', 'At Risk Hiring Seats', 'Hiring Risk', '14 of 40 seats', 'How many July seats are thinly covered or delayed?'),
        ('pipeline_coverage', 'Pipeline coverage', 'Pipeline Coverage Ratio', 'Pipeline Coverage', '1.55x', 'How many distinct eligible late-stage candidates are there per due July seat?'),
        ('offer_acceptance', 'Offer acceptance', 'Offer Acceptance %', 'Offer Acceptance', '81.8%', 'What share of closed-cohort offer decisions were acceptances?'),
        ('early_attrition', 'First 60-day attrition', 'First 60 Day Attrition %', 'Early Attrition', '7.5%', 'What share of starts with 60 complete days of follow-up exited by day 60?'),
    ]):
        card(key, title, (24 + 314 * index, 182, 302, 126), metric, baseline,
             detail=f'{group} KPI Detail', kpi_color=f'{group} KPI Color', description=question)


def analytical_panels():
    line_styles = [
        {'properties': {'fill': color(tint)}, 'selector': {'metadata': f'{MEASURES}.{name}'}}
        for name, tint in [('Cumulative Planned Starts', SLATE), ('Cumulative Actual Starts', TEAL)]
    ]
    make('delivery_trend', 'Hiring delivery', 'lineChart', (24, 316, 930, 246),
         roles={
             'Category': [projection(HISTORY, 'Year Month', 'Month', active=True)],
             'Y': [m('Cumulative Planned Starts', 'Approved plan'), m('Cumulative Actual Starts', 'Actual starts')],
             'Tooltips': [m('Approved Planned Starts', 'Monthly plan'), m('Actual Starts', 'Monthly starts'),
                          m('Hiring Attainment %', 'Monthly attainment'), m('Hiring Variance', 'Monthly variance')]},
         sort=ordered(HISTORY, 'Year Month'), subtitle=measure('Delivery Trend Detail'),
         objects={'dataPoint': line_styles, 'legend': obj(show=lit(True), position=lit('Top'), titleText=lit('')),
                  'categoryAxis': obj(showAxisTitle=lit(False)), 'valueAxis': obj(showAxisTitle=lit(False), start=lit(0))},
         description='How has the cumulative gap to the Finance-approved baseline changed?',
         baseline='Plan 25, 55, 85, 120, 160, 200; actual 24, 51, 78, 107, 139, 168')
    risk_objects = matrix_objects([
        ('Business Unit.Business Unit', 157), (f'{MEASURES}.Upcoming Hiring Demand', 76),
        (f'{MEASURES}.Eligible Late-Stage Candidates', 107), (f'{MEASURES}.Pipeline Coverage Ratio', 100),
        (f'{MEASURES}.At Risk Hiring Seats', 86), (f'{MEASURES}.Hiring Risk %', 91),
        (f'{MEASURES}.Primary Risk Reason', 178),
    ])
    risk_objects['values'].extend(conditional([('Pipeline Coverage Ratio', 'Pipeline Coverage KPI Color'),
                                               ('At Risk Hiring Seats', 'Hiring Risk KPI Color'),
                                               ('Hiring Risk %', 'Hiring Risk KPI Color')]))
    make('risk_matrix', 'July commitments and risk', 'pivotTable', (966, 316, 930, 246),
         roles={'Rows': [projection('Business Unit', 'Business Unit', active=True)],
                'Values': [m('Upcoming Hiring Demand', 'Due'), m('Eligible Late-Stage Candidates', 'Candidates'),
                           m('Pipeline Coverage Ratio', 'Coverage'), m('At Risk Hiring Seats', 'At risk'),
                           m('Hiring Risk %', 'Risk %'), m('Primary Risk Reason', 'Primary risk')]},
         objects=risk_objects, subtitle=measure('July Risk Detail'),
         sort=ordered(MEASURES, 'At Risk Hiring Seats', 'Descending', 'Measure'),
         description='Where are July commitments exposed to thin pipelines or stages running over SLA?',
         custom={'padding': padding(10, 2, 10, 2), 'visualHeader': obj(show=lit(False))},
         baseline='40 due; 62 candidates; 1.55x; 14 at risk; 35%; 31 pipeline-based starts')
    make('funnel', 'Recruitment funnel', 'barChart', (24, 574, 930, 255),
         roles={'Category': [projection('Funnel Stage', 'Stage', active=True)],
                'Y': [m('Funnel Stage Applications', 'Applications')],
                'Tooltips': [m('Funnel Stage Conversion %', 'Prior stage conversion'), m('Application to Acceptance %', 'Overall conversion'),
                             m('Offer Acceptance Target', 'Acceptance target')]},
         objects={'dataPoint': obj(defaultColor=color(TEAL)), 'labels': obj(show=lit(True), color=color(INK), labelDisplayUnits=lit(1)),
                  'categoryAxis': obj(showAxisTitle=lit(False)), 'valueAxis': obj(showAxisTitle=lit(False), start=lit(0))},
         sort=ordered('Funnel Stage', 'Stage'), subtitle=measure('Funnel Detail'),
         description='Where does the closed application cohort lose volume, and how well do offers convert?',
         baseline='1,600 → 640 → 320 → 220 → 180; 11.25% overall conversion')
    quality_objects = matrix_objects([
        ('Recruitment Source.Recruitment Source', 157), (f'{MEASURES}.Starts by Source', 78),
        (f'{MEASURES}.Source Contribution %', 103), (f'{MEASURES}.Eligible 60 Day Starts', 92),
        (f'{MEASURES}.Early Exits Within 60 Days', 96), (f'{MEASURES}.First 60 Day Attrition %', 101),
        (f'{MEASURES}.Small Cohort Warning', 151),
    ])
    quality_objects['values'].extend(conditional([('First 60 Day Attrition %', 'Early Attrition KPI Color')]))
    quality_objects['columnFormatting'] = [{
        'properties': {'dataBars': {
            'positiveColor': color('#D8EFF0'), 'negativeColor': color(BAD), 'axisColor': color(BORDER),
            'reverseDirection': lit(False), 'hideText': lit(False),
        }},
        'selector': {'metadata': f'{MEASURES}.Source Contribution %'},
    }]
    make('source_quality', 'Source effectiveness and early retention', 'pivotTable', (966, 574, 930, 255),
         roles={'Rows': [projection('Recruitment Source', 'Recruitment Source', 'Source', active=True)],
                'Values': [m('Starts by Source', 'Starts'), m('Source Contribution %', 'Share'),
                           m('Eligible 60 Day Starts', 'Eligible'), m('Early Exits Within 60 Days', 'Early exits'),
                           m('First 60 Day Attrition %', 'Attrition'), m('Small Cohort Warning', 'Cohort note')]},
         objects=quality_objects, subtitle='Eligibility requires 60 days of follow-up  |  Small cohort < 20',
         sort=ordered(MEASURES, 'Starts by Source', 'Descending', 'Measure'),
         description='Which sources contribute starts and how do eligible early-exit rates compare?',
         custom={'padding': padding(10, 2, 10, 2), 'visualHeader': obj(show=lit(False))},
         baseline='168 starts; 107 eligible; 8 early exits; 7.48%')


def planning_and_actions():
    make('planning_heading', 'Capacity-to-hire  |  July planning estimate', 'textbox', (24, 833, 1872, 53),
         subtitle=measure('Capacity Planning Detail'), card=False, font_size=16,
         custom={'padding': padding(4, 0, 4, 0)})
    for index, (key, title, metric, baseline) in enumerate([
        ('utilization', 'Team utilization', 'Current Allocation Utilization', '89.2%'),
        ('current_overload', 'Current overload points', 'Current Allocation Overload', '19'),
        ('balanced_overload', 'Balanced overload points', 'Balanced Allocation Overload', '0'),
        ('current_forecast', 'Current forecast starts', 'Current Allocation Forecast', '29'),
        ('balanced_forecast', 'Balanced forecast starts', 'Balanced Allocation Forecast', '31'),
        ('remaining_gap', 'Remaining July gap', 'Remaining Forecast Gap', '9'),
    ]):
        card(key, title, (24 + 314 * index, 888, 302, 84), metric, baseline, size=23)
    text('leadership_actions', (24, 980, 1872, 76), [
        [('LEADERSHIP ACTIONS  |  JAN–JUN 2026 BASELINE', 11, TEAL, True)],
        [('TA DELIVERY  ', 12, NAVY, True), ('Build Sales and CS coverage. Unblock delayed Engineering stages.     ', 12, INK, False),
         ('FINANCE  ', 12, NAVY, True), ('Review the July gap after reallocation.     ', 12, INK, False),
         ('PEOPLE  ', 12, NAVY, True), ('Investigate early exits and offer declines.', 12, INK, False)],
    ], bg=WHITE)


def bookmark(page_id):
    name = id_for('baseline_bookmark')
    history_id = VISUALS['historical_period']['name']
    unit_id = VISUALS['business_unit']['name']
    source_id = VISUALS['recruitment_source']['name']
    history = {'singleVisual': {'objects': {'merge': {'general': obj(
        filter={'filter': categorical_filter(HISTORY, 'Year Month', MONTHS)})}}}}
    clear_selection = {'singleVisual': {}}
    output = REPORT / 'bookmarks'
    write_json(output / 'bookmarks.json', {'$schema': schema('bookmarksMetadata', '1.0.0'), 'items': [{'name': name}]})
    write_json(output / f'{name}.bookmark.json', {
        '$schema': schema('bookmark', '2.1.0'), 'displayName': 'Reset to baseline', 'name': name,
        'options': {'targetVisualNames': [], 'suppressData': False, 'suppressDisplay': True,
                    'suppressActiveSection': True, 'applyOnlyToTargetVisuals': False},
        'explorationState': {'version': '1.3', 'activeSection': page_id,
                             'sections': {page_id: {'visualContainers': {
                                 history_id: history, unit_id: clear_selection, source_id: clear_selection,
                             }}}},
    })


def theme():
    name = 'Talent Acquisition'
    filename = 'TalentAcquisition.json'
    report_path = REPORT / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8-sig'))
    report['$schema'] = schema('report', '3.3.0')
    report.pop('linguisticSchemaSyncVersion', None)
    theme_version = report['themeCollection']['baseTheme']['reportVersionAtImport']
    report['themeCollection']['customTheme'] = {'name': filename, 'type': 'RegisteredResources',
                                                'reportVersionAtImport': theme_version}
    shared = [item for item in report['resourcePackages'] if item['name'] != 'RegisteredResources']
    report['resourcePackages'] = shared + [{'name': 'RegisteredResources', 'type': 'RegisteredResources', 'items': [
        {'name': filename, 'path': filename, 'type': 'CustomTheme'},
    ]}]
    write_json(report_path, report)
    write_json(REPORT.parent / 'StaticResources' / 'RegisteredResources' / filename, {
        'name': name, 'dataColors': [TEAL, SLATE, '#53A5AD', '#59788B', WARN, BAD],
        'foreground': INK, 'background': CANVAS, 'tableAccent': TEAL,
        'good': GOOD, 'neutral': WARN, 'bad': BAD,
        'textClasses': {
            'title': {'fontFace': FONT, 'fontSize': 16, 'color': NAVY},
            'label': {'fontFace': FONT, 'fontSize': 12, 'color': INK},
            'callout': {'fontFace': FONT, 'fontSize': 30, 'color': NAVY},
        },
    })


def build():
    page_id = json.loads((REPORT / 'pages' / 'pages.json').read_text(encoding='utf-8-sig'))['pageOrder'][0]
    page_dir = REPORT / 'pages' / page_id
    header_and_slicers()
    executive_kpis()
    analytical_panels()
    planning_and_actions()
    interactions = [
        {'source': VISUALS[source]['name'], 'target': VISUALS[target]['name'], 'type': 'NoFilter'}
        for source, excluded in {
            'historical_period': ['hiring_risk', 'pipeline_coverage', 'risk_matrix', 'planning_heading', 'utilization',
                                  'current_overload', 'balanced_overload', 'current_forecast', 'balanced_forecast', 'remaining_gap'],
            'business_unit': ['utilization', 'current_overload', 'balanced_overload'],
            'recruitment_source': ['attainment', 'hiring_risk', 'pipeline_coverage', 'delivery_trend', 'risk_matrix',
                                   'historical_period', 'business_unit', 'planning_heading', 'utilization',
                                   'current_overload', 'balanced_overload', 'current_forecast', 'balanced_forecast', 'remaining_gap'],
            'delivery_trend': list(VISUALS),
            'risk_matrix': list(VISUALS),
            'funnel': list(VISUALS),
            'source_quality': list(VISUALS),
        }.items()
        for target in excluded if target != source
    ]
    write_json(page_dir / 'page.json', {
        '$schema': schema('page', '2.1.0'), 'name': page_id, 'displayName': 'Talent Acquisition Executive Overview',
        'displayOption': 'FitToPage', 'height': 1080, 'width': 1920,
        'objects': {'background': obj(color=color(CANVAS), transparency=lit(0))},
        'filterConfig': {'filters': [{
            'name': id_for('historical_dates_only'), 'field': field(HISTORY, 'Year Month'), 'type': 'Categorical',
            'filter': categorical_filter(HISTORY, 'Year Month', HISTORICAL_MONTHS), 'isHiddenInViewMode': True,
            'isLockedInViewMode': True,
        }]},
        'visualInteractions': interactions,
    })
    for visual in VISUALS.values():
        write_json(page_dir / 'visuals' / visual['name'] / 'visual.json', visual)
    bookmark(page_id)
    theme()
    write_csv(PROJECT / 'documentation' / 'visual_catalog.csv', CATALOG)
    print(f'{len(VISUALS)} native visuals on one visible page')


if __name__ == '__main__':
    build()
