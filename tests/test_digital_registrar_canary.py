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
