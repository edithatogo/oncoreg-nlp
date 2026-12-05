import copy
import json
from pathlib import Path
import unittest

from scripts.audit_published_aggregates import audit

ROOT = Path(__file__).resolve().parents[1]


class PublishedAggregatesTests(unittest.TestCase):
    def setUp(self):
        self.inputs = json.loads((ROOT / 'research/digital-registrar-aggregates.json').read_text())

    def test_report_level_and_pooled_estimates_are_distinct(self):
        result = audit(self.inputs)
        self.assertEqual(result['report_majority']['denominator'], 893)
        self.assertEqual(result['report_majority']['accuracy_bp'], 9574)
        self.assertEqual(result['report_majority']['sensitivity_bp'], 9985)
        self.assertEqual(result['report_majority']['specificity_bp'], 8221)
        self.assertEqual(result['pooled_case_runs']['denominator'], 26790)
        self.assertEqual(result['pooled_case_runs']['accuracy_bp'], 9568)
        self.assertEqual(result['internal_organ_macro']['accuracy_bp'], 9203)
        self.assertEqual(result['internal_organ_macro']['field_count'], 192)
        self.assertEqual(result['external_status'], 'reported_only')

    def test_invalid_scope_counts_and_duplicates_fail_closed(self):
        for change in ('count', 'runs', 'duplicate', 'range', 'reported'):
            with self.subTest(change=change):
                data = copy.deepcopy(self.inputs)
                if change == 'count':
                    data['internal']['confusion']['tp'] += 1
                elif change == 'runs':
                    data['internal']['pooled_total'] = 893
                elif change == 'duplicate':
                    data['internal']['organs'][1]['organ'] = data['internal']['organs'][0]['organ']
                elif change == 'range':
                    data['internal']['organs'][0]['accuracy_bp'] = 10001
                else:
                    data['internal']['reported_macro_bp'] = 9000
                with self.assertRaises(ValueError):
                    audit(data)

    def test_boolean_and_zero_denominator_are_not_counts(self):
        for change in ('boolean', 'zero'):
            with self.subTest(change=change):
                data = copy.deepcopy(self.inputs)
                if change == 'boolean':
                    data['internal']['confusion']['fn'] = True
                else:
                    data['internal']['confusion']['tp'] = 0
                    data['internal']['confusion']['fn'] = 0
                with self.assertRaises(ValueError):
                    audit(data)
