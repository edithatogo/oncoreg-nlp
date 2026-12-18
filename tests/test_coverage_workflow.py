"""Execute the data-only upload boundary with authored reports in hosted CI."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest


class CoverageUploadBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='coverage boundary ')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.directory = self.root / 'oncoreg-coverage'
        self.directory.mkdir()
        self.report = self.directory / 'coverage.json'
        self.manifest = self.directory / 'receipt.json'
        self.commit = '1' * 40
        workflow = (Path(__file__).resolve().parents[1] /
                    '.github/workflows/native-research-smoke.yml').read_text()
        step = workflow.split('name: Verify exact same-run report before upload\n', 1)[1]
        self.script = textwrap.dedent(step.split("python3 - <<'PY'\n", 1)[1]
                                     .split('\n          PY', 1)[0])
        self.write_report(json.dumps({'coverage': {
            'src/lib.rs': {'1': '2/2', '2': '1/2', '3': '0/1'},
        }}).encode())

    def write_report(self, payload):
        self.report.write_bytes(payload)
        self.digest = hashlib.sha256(payload).hexdigest()
        self.receipt = {
            'schema_version': 2, 'format': 'codecov-regions-v1',
            'scope': 'authored-synthetic-rust-source', 'commit': self.commit,
            'source_files': 1, 'lines_found': 3, 'lines_hit': 2,
            'lines_full': 1, 'lines_partial': 1,
            'size_bytes': len(payload), 'sha256': self.digest,
        }
        self.manifest.write_text(json.dumps(self.receipt))

    def verify(self, **environment):
        return subprocess.run(
            [sys.executable, '-c', self.script], capture_output=True, text=True,
            env={**os.environ, 'RUNNER_TEMP': str(self.root),
                 'EXPECTED_COMMIT': self.commit, 'MEASURED_COMMIT': self.commit,
                 'EXPECTED_DIGEST': self.digest, **environment}, timeout=20,
        )

    def test_real_verifier_accepts_bound_fractions_and_creates_empty_inventory(self):
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            'status': 'validated', 'commit': self.commit, 'sha256': self.digest,
        })
        network = self.root / 'oncoreg-codecov-network'
        self.assertTrue(network.is_dir())
        self.assertEqual(list(network.iterdir()), [])
        self.assertFalse(self.report.is_relative_to(network))

    def test_tampered_report_wrong_digest_or_wrong_source_commit_are_rejected(self):
        for environment in ({'EXPECTED_DIGEST': '0' * 64},
                            {'EXPECTED_COMMIT': '2' * 40},
                            {'MEASURED_COMMIT': '2' * 40}):
            with self.subTest(environment=environment):
                self.assertNotEqual(self.verify(**environment).returncode, 0)
        self.report.write_bytes(self.report.read_bytes() + b' ')
        self.assertNotEqual(self.verify().returncode, 0)

    def test_extra_files_symlinks_and_preexisting_network_roots_are_rejected(self):
        extra = self.directory / 'extra.txt'
        extra.write_text('authored boundary fixture')
        self.assertNotEqual(self.verify().returncode, 0)
        extra.unlink()
        original = self.root / 'original.json'
        self.report.rename(original)
        self.report.symlink_to(original)
        self.assertNotEqual(self.verify().returncode, 0)
        self.report.unlink()
        original.rename(self.report)
        (self.root / 'oncoreg-codecov-network').mkdir()
        self.assertNotEqual(self.verify().returncode, 0)

    def test_receipt_cannot_promote_partial_lines_or_add_unreviewed_metadata(self):
        for changes in ({'lines_full': 2, 'lines_partial': 0},
                        {'lines_hit': True}, {'source_files': 2},
                        {'format': 'unknown'}, {'metadata': 'authored fixture'}):
            with self.subTest(changes=changes):
                self.manifest.write_text(json.dumps({**self.receipt, **changes}))
                self.assertNotEqual(self.verify().returncode, 0)

    def test_duplicate_keys_paths_and_non_fraction_payloads_are_rejected(self):
        original = self.report.read_bytes()
        cases = (
            original.replace(b'"2": "1/2"', b'"2": "0/2", "2": "1/2"'),
            original.replace(b'src/lib.rs', b'src/../lib.rs'),
            original.replace(b'"1/2"', b'"2/1"'),
            original.replace(b'"1/2"', b'true'),
        )
        for payload in cases:
            with self.subTest(payload=payload):
                self.write_report(payload)
                self.assertNotEqual(self.verify().returncode, 0)


if __name__ == '__main__':
    unittest.main()
