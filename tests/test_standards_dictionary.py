"""Authored dictionary metadata fixtures; no real registry records or terms."""
import hashlib
import json
import unittest

from scripts.standards_dictionary import inventory, edition_drift, mapping_candidate

FHIR = 'https://example.invalid/StructureDefinition/fictional-tumour'
NAACCR = 'http://naaccr.org/naaccrxml/naaccr-dictionary-901.xml'


def profile(version='1', maximum='1'):
    return json.dumps({'resourceType': 'StructureDefinition', 'url': FHIR,
                       'version': version, 'type': 'Observation',
                       'snapshot': {'element': [
                           {'id': 'Observation', 'path': 'Observation', 'min': 0, 'max': '*'},
                           {'id': 'Observation.value[x]', 'path': 'Observation.value[x]',
                            'min': 0, 'max': maximum, 'mustSupport': True,
                            'type': [{'code': 'Quantity'}, {'code': 'string'}],
                            'binding': {'strength': 'example', 'valueSet': 'https://example.invalid/vs'},
                            'definition': 'Not part of the structural export.'}]}}).encode()


def xml(version='901', length='5'):
    return (f'<NaaccrDictionary xmlns="http://naaccr.org/naaccrxml" '
            f'dictionaryUri="http://naaccr.org/naaccrxml/naaccr-dictionary-{version}.xml" '
            f'naaccrVersion="{version}" specificationVersion="1.8"><ItemDefs>'
            f'<ItemDef naaccrId="fictionalValue" naaccrNum="9001" parentXmlElement="Tumor" '
            f'length="{length}" recordTypes="A,M" dataType="digits"/>'
            '</ItemDefs><GroupedItemDefs/></NaaccrDictionary>').encode()


def read(raw, kind, uri, version):
    return inventory(raw, kind, uri, version, hashlib.sha256(raw).hexdigest())


class DictionaryTests(unittest.TestCase):
    def test_fhir_retains_native_identity_and_structural_not_clinical_requiredness(self):
        doc = read(profile(), 'fhir', FHIR, '1')
        self.assertEqual(doc['elements']['Observation.value[x]'], {
            'path': 'Observation.value[x]', 'min': 0, 'max': '1',
            'types': ['Quantity', 'string'], 'must_support': True,
            'binding': {'strength': 'example', 'valueSet': 'https://example.invalid/vs'},
        })
        self.assertEqual(doc['entity'], 'Observation')
        self.assertEqual(doc['scope'], 'structural_metadata_only')
        self.assertNotIn('definition', json.dumps(doc))

    def test_naaccr_preserves_edition_and_record_grain_without_inventing_cardinality(self):
        doc = read(xml(), 'naaccr', NAACCR, '901')
        self.assertEqual(doc['elements']['fictionalValue'], {
            'number': 9001, 'parent': 'Tumor', 'length': 5,
            'record_types': ['A', 'M'], 'datatype': 'digits', 'padding': None,
        })
        self.assertEqual(doc['uninterpreted_sections'], ['GroupedItemDefs'])
        self.assertNotIn('min', doc['elements']['fictionalValue'])

    def test_identity_hash_cardinality_duplicate_keys_and_record_payload_refused(self):
        with self.assertRaises(ValueError):
            inventory(profile(), 'fhir', FHIR, '1', 'a' * 64)
        for raw in (profile(maximum='-1'), profile().replace(b'"min": 0', b'"min": 0, "min": 1'),
                    profile().replace(b'StructureDefinition', b'Patient'),
                    profile().replace(b'"version": "1"', b'"version": "2"'),
                    profile().replace(b'"path": "Observation.value[x]"', b'"path": "Patient.name"')):
            with self.subTest(raw=raw[:80]), self.assertRaises(ValueError):
                read(raw, 'fhir', FHIR, '1')
        for raw in (b'<!DOCTYPE NaaccrDictionary [<!ENTITY x "a">]>' + xml(),
                    xml().replace(b'NaaccrDictionary', b'NaaccrData'), xml(length='0'),
                    xml().replace(b'</ItemDefs>', b'<ItemDef naaccrId="fictionalValue" naaccrNum="9002" parentXmlElement="Tumor" length="5"/></ItemDefs>')):
            with self.subTest(raw=raw[:80]), self.assertRaises(ValueError):
                read(raw, 'naaccr', NAACCR, '901')

    def test_version_diff_flags_changed_structure_not_semantic_equivalence(self):
        first = read(profile(), 'fhir', FHIR, '1')
        second = read(profile('2', '*'), 'fhir', FHIR, '2')
        diff = edition_drift(first, second)
        self.assertEqual(diff['changed'], ['Observation.value[x]'])
        self.assertEqual(diff['added'], [])
        self.assertEqual(diff['removed'], [])
        self.assertEqual(diff['scope'], 'structural_drift_only')
        with self.assertRaises(ValueError):
            edition_drift(first, read(xml(), 'naaccr', NAACCR, '901'))
        new_uri = NAACCR.replace('901', '902')
        self.assertEqual(edition_drift(read(xml(), 'naaccr', NAACCR, '901'),
                                       read(xml('902', '6'), 'naaccr', new_uri, '902'))['changed'],
                         ['fictionalValue'])
        with self.assertRaises(ValueError):
            edition_drift(first, read(profile('1', '*'), 'fhir', FHIR, '1'))

    def test_directed_mapping_proposal_never_grants_semantic_authority(self):
        first = read(profile(), 'fhir', FHIR, '1')
        second = read(xml(), 'naaccr', NAACCR, '901')
        mapping = mapping_candidate(first, 'Observation.value[x]', second, 'fictionalValue', 'broader')
        self.assertEqual(mapping['relation'], 'broader')
        self.assertEqual(mapping['status'], 'unreviewed_candidate')
        self.assertEqual(mapping['source']['sha256'], first['sha256'])
        self.assertEqual(mapping['target']['sha256'], second['sha256'])
        self.assertEqual(mapping['source']['element'], 'Observation.value[x]')
        with self.assertRaises(ValueError):
            mapping_candidate(first, 'wrong', second, 'fictionalValue', 'exact')
        with self.assertRaises(ValueError):
            mapping_candidate(first, 'Observation.value[x]', second, 'fictionalValue', 'approved')
        with self.assertRaises(ValueError):
            mapping_candidate(first, 'Observation.value[x]', first, 'Observation.value[x]', 'exact')

    def test_duplicate_naaccr_numbers_and_fhir_slice_ids(self):
        duplicate = xml().replace(b'</ItemDefs>', b'<ItemDef naaccrId="anotherValue" naaccrNum="9001" parentXmlElement="Tumor" length="5"/></ItemDefs>')
        with self.assertRaises(ValueError):
            read(duplicate, 'naaccr', NAACCR, '901')
        data = json.loads(profile())
        row = dict(data['snapshot']['element'][1], id='Observation.value[x]:fictional')
        data['snapshot']['element'].append(row)
        self.assertEqual(len(read(json.dumps(data).encode(), 'fhir', FHIR, '1')['elements']), 3)
        data['snapshot']['element'].append(row)
        with self.assertRaises(ValueError):
            read(json.dumps(data).encode(), 'fhir', FHIR, '1')
