"""Run one fixed native synthetic fixture and emit only a verified aggregate receipt."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

from scripts.experiment_manifest import (
    DIGEST_KEYS, ROOT, canonical_bytes, freeze, verify_assets, verify_checkout, write_frozen,
)

COLUMNS = (
    'assessed', 'unassessed', 'observed', 'derived', 'answerable_exact', 'exact',
    'incorrect_value', 'unsupported_value', 'abstained', 'missing', 'status_mismatch',
    'asserted_values', 'missing_prediction_rows', 'unassessed_value_rows',
    'out_of_universe_rows', 'out_of_universe_value_rows',
)
# Hand-tallied acceptance oracle for fixed prediction sets, not real model performance.
COUNTS = {
    'fixture_a': (5, 1, 2, 1, 1, 2, 1, 1, 0, 1, 0, 3, 1, 1, 1, 1),
    'fixture_b': (5, 1, 2, 1, 3, 4, 0, 0, 1, 0, 0, 3, 0, 0, 0, 0),
}
FIXTURE = 'src/bin/synthetic_benchmark.rs'
ROLE_FILES = {
    'protocol': ('research/scalar-metrics.md', 'research/versioning.md'),
    'sources': (FIXTURE,), 'rights': ('LICENSE', 'PRIVACY.md'),
    'split': (FIXTURE,), 'reference': (FIXTURE,),
    'annotation_schema': ('src/lib.rs',), 'extractor_config': (FIXTURE,),
    'evaluator': ('src/lib.rs', FIXTURE, 'scripts/synthetic_replay.py',
                  'tests/test_synthetic_replay.py'),
    'runtime_lock': ('Cargo.lock', 'Cargo.toml', 'rust-toolchain.toml'),
}


def validate_metrics(raw):
    expected = 'arm,' + ','.join(COLUMNS) + '\n'
    for arm, counts in COUNTS.items():
        expected += arm + ',' + ','.join(map(str, counts)) + '\n'
    if raw != expected.encode('ascii'):
        raise ValueError('synthetic aggregate differs from independent oracle')
    return {arm: dict(zip(COLUMNS, counts, strict=True)) for arm, counts in COUNTS.items()}


def attempt_identity(run, attempt):
    if not all(type(x) is str and re.fullmatch('[1-9][0-9]{0,19}', x) for x in (run, attempt)):
        raise ValueError('invalid hosted attempt identity')
    return f'github:{run}:{attempt}:synthetic'


def file_digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('expected fixed regular source or binary')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def runtime_version(command):
    return subprocess.check_output(command, cwd=ROOT, timeout=15).decode('ascii').strip()


def run(output):
    revision = os.environ['GITHUB_SHA']
    attempt = attempt_identity(os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_RUN_ATTEMPT'])
    verify_checkout(revision)
    destination = output.parent.resolve(strict=True) / output.name
    if destination.is_relative_to(ROOT.resolve()):
        raise ValueError('output must be outside source')
    destination.mkdir(mode=0o700)  # refuses existing destination
    assets = destination / 'roles'
    assets.mkdir(mode=0o700)
    binary = ROOT / 'target/debug/synthetic_benchmark'
    runtime = {
        'rustc': runtime_version(['rustc', '--version']),
        'cargo': runtime_version(['cargo', '--version']),
        'python': platform.python_version(), 'system': platform.system(),
        'machine': platform.machine(), 'kernel': platform.release(),
        'binary_sha256': file_digest(binary),
    }
    if not runtime['rustc'].startswith('rustc 1.99.1 '):
        raise ValueError('unexpected Rust compiler')
    digests = {}
    for role in sorted(DIGEST_KEYS):
        if role == 'runtime_environment':
            record = {'role': role, 'scope': 'synthetic', 'runtime': runtime}
        elif role in ROLE_FILES:
            record = {'role': role, 'scope': 'synthetic', 'files': {
                p: file_digest(ROOT / p) for p in ROLE_FILES[role]}}
        else:
            record = {'role': role, 'scope': 'synthetic', 'status': 'not_applicable',
                      'reason': 'fixed pre-authored scalar predictions; no extraction or coding'}
        raw = canonical_bytes(record) + b'\n'
        (assets / (role + '.json')).write_bytes(raw)
        digests[role] = hashlib.sha256(raw).hexdigest()
    frozen = freeze({'schema_version': 1, 'scope': 'synthetic', 'source_revision': revision,
                     'freeze_id': 'fixed-scalar-comparison-v1', 'seed': 0,
                     'backend': 'deterministic', 'model_manifest_sha256': None,
                     'digests': digests})
    write_frozen(destination / 'frozen.json', frozen)
    verify_assets(frozen, assets)
    first = subprocess.run([str(binary)], cwd=ROOT, capture_output=True, check=True, timeout=10)
    second = subprocess.run([str(binary)], cwd=ROOT, capture_output=True, check=True, timeout=10)
    metrics = validate_metrics(first.stdout)
    if first.stderr or second.stderr or first.stdout != second.stdout:
        raise ValueError('synthetic replay mismatch')
    if file_digest(binary) != runtime['binary_sha256']:
        raise ValueError('binary changed during execution')
    verify_checkout(revision)
    verify_assets(frozen, assets)
    receipt = {'schema_version': 1, 'scope': 'synthetic', 'source_revision': revision,
               'run_id': frozen['run_id'], 'attempt_id': attempt, 'result': 'pass',
               'metrics': metrics, 'aggregate_sha256': hashlib.sha256(first.stdout).hexdigest(),
               'identical_replay': True, 'runtime': runtime,
               'limits': ['fixed synthetic predictions only', 'not Digital Registrar scoring',
                          'no model execution or clinical data admission']}
    with (destination / 'receipt.json').open('xb') as stream:
        stream.write(canonical_bytes(receipt) + b'\n')
    print('Fixed synthetic comparison and exact replay passed; no clinical result asserted.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        run(args.output)
    except (KeyError, ValueError, OSError, subprocess.SubprocessError):
        print('Fixed synthetic comparison failed; no result accepted.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
