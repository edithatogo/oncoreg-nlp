"""Admit only source-bound numeric LCOV from the authored synthetic Rust suite."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess

MAX_BYTES = 5 * 1024 * 1024
SOURCE_PATH = re.compile(r'src/(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*[A-Za-z0-9_-][A-Za-z0-9_.-]*\.rs')


class TotalsMismatch(ValueError):
    """An admission failure carrying only reported and observed numeric totals."""


def bounded_read(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise ValueError('unsupported report or source')
    payload = path.read_bytes()
    if len(payload) > MAX_BYTES:
        raise ValueError('oversized report or source')
    return payload


def source_inventory(root, commit):
    """Bind source lines to an exact checkout; no repository code is executed."""
    root = root.resolve(strict=True)
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('invalid commit')

    def git(*args):
        return subprocess.check_output(
            ['git', '-C', str(root), *args], stderr=subprocess.DEVNULL, timeout=30
        )

    if git('rev-parse', 'HEAD').decode().strip() != commit:
        raise ValueError('commit mismatch')
    inventory = {}
    for entry in git('ls-tree', '-r', '-z', commit, '--', 'src').split(b'\0'):
        if not entry:
            continue
        header, raw_path = entry.split(b'\t', 1)
        mode, kind, oid = header.split()
        name = raw_path.decode('utf-8')
        if not name.endswith('.rs'):
            continue
        if mode not in (b'100644', b'100755') or kind != b'blob' or not SOURCE_PATH.fullmatch(name):
            raise ValueError('unsupported source')
        path = root / name
        if any(parent.is_symlink() for parent in (path, *path.parents) if parent != root):
            raise ValueError('source symlink')
        committed = git('cat-file', 'blob', oid.decode('ascii'))
        if len(committed) > MAX_BYTES or bounded_read(path) != committed:
            raise ValueError('source bytes differ')
        inventory[name] = len(committed.decode('utf-8').splitlines())
    actual = {path.relative_to(root).as_posix() for path in (root / 'src').rglob('*.rs')}
    if not inventory or actual != set(inventory):
        raise ValueError('untracked or missing source')
    return inventory


def normalise_lcov(text, sources, root):
    """Discard names/metadata; keep validated paths, line numbers and counters."""
    records, current, counts, totals = {}, None, {}, {}
    ignored = {'FN', 'FNDA', 'FNF', 'FNH', 'BRDA', 'BRF', 'BRH'}

    def number(value):
        if not re.fullmatch(r'[0-9]+', value) or int(value) > 2**63 - 1:
            raise ValueError('invalid counter')
        return int(value)

    def source_name(value):
        if '\0' in value or any(part == '..' for part in PurePosixPath(value).parts):
            raise ValueError('invalid path')
        prefix = str(root).rstrip('/') + '/'
        if value.startswith(prefix):
            value = value[len(prefix):]
        elif value.startswith('./'):
            value = value[2:]
        if not SOURCE_PATH.fullmatch(value) or value not in sources:
            raise ValueError('untracked source path')
        return value

    for line in text.splitlines():
        if line.startswith('TN:') and current is None:
            continue
        if line == 'end_of_record':
            if current is None or set(totals) != {'LF', 'LH'}:
                raise ValueError('incomplete record')
            found, hit = len(counts), sum(value > 0 for value in counts.values())
            if totals != {'LF': found, 'LH': hit}:
                raise TotalsMismatch(totals['LF'], found, totals['LH'], hit)
            records[current] = dict(counts)
            current, counts, totals = None, {}, {}
            continue
        key, separator, value = line.partition(':')
        if not separator:
            raise ValueError('invalid record')
        if key == 'SF':
            if current is not None:
                raise ValueError('nested record')
            current = source_name(value)
            if current in records:
                raise ValueError('duplicate source')
        elif current is None:
            raise ValueError('record without source')
        elif key == 'DA':
            parts = value.split(',')
            if len(parts) not in (2, 3):
                raise ValueError('invalid line counter')
            position, hits = number(parts[0]), number(parts[1])
            if not 1 <= position <= sources[current] or position in counts:
                raise ValueError('invalid source line')
            counts[position] = hits
        elif key in {'LF', 'LH'}:
            if key in totals:
                raise ValueError('duplicate total')
            totals[key] = number(value)
        elif key not in ignored:
            raise ValueError('unsupported record')

    if current is not None or not records or set(records) != set(sources):
        raise ValueError('incomplete source scope')
    found = sum(len(lines) for lines in records.values())
    hit = sum(count > 0 for lines in records.values() for count in lines.values())
    if not found or not hit:
        raise ValueError('no executed source lines')
    normalised = []
    for name, lines in sorted(records.items()):
        normalised.extend(('TN:', 'SF:' + name))
        normalised.extend(f'DA:{position},{count}' for position, count in sorted(lines.items()))
        normalised.extend((f'LF:{len(lines)}', f'LH:{sum(count > 0 for count in lines.values())}', 'end_of_record'))
    return '\n'.join(normalised) + '\n', {'source_files': len(records), 'lines_found': found, 'lines_hit': hit}


def prepare_report(root, raw, output, receipt_path, commit):
    root = root.resolve(strict=True)
    destinations = (output, receipt_path)
    if len({path.resolve() for path in (raw, *destinations)}) != 3:
        raise ValueError('report path collision')
    for destination in destinations:
        if destination.is_symlink() or destination.resolve().is_relative_to(root) or destination.exists():
            raise ValueError('unsafe report destination')
    sources = source_inventory(root, commit)
    report, summary = normalise_lcov(bounded_read(raw).decode('utf-8'), sources, root)
    payload = report.encode('utf-8')
    receipt = {
        'schema_version': 1,
        'commit': commit,
        'scope': 'authored-synthetic-rust-source',
        **summary,
        'size_bytes': len(payload),
        'sha256': hashlib.sha256(payload).hexdigest(),
    }
    for destination in destinations:
        destination.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream:
        stream.write(payload)
    with receipt_path.open('x', encoding='utf-8') as stream:
        json.dump(receipt, stream, sort_keys=True, indent=2)
        stream.write('\n')
    return receipt


def rejection_reason(error):
    """Return a fixed code without formatting or returning exception values."""
    if isinstance(error, UnicodeError):
        return 'coverage_decode_error'
    if isinstance(error, subprocess.SubprocessError):
        return 'coverage_git_error'
    if isinstance(error, OSError):
        return 'coverage_io_error'
    reasons = {
        'unsupported report or source': 'unsupported_report_or_source',
        'oversized report or source': 'oversized_report_or_source',
        'invalid commit': 'invalid_commit',
        'commit mismatch': 'commit_mismatch',
        'unsupported source': 'unsupported_source',
        'source symlink': 'source_symlink',
        'source bytes differ': 'source_bytes_differ',
        'untracked or missing source': 'untracked_or_missing_source',
        'invalid counter': 'invalid_counter',
        'invalid path': 'invalid_path',
        'untracked source path': 'untracked_source_path',
        'incomplete record': 'incomplete_record',
        'inconsistent totals': 'inconsistent_totals',
        'invalid record': 'invalid_record',
        'nested record': 'nested_record',
        'duplicate source': 'duplicate_source',
        'record without source': 'record_without_source',
        'invalid line counter': 'invalid_line_counter',
        'invalid source line': 'invalid_source_line',
        'duplicate total': 'duplicate_total',
        'unsupported record': 'unsupported_record',
        'incomplete source scope': 'incomplete_source_scope',
        'no executed source lines': 'no_executed_source_lines',
        'report path collision': 'report_path_collision',
        'unsafe report destination': 'unsafe_report_destination',
    }
    if type(error) is ValueError and len(error.args) == 1 and type(error.args[0]) is str:
        return reasons.get(error.args[0], 'invalid_coverage_report')
    return 'invalid_coverage_report'


def rejection_payload(error):
    """Expose bounded aggregate counts only for the exact internal error type."""
    if type(error) is TotalsMismatch:
        values = error.args
        if len(values) == 4 and all(type(value) is int and 0 <= value <= 2**63 - 1
                                    for value in values):
            return {
                'status': 'rejected', 'reason': 'inconsistent_totals',
                'totals': dict(zip(
                    ('reported_lines', 'observed_lines', 'reported_hits', 'observed_hits'),
                    values,
                )),
            }
    return {'status': 'rejected', 'reason': rejection_reason(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--commit', required=True)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        receipt = prepare_report(args.root, args.input, args.output, args.receipt, args.commit)
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError) as error:
        print(json.dumps(rejection_payload(error)))
        return 1
    print(json.dumps({'status': 'validated', **receipt}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
