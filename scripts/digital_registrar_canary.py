"""Exercise the original, pinned Digital Registrar field scorer on fictional values only."""

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys

REVISION = '98168be4c23ea84661cdd2838297437033241885'
TREE = 'e89eef3aa0ab2fb879d0f7c40505e5d4a1a4a81c'
ROOT = Path(__file__).resolve().parents[1]
BLOBS = {
    'LICENSE': 'efd85ac566b833cc849817b746012b565d6bf595',
    'uv.lock': 'd51a385f730b87b1cced12200ff8531d74813821',
    'scripts/eval/__init__.py': '009b6803d2baa9c95b9ac7f34515b776f810cff7',
    'scripts/eval/_common/__init__.py': 'f55a5e7bc11dbd2290e46320957b512c0e6b4f4f',
    'scripts/eval/_common/loaders.py': 'b232543dd8af0cd38c166c0b1214f16dde1fa48f',
    'scripts/eval/_common/outcome.py': '13019730667b9c4230d20ccfa6acde0627e7fa64',
    'src/digital_registrar_research/__init__.py': '6767b8505cf5c694ef271e4325457859f3b35374',
    'src/digital_registrar_research/benchmarks/__init__.py': 'b911adac0586caa3c148e8405d71e8ba3a954bec',
    'src/digital_registrar_research/benchmarks/eval/__init__.py': '1fc2561f354aa6cd2d4bb4891e7bcf92f38ba209',
    'src/digital_registrar_research/benchmarks/eval/metrics.py': 'e0183421a6b6adc50f64f7a20b756c557731f381',
    'src/digital_registrar_research/benchmarks/eval/scope.py': '7b6f558c1f9b1a4d3598b843a6b41ce2eaae77d1',
    'src/digital_registrar_research/benchmarks/eval/scope_organs.py': '5a127f3c3d152b2de1716e63eab0c5442e5df518',
}
VERSIONS = {'pandas': '3.0.3', 'numpy': '2.4.6', 'python-dateutil': '2.9.0.post0', 'six': '1.17.0'}
# Independent expected triples: outcome, gold_present, attempted.
EXPECTED = {
    'numeric-boundary': ('correct', True, True),
    'numeric-outside': ('wrong', True, True),
    'normalized-string': ('correct', True, True),
    'explicit-null': ('wrong', True, True),
    'missing-key': ('field_missing', True, False),
    'parse-failure': ('parse_error', True, False),
    'null-scalar-pair': ('correct', False, True),
    'list-order': ('correct', True, True),
    'list-subset': ('wrong', True, True),
    'null-list-gold': ('ineligible', False, True),
    'organ-specific-scalar': ('correct', True, True),
}


def verify_blobs(root, expected):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('invalid upstream checkout')
    found = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        here = Path(directory)
        if here == root:
            dirs[:] = [name for name in dirs if name != '.git']
            files = [name for name in files if name != '.git']
        if any((here / name).is_symlink() for name in dirs + files):
            raise ValueError('symlink in upstream source inventory')
        found.update((here / name).relative_to(root).as_posix() for name in files)
    if found != set(expected):
        raise ValueError('unexpected upstream source inventory')
    digests = {}
    for path, oid in sorted(expected.items()):
        source = root / path
        if not source.is_file() or source.stat().st_size > 1024 * 1024:
            raise ValueError('invalid upstream source file')
        raw = source.read_bytes()
        actual = hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()
        if actual != oid:
            raise ValueError('upstream source object mismatch')
        digests[path] = hashlib.sha256(raw).hexdigest()
    return digests


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.DEVNULL,
                                   timeout=10).decode('ascii').strip()


def check_results(actual):
    if actual != EXPECTED:
        raise ValueError('upstream scorer differs from prespecified synthetic oracle')


def run_cases(module):
    """Invoke the upstream classifier, not a local approximation of its rules."""
    def record(name, field, gold, prediction, organ='breast', failed=False):
        reference = {'cancer_category': organ, 'cancer_data': {field: gold}}
        case = (module.CaseLoad.parse_failed('json_parse') if failed else
                module.CaseLoad.ok_load({'cancer_data': prediction}))
        outcome = module.classify_outcome(reference, case, field, organ=organ)
        return name, (outcome.kind, outcome.gold_present, outcome.attempted)

    return dict([
        record('numeric-boundary', 'tumor_size', 12, {'tumor_size': 14}),
        record('numeric-outside', 'tumor_size', 12, {'tumor_size': 15}),
        record('normalized-string', 'grade', ' G2 ', {'grade': 'g2'}),
        record('explicit-null', 'tumor_size', 12, {'tumor_size': None}),
        record('missing-key', 'tumor_size', 12, {}),
        record('parse-failure', 'tumor_size', 12, {}, failed=True),
        record('null-scalar-pair', 'tumor_size', None, {'tumor_size': None}),
        record('list-order', 'vascular_invasion', ['a', 'b'], {'vascular_invasion': ['b', 'a']}, 'liver'),
        record('list-subset', 'vascular_invasion', ['a', 'b'], {'vascular_invasion': ['a']}, 'liver'),
        record('null-list-gold', 'vascular_invasion', None, {'vascular_invasion': []}, 'liver'),
        record('organ-specific-scalar', 'tumor_extent', 'a', {'tumor_extent': 'a'}, 'esophagus'),
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream', type=Path)
    args = parser.parse_args()
    try:
        root = args.upstream.resolve(strict=True)
        if git(root, 'rev-parse', 'HEAD') != REVISION or git(root, 'rev-parse', 'HEAD^{tree}') != TREE:
            raise ValueError('upstream revision mismatch')
        digests = verify_blobs(root, BLOBS)
        versions = {name: importlib.metadata.version(name) for name in VERSIONS}
        if versions != VERSIONS or sys.version_info[:3] != (3, 13, 5):
            raise ValueError('evaluator environment mismatch')
        consumer = git(ROOT, 'rev-parse', 'HEAD')
        if consumer != os.environ['GITHUB_SHA']:
            raise ValueError('consumer checkout mismatch')
        sys.path[:0] = [str(root), str(root / 'src')]
        from scripts.eval._common import outcome
        if Path(outcome.__file__).resolve() != root / 'scripts/eval/_common/outcome.py':
            raise ValueError('unexpected scorer module')
        actual = run_cases(outcome)
        check_results(actual)
        check_results(run_cases(outcome))
        print(json.dumps({'schema_version': 1, 'scope': 'fixed-synthetic-field-scorer',
                          'consumer_revision': consumer, 'upstream_revision': REVISION,
                          'upstream_tree': TREE, 'source_sha256': digests,
                          'python': sys.version.split()[0], 'dependencies': versions,
                          'run': os.environ['GITHUB_RUN_ID'], 'attempt': os.environ['GITHUB_RUN_ATTEMPT'],
                          'outcomes': actual, 'result': 'pass'}, sort_keys=True))
    except (ValueError, OSError, KeyError, ImportError, subprocess.SubprocessError):
        print('Pinned synthetic scorer qualification failed; no clinical result accepted.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
