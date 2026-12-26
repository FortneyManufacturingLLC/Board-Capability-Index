# SPDX-License-Identifier: GPL-3.0-only
"""Validate a reference catalog and build its offline browser."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import subprocess
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(values, context):
    require(len(values) == len(set(values)), f'Duplicate {context}')


def validate_parameters(parameters, sources):
    for parameter in parameters:
        for key in ['name', 'value', 'unit', 'kind', 'conditions', 'source_ids']:
            require(key in parameter, f'Missing parameter {key}')
        value = parameter['value']
        require(parameter['unit'] in ['V', 'mV', 'A', 'mA', 's', 'ms', 'us', 'Hz', '%', 'degC', 'degF'], 'Unsupported parameter unit')
        require(parameter['kind'], 'Missing parameter semantics')
        require(set(parameter['source_ids']) <= sources, 'Unknown parameter source')
        if value is None:
            require('unknown' in parameter['kind'], 'Null parameter must be unknown')
            continue
        require('unknown' not in parameter['kind'], 'Unknown parameter has a value')
        require(parameter['source_ids'], 'Numeric claim requires a source')
        values = value if isinstance(value, list) else [value]
        require(len(values) in [1, 2], 'Parameter must be a number or a two-value range')
        require(all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values), 'Invalid numeric claim')
        if isinstance(value, list):
            require(len(value) == 2 and value[0] <= value[1], 'Invalid parameter range')
        units_by_quantity = {'voltage': ['V', 'mV'], 'current': ['A', 'mA'], 'duration': ['s', 'ms', 'us']}
        quantities = [part for part in parameter['name'].split('_') if part in units_by_quantity]
        if quantities:
            require(parameter['unit'] in units_by_quantity[quantities[-1]], 'Parameter unit mismatch')


def source_ids(record):
    sources = record['sources']
    if isinstance(sources, dict):
        return set(sources)
    unique([s['id'] for s in sources], 'source ID')
    return {s['id'] for s in sources}


def board_connectors(record):
    return [record['connector'], *record.get('auxiliary_connectors', [])]


def validate_connector(connector, known, sources):
    pins = connector['pins']
    numbers = [p['pin'] for p in pins]
    require(isinstance(connector['positions'], int) and connector['positions'] > 0, 'Invalid connector position count')
    require(all(type(number) is int for number in numbers), 'Pin number must be an integer')
    unique(numbers, 'pin number')
    require(set(numbers) == set(range(1, connector['positions'] + 1)), 'Incomplete connector position map')
    require(connector.get('orientation'), 'Missing connector orientation status')
    for pin in pins:
        require(pin['capabilities'] and set(pin['capabilities']) <= known, 'Unknown pin capability')
        require(pin.get('fact') and pin.get('evidence'), 'Pin needs evidence and explanation')
        require(all(e['source'] in sources and e['locator'] for e in pin['evidence']), 'Unknown pin source or missing locator')
        validate_parameters(pin['parameters'], sources)


def validate(records, registry, kind):
    require(registry['schema_version'] == 1, 'Unsupported registry version')
    capability_ids = [c['id'] for c in registry['capabilities']]
    unique(capability_ids, 'capability ID')
    known = set(capability_ids)
    unique([r['id'] for r in records], 'record ID')
    for record in records:
        require(record['title'].strip(), 'Record needs a title')
        require('/' not in record['id'] and '\\' not in record['id'] and '..' not in record['id'], 'Unsafe record ID')
        sources = source_ids(record)
        source_list = record['sources'].values() if isinstance(record['sources'], dict) else record['sources']
        for source in source_list:
            require(urlparse(source['url']).scheme == 'https', 'Source must have an HTTPS URL')
            if source.get('sha256'):
                require(len(source['sha256']) == 64 and all(c in '0123456789abcdef' for c in source['sha256']), 'Invalid source hash')
        if kind == 'boards':
            require(record['evidence_status'] == 'source-reviewed', 'Board qualification status requires separate evidence model')
            connectors = board_connectors(record)
            unique([c['id'] for c in connectors], 'connector ID')
            by_connector = {c['id']: c for c in connectors}
            for connector in connectors:
                validate_connector(connector, known, sources)
            groups = record.get('capability_groups', [])
            unique([g['id'] for g in groups], 'group ID')
            for group in groups:
                require(group['capability'] in known, 'Unknown group capability')
                connector_id = group.get('connector', record['connector']['id'])
                require(connector_id in by_connector, 'Unknown group connector')
                numbers = [p['pin'] for p in by_connector[connector_id]['pins']]
                require(group['pins'] and set(group['pins']) <= set(numbers), 'Invalid group members')
                require(group['conditions'] and set(group['source_ids']) <= sources, 'Invalid group conditions or source')
        else:
            require(record['status'] == 'candidate', 'Equipment qualification requires separate evidence model')
            require(record['requirements'], 'Equipment needs at least one connection role')
            for requirement in record['requirements']:
                require(requirement['capability'] in known, 'Unknown equipment capability')
                require(requirement['role'], 'Missing connection role')
                validate_parameters(requirement['parameters'], sources)


def validate_discovery(discovery, records):
    require(discovery['schema_version'] == 1, 'Unsupported discovery version')
    unique([r['id'] for r in discovery['records']], 'discovery ID')
    indexed_ids = {r['id'] for r in records}
    for lead in discovery['records']:
        require(lead['review_status'] in ['indexed-partial', 'discovered-unreviewed'], 'Invalid discovery status')
        indexed = lead.get('indexed_record_id')
        require((indexed in indexed_ids) if indexed else lead['review_status'] == 'discovered-unreviewed', 'Invalid discovery reference')
        require(bool(indexed) == (lead['review_status'] == 'indexed-partial'), 'Discovery status does not match review scope')
        source = lead['source']
        require(len(source['commit']) == 40 and urlparse(source['url']).scheme == 'https', 'Invalid discovery source')


def discovery_page(discovery):
    rows = []
    for record in discovery['records']:
        title = escape(record['title'])
        if record['indexed_record_id']:
            title = f'<a href="index.html#{escape(record["indexed_record_id"])}">{title}</a>'
        source = record['source']
        rows.append(f'<tr><td>{title}</td><td>{escape(record["kind"])}</td><td>{escape(record["review_status"])}</td><td><a href="{escape(source["url"], quote=True)}">{escape(source["path"])}</a><br><small>{escape(source["repository"])} · {escape(source["commit"])}</small></td></tr>')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Board source census</title>
<style>body{font:15px/1.6 Segoe UI,Arial,sans-serif;color:#203b43;background:#f3f5f5;max-width:1350px;margin:30px auto;padding:0 22px}h1{font-size:28px}a{color:#126c78}table{border-collapse:collapse;background:white;width:100%}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #d3dfe1;padding:12px}small{overflow-wrap:anywhere}.table{overflow:auto}</style>
<a href="index.html">Open indexed board pins</a><h1>Board source census</h1>''' + f'<p>{escape(discovery["scope"])}</p><p>{len(discovery["records"])} source leads. Discovered entries await pin and identity review.</p><div class="table"><table><thead><tr><th>Design or source lead</th><th>Kind</th><th>Review state</th><th>Exact source</th></tr></thead><tbody>' + '\n'.join(rows) + '</tbody></table></div></html>\n'


def render_pinouts(records, registry, standards):
    lock = load(ROOT / 'tools/standards.json')
    commit = subprocess.check_output(['git', '-C', str(standards), 'rev-parse', 'HEAD'], text=True).strip()
    require(commit == lock['commit'], 'Renderer checkout differs from pinned commit')
    renderer_path = standards / lock['renderer']
    relative_path = lock['renderer']
    changed = subprocess.check_output(['git', '-C', str(standards), 'status', '--porcelain', '--', relative_path], text=True).strip()
    require(not changed, 'Renderer source has local changes')
    spec = importlib.util.spec_from_file_location('pinout_renderer', renderer_path)
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    definitions = {c['id']: c for c in registry['capabilities']}
    colors = {'power': '#527ca1', 'analog': '#855cb2', 'input': '#1b8c82', 'output': '#b87822', 'communications': '#497cad', 'special': '#717f8b', 'group': '#855cb2'}
    outputs = {}
    for board in records:
        capabilities = []
        connectors = []
        for connector in board_connectors(board):
            pins = []
            for pin in connector['pins']:
                aliases = []
                for cid in pin['capabilities']:
                    definition = definitions[cid]
                    alias = f'{cid}@{connector["id"]}.{pin["pin"]}'
                    aliases.append(alias)
                    values = [f'{p["value"]} {p["unit"]} {p["kind"]}' for p in pin['parameters'] if p['value'] is not None]
                    source = board['sources'][pin['evidence'][0]['source']]['url']
                    capabilities.append(dict(id=alias, label=definition['label'], short_label=definition['label'], category=definition['category'], rating=' / '.join(values) or 'limits unknown', color=colors[definition['category']], srs=source, requirements=[]))
                pins.append(dict(number=str(pin['pin']), name=pin['label'], capabilities=aliases))
            connectors.append(dict(id=connector['id'], label=connector['type'], columns=2, pins=pins))
        statuses = {c['id']: dict(status='documented', requirements=[], missing=[], waived=[]) for c in capabilities}
        diagrams = []
        for connector in connectors:
            manifest = dict(title=f'{board["title"]} — {connector["id"]}', subtitle='Source-reviewed allocation. Electrical qualification and connector viewing face remain open.', views=['ordered'], connectors=[connector])
            view, config = renderer.resolve_views(manifest)[0]
            diagrams.append(renderer.render_view_svg(view, config, capabilities, manifest, statuses, True, include_key=False))
        svg = diagrams[0]
        if len(diagrams) > 1:
            namespace = 'http://www.w3.org/2000/svg'
            ET.register_namespace('', namespace)
            canvas = ET.Element(f'{{{namespace}}}svg')
            ET.SubElement(canvas, f'{{{namespace}}}title').text = board['title']
            top = 0.0
            for diagram in diagrams:
                child = ET.fromstring(diagram)
                child.set('y', str(top))
                canvas.append(child)
                top += float(child.attrib['height'])
            width = canvas[-1].attrib['width']
            canvas.set('width', width)
            canvas.set('height', str(top))
            canvas.set('viewBox', f'0 0 {width} {top}')
            svg = ET.tostring(canvas, encoding='unicode') + '\n'
        outputs[f'pinouts/{board["id"]}.svg'] = svg
    return outputs


def build_outputs(records, registry, kind, standards=None):
    payload = json.dumps(dict(kind=kind, records=records, capabilities=registry['capabilities']), ensure_ascii=False).replace('<', '\\u003c')
    template = (ROOT / 'tools/browser.html').read_text(encoding='utf-8')
    outputs = {'index.html': template.replace('__CATALOG_DATA__', payload)}
    if kind == 'boards':
        require(standards is not None, 'Board generation needs --standards checkout')
        outputs.update(render_pinouts(records, registry, standards))
        outputs['census.html'] = discovery_page(load(ROOT / 'data/discovery.json'))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    parser.add_argument('--standards', type=Path)
    args = parser.parse_args()
    kind = 'boards' if (ROOT / 'data/boards.json').exists() else 'equipment'
    data = load(ROOT / f'data/{kind}.json')
    require(data['schema_version'] == 1, 'Unsupported catalog version')
    registry_path = ROOT / ('data/capabilities.json' if kind == 'boards' else 'reference/capabilities.json')
    registry = load(registry_path)
    if kind == 'equipment':
        lock = load(ROOT / 'reference/board-index.json')
        digest = hashlib.sha256(registry_path.read_bytes()).hexdigest()
        require(lock['capabilities_sha256'] == digest, 'Shared capability snapshot differs from lock')
    validate(data['records'], registry, kind)
    if kind == 'boards':
        validate_discovery(load(ROOT / 'data/discovery.json'), data['records'])
    if not args.validate_only:
        outputs = build_outputs(data['records'], registry, kind, args.standards)
        for relative, content in outputs.items():
            target = ROOT / 'site' / relative
            if args.check:
                require(target.exists() and target.read_text(encoding='utf-8') == content, f'Stale generated file {relative}')
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding='utf-8', newline='\n')
    print(f'Validated {len(data["records"])} {kind} records')


if __name__ == '__main__':
    main()
