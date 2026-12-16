"""Authored LCOV examples test the report boundary, not production coverage."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.coverage_report import normalise_lcov, prepare_report, source_inventory


def example_report(path='src/lib.rs', hits=2):
    return (
        f'TN:fictional-example\nSF:{path}\n'
        'FN:1,discarded_function_metadata\nFNDA:2,discarded_function_metadata\n'
        f'DA:1,{hits}\nDA:2,0\nLF:2\nLH:{int(hits > 0)}\nend_of_record\n'
    )


class LcovBoundaryTests(unittest.TestCase):
    def test_keeps_only_relative_source_paths_and_numeric_line_coverage(self):
        text, summary = normalise_lcov(
            example_report('/checkout/src/lib.rs'), {'src/lib.rs': 3}, Path('/checkout')
        )
        self.assertEqual(text, 'TN:\nSF:src/lib.rs\nDA:1,2\nDA:2,0\nLF:2\nLH:1\nend_of_record\n')
        self.assertEqual(summary, {'source_files': 1, 'lines_found': 2, 'lines_hit': 1})
        self.assertNotIn('discarded_function_metadata', text)
        self.assertNotIn('fictional-example', text)

    def test_empty_or_wholly_unexecuted_reports_are_not_ingestion_evidence(self):
        for report in ('', 'TN:\n', example_report(hits=0)):
            with self.subTest(report=report), self.assertRaises(ValueError):
                normalise_lcov(report, {'src/lib.rs': 3}, Path('/checkout'))

    def test_refuses_paths_outside_exact_tracked_rust_sources(self):
        for path in ('../src/lib.rs', 'src/../lib.rs', '/elsewhere/src/lib.rs',
                     '/checkout-other/src/lib.rs', 'tests/lib.rs', 'src/unknown.rs',
                     'src/link.rs', 'src/lib.rs\x00suffix'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                normalise_lcov(example_report(path), {'src/lib.rs': 3}, Path('/checkout'))

    def test_refuses_incomplete_or_inconsistent_lcov_records(self):
        valid = example_report()
        malformed = (
            valid.replace('end_of_record\n', ''),
            valid.replace('LF:2', 'LF:3'),
            valid.replace('LH:1', 'LH:2'),
            valid.replace('LF:2\n', ''),
            valid.replace('DA:1,2', 'DA:0,2'),
            valid.replace('DA:1,2', 'DA:4,2'),
            valid.replace('DA:1,2', 'DA:1,-2'),
            valid.replace('DA:1,2', 'DA:1,2\nDA:1,2'),
            valid.replace('DA:1,2', 'DA:1,2\nUNSUPPORTED:value'),
            valid + valid,
            valid.replace('LF:2', 'LF:2\nLF:2'),
            valid.replace('SF:src/lib.rs', 'SF:src/lib.rs\nSF:src/lib.rs'),
        )
        for report in malformed:
            with self.subTest(report=report), self.assertRaises(ValueError):
                normalise_lcov(report, {'src/lib.rs': 3}, Path('/checkout'))

    def test_missing_source_files_cannot_disappear_from_scope(self):
        with self.assertRaises(ValueError):
            normalise_lcov(example_report(), {'src/lib.rs': 3, 'src/module.rs': 4}, Path('/checkout'))

    def test_zero_hit_file_is_retained_when_other_source_was_exercised(self):
        report = example_report() + example_report('src/module.rs', hits=0)
        text, summary = normalise_lcov(
            report, {'src/lib.rs': 3, 'src/module.rs': 3}, Path('/checkout')
        )
        self.assertIn('SF:src/module.rs\nDA:1,0\nDA:2,0\nLF:2\nLH:0\n', text)
        self.assertEqual(summary, {'source_files': 2, 'lines_found': 4, 'lines_hit': 1})


class SourceBoundReportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.root = self.directory / 'source'
        self.root.mkdir()
        self.git('init', '--quiet')
        (self.root / 'src').mkdir()
        (self.root / 'src/lib.rs').write_text('pub fn example() -> u8 {\n    1\n}\n')
        self.git('add', 'src/lib.rs')
        self.git('-c', 'user.name=Coverage fixture', '-c', 'user.email=fixture',
                 'commit', '--quiet', '-m', 'authored fixture')
        self.commit = self.git('rev-parse', 'HEAD').strip()
        self.raw = self.directory / 'raw.lcov'
        self.raw.write_text(example_report(str(self.root / 'src/lib.rs')))
        self.output = self.directory / 'report' / 'coverage.lcov'
        self.receipt = self.directory / 'report' / 'receipt.json'

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True,
                                       stderr=subprocess.DEVNULL)

    def test_report_receipt_binds_exact_commit_bytes_and_source_scope(self):
        receipt = prepare_report(self.root, self.raw, self.output, self.receipt, self.commit)
        self.assertEqual(json.loads(self.receipt.read_text()), receipt)
        self.assertEqual(receipt['commit'], self.commit)
        self.assertEqual(receipt['sha256'], hashlib.sha256(self.output.read_bytes()).hexdigest())
        self.assertEqual(receipt['size_bytes'], self.output.stat().st_size)
        self.assertEqual(receipt['source_files'], 1)
        self.assertEqual(receipt['lines_found'], 2)
        self.assertEqual(receipt['lines_hit'], 1)
        self.assertEqual(receipt['scope'], 'authored-synthetic-rust-source')

    def test_commit_mismatch_fails_before_any_output(self):
        with self.assertRaises(ValueError):
            prepare_report(self.root, self.raw, self.output, self.receipt, '0' * 40)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.receipt.exists())

    def test_modified_source_does_not_match_committed_coverage_basis(self):
        (self.root / 'src/lib.rs').write_text('changed\n')
        with self.assertRaises(ValueError):
            source_inventory(self.root, self.commit)

    def test_symlink_cannot_substitute_an_exact_tracked_source(self):
        (self.root / 'src/lib.rs').unlink()
        replacement = self.directory / 'replacement.rs'
        replacement.write_text('pub fn example() -> u8 {\n    1\n}\n')
        (self.root / 'src/lib.rs').symlink_to(replacement)
        with self.assertRaises(ValueError):
            source_inventory(self.root, self.commit)

    def test_reports_cannot_write_into_source_or_replace_existing_evidence(self):
        with self.assertRaises(ValueError):
            prepare_report(self.root, self.raw, self.root / 'coverage.lcov', self.receipt, self.commit)
        self.output.parent.mkdir()
        self.output.write_text('prior evidence')
        with self.assertRaises((ValueError, FileExistsError)):
            prepare_report(self.root, self.raw, self.output, self.receipt, self.commit)
        self.assertEqual(self.output.read_text(), 'prior evidence')

    def test_symlink_input_and_oversized_report_are_refused(self):
        link = self.directory / 'link.lcov'
        link.symlink_to(self.raw)
        with self.assertRaises(ValueError):
            prepare_report(self.root, link, self.output, self.receipt, self.commit)
        self.raw.write_bytes(b'x' * (5 * 1024 * 1024 + 1))
        with self.assertRaises(ValueError):
            prepare_report(self.root, self.raw, self.output, self.receipt, self.commit)


if __name__ == '__main__':
    unittest.main()
