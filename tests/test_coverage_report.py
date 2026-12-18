"""Authored LCOV examples test the report boundary, not production coverage."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.coverage_report import main, normalise_lcov, prepare_report, source_inventory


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


class CodecovRegionBoundaryTests(unittest.TestCase):
    """Authored data exercises the pinned producer's per-line region fractions."""

    def normalise(self, text, sources=None):
        from scripts.coverage_report import normalise_codecov
        return normalise_codecov(text, sources or {'src/lib.rs': 3}, Path('/checkout'))

    def test_keeps_full_partial_and_zero_region_fractions_distinct(self):
        raw = json.dumps({'coverage': {
            '/checkout/src/lib.rs': {'3': '0/2', '2': '1/2', '1': '2/2'},
            './src/module.rs': {'1': '0/1'},
        }})
        text, summary = self.normalise(raw, {'src/lib.rs': 3, 'src/module.rs': 2})
        self.assertEqual(json.loads(text), {'coverage': {
            'src/lib.rs': {'1': '2/2', '2': '1/2', '3': '0/2'},
            'src/module.rs': {'1': '0/1'},
        }})
        self.assertEqual(summary, {'source_files': 2, 'lines_found': 4,
                                  'lines_hit': 2, 'lines_full': 1, 'lines_partial': 1})
        self.assertNotIn('/checkout', text)

    def test_rejects_empty_wholly_missed_or_missing_source_scope(self):
        cases = ({'coverage': {}}, {'coverage': {'src/lib.rs': {}}},
                 {'coverage': {'src/lib.rs': {'1': '0/1'}}},
                 {'coverage': {'src/module.rs': {'1': '1/1'}}})
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.normalise(json.dumps(value))
        with self.assertRaises(ValueError):
            self.normalise('{"coverage":{"src/lib.rs":{"1":"1/1"}}}',
                           {'src/lib.rs': 3, 'src/module.rs': 2})

    def test_no_unknown_metadata_or_non_object_shapes_are_admitted(self):
        cases = (None, [], True, 1, 'fixture text', {}, {'coverage': []},
                 {'coverage': {'src/lib.rs': ['1/1']}},
                 {'coverage': {'src/lib.rs': {'1': '1/1'}}, 'metadata': 'fixture text'},
                 {'coverage': {'src/lib.rs': {'1': '1/1', 'name': 'fixture text'}}})
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.normalise(json.dumps(value))

    def test_rejects_duplicate_json_keys_at_every_depth(self):
        cases = (
            '{"coverage":{},"coverage":{"src/lib.rs":{"1":"1/1"}}}',
            '{"coverage":{"src/lib.rs":{"1":"0/1"},"src/lib.rs":{"1":"1/1"}}}',
            '{"coverage":{"src/lib.rs":{"1":"0/1","1":"1/1"}}}',
        )
        for raw in cases:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.normalise(raw)

    def test_rejects_path_aliases_traversal_and_untracked_sources(self):
        for path in ('../src/lib.rs', 'src/../lib.rs', '/elsewhere/src/lib.rs',
                     '/checkout-other/src/lib.rs', 'tests/lib.rs', 'src/unknown.rs',
                     'src/lib.rs\x00suffix'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.normalise(json.dumps({'coverage': {path: {'1': '1/1'}}}))
        with self.assertRaises(ValueError):
            self.normalise(json.dumps({'coverage': {
                'src/lib.rs': {'1': '0/1'}, '/checkout/src/lib.rs': {'1': '1/1'},
            }}))

    def test_line_positions_must_be_canonical_and_within_source(self):
        for line in ('0', '4', '-1', '01', '1.0', '1-2', '1\n', str(2**63)):
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.normalise(json.dumps({'coverage': {'src/lib.rs': {line: '1/1'}}}))

    def test_only_bounded_canonical_region_fractions_are_accepted(self):
        cases = (None, True, 1, 1.0, [], {}, '1', '1/0', '-1/2', '3/2',
                 '01/2', '1/02', '1/2/3', '1/2\n', 'NaN', f'1/{2**63}')
        for fraction in cases:
            with self.subTest(fraction=fraction), self.assertRaises(ValueError):
                self.normalise(json.dumps({'coverage': {'src/lib.rs': {'1': fraction}}}))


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

    def test_region_report_retains_fractions_and_binds_its_format_and_counts(self):
        self.raw.write_text(json.dumps({'coverage': {
            str(self.root / 'src/lib.rs'): {'1': '2/2', '2': '1/2', '3': '0/1'},
        }}))
        receipt = prepare_report(self.root, self.raw, self.output, self.receipt,
                                 self.commit, report_format='codecov')
        self.assertEqual(receipt['schema_version'], 2)
        self.assertEqual(receipt['format'], 'codecov-regions-v1')
        self.assertEqual(receipt['commit'], self.commit)
        self.assertEqual(receipt['sha256'], hashlib.sha256(self.output.read_bytes()).hexdigest())
        self.assertEqual(receipt['size_bytes'], self.output.stat().st_size)
        self.assertEqual((receipt['source_files'], receipt['lines_found'], receipt['lines_hit'],
                          receipt['lines_full'], receipt['lines_partial']), (1, 3, 2, 1, 1))
        self.assertEqual(json.loads(self.output.read_text()), {
            'coverage': {'src/lib.rs': {'1': '2/2', '2': '1/2', '3': '0/1'}},
        })

    def test_unsupported_format_cannot_fall_back_to_lcov(self):
        with self.assertRaises(ValueError):
            prepare_report(self.root, self.raw, self.output, self.receipt,
                           self.commit, report_format='unknown')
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


class RejectionDiagnosticTests(unittest.TestCase):
    def rejection_reason(self, error):
        output, errors = io.StringIO(), io.StringIO()
        arguments = [
            'coverage_report.py', '--root', '/fixture/source', '--input', '/fixture/raw.lcov',
            '--output', '/fixture/output.lcov', '--receipt', '/fixture/receipt.json',
            '--commit', '0' * 40,
        ]
        previous_mask = os.umask(0o077)
        try:
            with patch('sys.argv', arguments), \
                    patch('scripts.coverage_report.prepare_report', side_effect=error), \
                    redirect_stdout(output), redirect_stderr(errors):
                result = main()
        finally:
            os.umask(previous_mask)
        self.assertEqual(result, 1)
        self.assertEqual(errors.getvalue(), '')
        diagnostic = json.loads(output.getvalue())
        self.assertEqual(set(diagnostic), {'status', 'reason'})
        self.assertEqual(diagnostic['status'], 'rejected')
        return diagnostic['reason']

    def test_known_admission_failures_have_distinct_fixed_reason_codes(self):
        expected = {
            'commit mismatch': 'commit_mismatch',
            'source bytes differ': 'source_bytes_differ',
            'invalid counter': 'invalid_counter',
            'untracked source path': 'untracked_source_path',
            'inconsistent totals': 'inconsistent_totals',
            'unsupported record': 'unsupported_record',
            'incomplete source scope': 'incomplete_source_scope',
            'no executed source lines': 'no_executed_source_lines',
        }
        for message, reason in expected.items():
            with self.subTest(reason=reason):
                self.assertEqual(self.rejection_reason(ValueError(message)), reason)

    def test_io_decode_and_git_failures_emit_no_exception_values(self):
        marker = 'fixture-value-must-not-be-logged'
        examples = (
            (OSError(marker), 'coverage_io_error'),
            (UnicodeDecodeError('utf-8', marker.encode(), 0, 1, marker), 'coverage_decode_error'),
            (subprocess.CalledProcessError(1, [marker], output=marker, stderr=marker), 'coverage_git_error'),
            (subprocess.TimeoutExpired([marker], 30, output=marker, stderr=marker), 'coverage_git_error'),
        )
        for error, reason in examples:
            with self.subTest(reason=reason):
                self.assertEqual(self.rejection_reason(error), reason)

    def test_unknown_and_custom_errors_keep_the_generic_reason(self):
        class UntrustedError(ValueError):
            def __str__(self):
                raise AssertionError('exception stringification is forbidden')

        class UntrustedText(str):
            def __hash__(self):
                raise AssertionError('untrusted mapping lookup is forbidden')

        examples = (
            ValueError('fixture-value-must-not-be-logged'),
            ValueError('commit mismatch', 'fixture-value-must-not-be-logged'),
            ValueError(UntrustedText('commit mismatch')),
            UntrustedError('commit mismatch'),
        )
        for error in examples:
            self.assertEqual(self.rejection_reason(error), 'invalid_coverage_report')


class TotalsDiagnosticTests(unittest.TestCase):
    def test_invalid_or_custom_totals_never_reach_the_diagnostic(self):
        from scripts.coverage_report import TotalsMismatch, rejection_payload

        class UntrustedTotals(TotalsMismatch):
            def __str__(self):
                raise AssertionError('exception stringification is forbidden')

        class UntrustedValue:
            def __str__(self):
                raise AssertionError('value stringification is forbidden')

        examples = [TotalsMismatch(), TotalsMismatch(1, 2, 3),
                    TotalsMismatch(1, 2, 3, 4, 5), UntrustedTotals(3, 2, 1, 1)]
        for value in (True, -1, 2**63, 1.0, 'fixture-value-must-not-be-logged', UntrustedValue()):
            for index in range(4):
                counters = [3, 2, 1, 1]
                counters[index] = value
                examples.append(TotalsMismatch(*counters))
        for error in examples:
            self.assertEqual(rejection_payload(error), {
                'status': 'rejected', 'reason': 'invalid_coverage_report',
            })

    def test_mismatch_diagnostic_contains_only_bounded_numeric_totals(self):
        cases = (
            (example_report().replace('LF:2', 'LF:3'), (3, 2, 1, 1)),
            (example_report().replace('LH:1', 'LH:2'), (2, 2, 2, 1)),
        )
        for report, counters in cases:
            with self.subTest(counters=counters):
                output, errors = io.StringIO(), io.StringIO()
                arguments = [
                    'coverage_report.py', '--root', '/fixture/source',
                    '--input', '/fixture/raw.lcov', '--output', '/fixture/output.lcov',
                    '--receipt', '/fixture/receipt.json', '--commit', '0' * 40,
                ]

                def reject(*args, **kwargs):
                    return normalise_lcov(report, {'src/lib.rs': 3}, Path('/checkout'))

                previous_mask = os.umask(0o077)
                try:
                    with patch('sys.argv', arguments), \
                            patch('scripts.coverage_report.prepare_report', side_effect=reject), \
                            redirect_stdout(output), redirect_stderr(errors):
                        result = main()
                finally:
                    os.umask(previous_mask)
                self.assertEqual(result, 1)
                self.assertEqual(errors.getvalue(), '')
                self.assertEqual(json.loads(output.getvalue()), {
                    'status': 'rejected', 'reason': 'inconsistent_totals',
                    'totals': dict(zip(
                        ('reported_lines', 'observed_lines', 'reported_hits', 'observed_hits'),
                        counters,
                    )),
                })


if __name__ == '__main__':
    unittest.main()
