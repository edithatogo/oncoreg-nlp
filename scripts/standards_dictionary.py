"""Offline structural dictionary inventory. Not an admission or mapping authority.

Call only with authored fixtures or separately admitted standards metadata.
No downloads, clinical instances, code lists, or narrative definitions exported.
"""
import hashlib
import json
import re
from xml.etree import ElementTree as ET

from scripts.experiment_manifest import unique_object, reject_constant

MAX_BYTES = 4 * 1024 * 1024
MAX_ELEMENTS = 10_000
NS = '{http://naaccr.org/naaccrxml}'


def identifier(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9_./:\[\]-]{1,512}', value):
        raise ValueError('invalid native identifier')
    return value


def uri(value):
    if type(value) is not str or len(value) > 1024 or not re.fullmatch(r'https?://[^\s\x00-\x1f\x7f]+', value):
        raise ValueError('invalid source or binding URI')
    return value


def integer(value, minimum):
    if type(value) is str and re.fullmatch(r'[0-9]{1,9}', value):
        value = int(value)
    if type(value) is not int or not minimum <= value <= 999_999_999:
        raise ValueError('invalid structural count')
    return value


def add(elements, key, value):
    if key in elements or len(elements) >= MAX_ELEMENTS:
        raise ValueError('duplicate or excessive dictionary elements')
    elements[key] = value


def fhir(raw, source_uri, version):
    profile = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
                         parse_constant=reject_constant)
    if (type(profile) is not dict or profile.get('resourceType') != 'StructureDefinition'
            or profile.get('url') != source_uri or profile.get('version') != version):
        raise ValueError('unexpected FHIR definition identity')
    entity = identifier(profile['type'])
    rows = profile['snapshot']['element']
    if type(rows) is not list or not rows or len(rows) > MAX_ELEMENTS:
        raise ValueError('snapshot required within size bound')
    elements = {}
    for row in rows:
        key, path = identifier(row['id']), identifier(row['path'])
        if path != entity and not path.startswith(entity + '.'):
            raise ValueError('element outside source entity')
        if key != entity and not key.startswith(entity + '.'):
            raise ValueError('identifier outside source entity')
        minimum, maximum = row['min'], row['max']
        if type(minimum) is not int or type(maximum) is not str:
            raise ValueError('invalid FHIR cardinality type')
        integer(minimum, 0)
        if maximum != '*' and integer(maximum, 0) < minimum:
            raise ValueError('invalid FHIR cardinality')
        types = row.get('type', [])
        if type(types) is not list:
            raise ValueError('invalid FHIR types')
        must_support = row.get('mustSupport')
        if must_support is not None and type(must_support) is not bool:
            raise ValueError('invalid support flag')
        binding = row.get('binding')
        if binding is not None:
            strength = binding['strength']
            if strength not in {'required', 'extensible', 'preferred', 'example'}:
                raise ValueError('invalid binding strength')
            binding = {'strength': strength,
                       'valueSet': uri(binding['valueSet']) if 'valueSet' in binding else None}
        add(elements, key, {'path': path, 'min': minimum, 'max': maximum,
                            'types': sorted({identifier(t['code']) for t in types}),
                            'must_support': must_support, 'binding': binding})
    return {'family': source_uri, 'entity': entity, 'elements': elements}


