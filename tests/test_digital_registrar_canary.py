"""Negative controls for the synthetic-only upstream evaluator canary."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.digital_registrar_canary import (
    EXPECTED, STRUCTURED_EXPECTED, check_results, check_structured_results, verify_blobs,
)


class CanaryTests(unittest.TestCase):
    def test_exact_source_bytes_required(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw = b'fictional source\n'
            source = root / 'example.py'
            source.write_bytes(raw)
            oid = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            self.assertEqual(verify_blobs(root, {'example.py': oid}),
                             {'example.py': hashlib.sha256(raw).hexdigest()})
            source.write_bytes(raw + b'changed\n')
            with self.assertRaises(ValueError):
                verify_blobs(root, {'example.py': oid})

    def test_unexpected_files_and_symlinks_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw = b'fictional source\n'
            source = root / 'example.py'
            source.write_bytes(raw)
            oid = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            extra = root / 'unexpected.py'
            extra.write_bytes(raw)
            with self.assertRaises(ValueError):
                verify_blobs(root, {'example.py': oid})
            source.unlink()
            source.symlink_to(extra)
            with self.assertRaises(ValueError):
                verify_blobs(root, {'example.py': oid, 'unexpected.py': oid})
            source.unlink()
            with self.assertRaises(ValueError):
                verify_blobs(root, {'example.py': oid})

    def test_fixed_oracle_rejects_mismatch_and_missing_case(self):
        check_results(dict(EXPECTED))
        actual = dict(EXPECTED)
        actual['numeric-boundary'] = ('wrong', True, True)
        with self.assertRaises(ValueError):
            check_results(actual)
        actual = dict(EXPECTED)
        del actual['explicit-null']
        with self.assertRaises(ValueError):
            check_results(actual)

    def test_structured_oracle_detects_gate_or_group_mismatch(self):
        check_structured_results(dict(STRUCTURED_EXPECTED))
        actual = dict(STRUCTURED_EXPECTED)
        actual['cascade-wrong-organ'] = (True, False, True)
        with self.assertRaises(ValueError):
            check_structured_results(actual)
        actual = dict(STRUCTURED_EXPECTED)
        del actual['nodes-wrong-side']
        with self.assertRaises(ValueError):
            check_structured_results(actual)

    def test_structured_oracle_requires_exact_types(self):
        actual = dict(STRUCTURED_EXPECTED)
        actual['cascade-both-others'] = (1, 1, 0)
        with self.assertRaises(ValueError):
            check_structured_results(actual)

    def test_cohort_fixture_keeps_gold_and_missing_predictions_distinct(self):
        from scripts.digital_registrar_canary import write_cohort
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_cohort(root)
            gold = root / 'data/tcga/annotations/gold/1'
            pred = root / 'results/predictions/tcga/llm/fictional/run01/1'
            self.assertEqual(len(list(gold.glob('*.json'))), 9)
            self.assertEqual(len(list(pred.glob('*.json'))), 8)
            self.assertTrue((gold / 'fictional-06.json').is_file())
            self.assertFalse((pred / 'fictional-06.json').exists())
            import json
            self.assertNotIn('tumor_size', json.loads(
                (pred / 'fictional-03.json').read_text())['cancer_data'])

    def test_cohort_oracle_rejects_denominator_drift(self):
        from scripts.digital_registrar_canary import COHORT_EXPECTED, check_cohort_results
        import copy
        check_cohort_results(copy.deepcopy(COHORT_EXPECTED))
        actual = copy.deepcopy(COHORT_EXPECTED)
        actual['size'][0] = 2
        with self.assertRaises(ValueError):
            check_cohort_results(actual)
        actual = copy.deepcopy(COHORT_EXPECTED)
        actual['eligibility'][0] = True
        with self.assertRaises(ValueError):
            check_cohort_results(actual)

    def test_repeated_fixture_preserves_gold_and_adds_two_complete_runs(self):
        from scripts.digital_registrar_canary import write_cohort, write_repeated_predictions
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_cohort(root)
            write_repeated_predictions(root)
            gold = root / 'data/tcga/annotations/gold/1'
            runs = root / 'results/predictions/tcga/llm/fictional'
            self.assertEqual(len(list((runs / 'run01/1').glob('*.json'))), 8)
            for run in ('run02', 'run03'):
                self.assertEqual(len(list((runs / run / '1').glob('*.json'))), 9)
                for source in gold.glob('*.json'):
                    self.assertEqual(json.loads(source.read_text()), json.loads(
                        (runs / run / '1' / source.name).read_text()))
            self.assertFalse((runs / 'run01/1/fictional-06.json').exists())

    def test_repeated_oracle_detects_case_run_denominator_drift(self):
        from scripts.digital_registrar_canary import MULTIRUN_EXPECTED, check_multirun_results
        import copy
        check_multirun_results(copy.deepcopy(MULTIRUN_EXPECTED))
        changed = copy.deepcopy(MULTIRUN_EXPECTED)
        changed['eligibility'][0] = 9
        with self.assertRaises(ValueError):
            check_multirun_results(changed)
        changed = copy.deepcopy(MULTIRUN_EXPECTED)
        changed['unique_cases'] = 27
        with self.assertRaises(ValueError):
            check_multirun_results(changed)