def naaccr(raw, source_uri, version):
    # UTF-8 only; reject DTD/entity declarations before parsing. Do not resolve
    # schemas or other external resources. This is not a general XML validator.
    text = raw.decode('utf-8-sig')
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper() or '\x00' in text:
        raise ValueError('unsupported XML declarations')
    root = ET.fromstring(text)
    family = 'http://naaccr.org/naaccrxml/naaccr-dictionary'
    if (root.tag != NS + 'NaaccrDictionary' or not re.fullmatch(r'[0-9]{3}', version)
            or source_uri != f'{family}-{version}.xml'
            or root.get('dictionaryUri') != source_uri or root.get('naaccrVersion') != version):
        raise ValueError('unexpected NAACCR base dictionary identity')
    groups = root.findall(NS + 'ItemDefs')
    if len(groups) != 1 or not len(groups[0]) or len(groups[0]) > MAX_ELEMENTS:
        raise ValueError('bounded item dictionary required')
    elements = {}
    numbers = set()
    for row in groups[0]:
        if row.tag != NS + 'ItemDef' or len(row):
            raise ValueError('unexpected dictionary item')
        a = row.attrib
        key = identifier(a['naaccrId'])
        parent = a['parentXmlElement']
        if parent not in {'NaaccrData', 'Patient', 'Tumor'}:
            raise ValueError('invalid NAACCR record grain')
        record_types = a.get('recordTypes')
        if record_types is not None:
            record_types = record_types.split(',')
            if not record_types or len(set(record_types)) != len(record_types) or any(
                    r not in {'A', 'M', 'C', 'I'} for r in record_types):
                raise ValueError('invalid NAACCR record types')
        number = integer(a['naaccrNum'], 1)
        if number in numbers:
            raise ValueError('duplicate base dictionary number')
        numbers.add(number)
        add(elements, key, {'number': number, 'parent': parent,
                            'length': integer(a['length'], 1),
                            'record_types': sorted(record_types) if record_types else None,
                            'datatype': identifier(a['dataType']) if 'dataType' in a else None,
                            'padding': identifier(a['padding']) if 'padding' in a else None})
    return {'family': family, 'specification_version': identifier(root.attrib['specificationVersion']),
            'elements': elements,
            'uninterpreted_sections': sorted(identifier(c.tag.removeprefix(NS)) for c in root
                                             if c.tag != NS + 'ItemDefs')}


def inventory(raw, kind, source_uri, version, expected_sha256):
    """Bind selected structural facets to the supplied exact source identity."""
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError('invalid dictionary size')
    uri(source_uri)
    identifier(version)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise ValueError('source digest mismatch')
    if kind not in {'fhir', 'naaccr'}:
        raise ValueError('unsupported dictionary format')
    try:
        content = (fhir if kind == 'fhir' else naaccr)(raw, source_uri, version)
    except (KeyError, TypeError, AttributeError, ET.ParseError, RecursionError) as exc:
        raise ValueError('malformed dictionary structure') from exc
    return {'schema_version': 1, 'scope': 'structural_metadata_only', 'format': kind,
            'uri': source_uri, 'version': version, 'sha256': digest, **content}


def edition_drift(before, after):
    """Compare inventories, never infer an exact or transitive concept mapping."""
    if (before['scope'] != 'structural_metadata_only' or after['scope'] != before['scope']
            or before['format'] != after['format'] or before['family'] != after['family']
            or before.get('entity') != after.get('entity')):
        raise ValueError('different source families or entities')
    if before['version'] == after['version'] and before['sha256'] != after['sha256']:
        raise ValueError('same edition with different bytes requires reconciliation')
    old, new = before['elements'], after['elements']
    return {'scope': 'structural_drift_only', 'before_sha256': before['sha256'],
            'after_sha256': after['sha256'], 'added': sorted(new.keys() - old.keys()),
            'removed': sorted(old.keys() - new.keys()),
            'changed': sorted(k for k in old.keys() & new.keys() if old[k] != new[k])}


def mapping_candidate(source, source_element, target, target_element, relation):
    """Record a directed proposal; no automatic equivalence or rule promotion."""
    if relation not in {'exact', 'broader', 'narrower', 'overlap', 'incompatible', 'unresolved'}:
        raise ValueError('unknown mapping relation')

    def endpoint(document, element):
        if document['scope'] != 'structural_metadata_only' or element not in document['elements']:
            raise ValueError('unknown dictionary element')
        return {key: document[key] for key in ('uri', 'version', 'sha256')} | {'element': element}

    left, right = endpoint(source, source_element), endpoint(target, target_element)
    if left == right:
        raise ValueError('self mapping is not a crosswalk')
    return {'schema_version': 1, 'source': left, 'target': right, 'relation': relation,
            'status': 'unreviewed_candidate'}
