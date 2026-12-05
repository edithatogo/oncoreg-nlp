"""Exercise the original, pinned Digital Registrar field and structured scorers on fictional values only."""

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
    'src/digital_registrar_research/benchmarks/eval/nested_metrics.py': 'dcb97b3ebd857ad455b15ef7e1f47602a550cdac',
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


# Independent expectations for gate decisions and selected integer/boolean
# metrics. No patient records or upstream-generated dummy corpus is used.
STRUCTURED_EXPECTED = {
    'cascade-wrong-eligibility': (False, None, False),
    'cascade-missing-eligibility': (None, None, False),
    'cascade-negative-agreement': (True, None, False),
    'cascade-wrong-organ': (True, False, False),
    'cascade-missing-organ': (True, None, False),
    'cascade-both-others': (True, True, False),
    'cascade-eligible': (True, True, True),
    'cascade-eligible-size': (True,),
    # TP, FP, FN, examined tolerance, involved tolerance, any-positive
    # correctness, matched-group examined and involved correctness counts.
    'nodes-split-merge': (1, 0, 0, 1, 1, 1, 1, 1),
    'nodes-wrong-side': (0, 1, 1, 1, 1, 1, 0, 0),
    'nodes-count-boundary': (1, 0, 0, 1, 1, 1, 1, 1),
    'nodes-count-outside': (1, 0, 0, 0, 0, 1, 0, 0),
    'nodes-empty-prediction': (0, 0, 1, 0, 0, 0, 0, 0),
    # TP, FP, FN, matched status/distance/category correctness counts,
    # any-involved correctness, closest-distance tolerance (or None).
    'margins-order-and-tolerance': (2, 0, 0, 2, 2, 2, 1, 1),
    'margins-wrong-status': (1, 0, 0, 0, 0, 1, 0, None),
    'margins-missing-group': (1, 0, 1, 1, 0, 1, 0, 0),
    'margins-extra-group': (1, 1, 0, 1, 1, 1, 0, 1),
    'margins-different-category': (1, 0, 0, 1, 1, 0, 1, 1),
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


def check_structured_results(actual):
    # JSON preserves the distinction between booleans and integer counts.
    if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(
            STRUCTURED_EXPECTED, sort_keys=True, allow_nan=False):
        raise ValueError('upstream structured scorer differs from synthetic oracle')


def run_structured_cases(metrics, nested):
    """Invoke upstream case-level gating and both nested scorers directly."""
    actual = {}

    def gate(name, gold, pred):
        result = metrics.score_case(gold, pred)
        actual[name] = (result['stage_a']['correct'],
                        result.get('stage_b', {}).get('correct'),
                        result['stage_c_eligible'])
        if name == 'cascade-eligible':
            actual['cascade-eligible-size'] = (result['tumor_size'],)

    gold = {'cancer_excision_report': True, 'cancer_category': 'breast',
            'cancer_data': {'tumor_size': 12}}
    gate('cascade-wrong-eligibility', gold, {'cancer_excision_report': False})
    gate('cascade-missing-eligibility', gold, {})
    gate('cascade-negative-agreement', {'cancer_excision_report': False},
         {'cancer_excision_report': False})
    gate('cascade-wrong-organ', gold,
         {'cancer_excision_report': True, 'cancer_category': 'lung'})
    gate('cascade-missing-organ', gold, {'cancer_excision_report': True})
    others = {'cancer_excision_report': True, 'cancer_category': 'others'}
    gate('cascade-both-others', others, others)
    gate('cascade-eligible', gold, {**gold, 'cancer_data': {'tumor_size': 14}})

    def node(side, examined, involved, station):
        return {'lymph_node_side': side, 'lymph_node_category': 'sentinel',
                'station_name': station, 'examined': examined, 'involved': involved}

    reference_nodes = [node('left', 2, 1, 'a'), node('left', 3, 1, 'b')]
    node_keys = ('ln_station_tp', 'ln_station_fp', 'ln_station_fn',
                 'ln_examined_total_correct_tol', 'ln_involved_total_correct_tol',
                 'ln_any_positive_correct', 'ln_station_examined_correct',
                 'ln_station_involved_correct')
    for name, prediction in (
            ('nodes-split-merge', [node('left', 5, 2, 'c')]),
            ('nodes-wrong-side', [node('right', 5, 2, 'c')]),
            ('nodes-count-boundary', [node('left', 6, 3, 'c')]),
            ('nodes-count-outside', [node('left', 7, 4, 'c')]),
            ('nodes-empty-prediction', [])):
        result = nested.score_lymph_nodes({'regional_lymph_node': reference_nodes},
                                          {'regional_lymph_node': prediction})
        actual[name] = tuple(result[key] for key in node_keys)

    def margin(category, involved, distance):
        return {'margin_category': category, 'margin_involved': involved,
                'distance': distance}

    proximal = margin('proximal', False, 4)
    distal = margin('distal', True, None)
    margin_keys = ('margin_tp', 'margin_fp', 'margin_fn', 'margin_status_correct',
                   'margin_distance_correct', 'margin_category_correct',
                   'margin_any_involved_correct', 'margin_closest_distance_correct_tol')
    for name, reference, prediction in (
            ('margins-order-and-tolerance', [proximal, distal],
             [distal, margin('proximal', False, 6)]),
            ('margins-wrong-status', [proximal], [margin('proximal', True, None)]),
            ('margins-missing-group', [proximal, distal], [margin('proximal', False, 7)]),
            ('margins-extra-group', [proximal], [proximal, distal]),
            ('margins-different-category', [proximal], [margin('distal', False, 4)])):
        result = nested.score_margins({'margins': reference}, {'margins': prediction})
        actual[name] = tuple(result[key] for key in margin_keys)
    return actual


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
        from digital_registrar_research.benchmarks.eval import metrics, nested_metrics
        for module, path in (
                (metrics, 'src/digital_registrar_research/benchmarks/eval/metrics.py'),
                (nested_metrics, 'src/digital_registrar_research/benchmarks/eval/nested_metrics.py')):
            if Path(module.__file__).resolve() != root / path:
                raise ValueError('unexpected structured scorer module')
        actual = run_cases(outcome)
        check_results(actual)
        check_results(run_cases(outcome))
        structured = run_structured_cases(metrics, nested_metrics)
        check_structured_results(structured)
        check_structured_results(run_structured_cases(metrics, nested_metrics))
        print(json.dumps({'schema_version': 2, 'scope': 'fixed-synthetic-field-and-structured-scorer',
                          'consumer_revision': consumer, 'upstream_revision': REVISION,
                          'upstream_tree': TREE, 'source_sha256': digests,
                          'python': sys.version.split()[0], 'dependencies': versions,
                          'run': os.environ['GITHUB_RUN_ID'], 'attempt': os.environ['GITHUB_RUN_ATTEMPT'],
                          'outcomes': actual, 'structured_outcomes': structured,
                          'result': 'pass'}, sort_keys=True, allow_nan=False))
    except (ValueError, OSError, KeyError, ImportError, subprocess.SubprocessError):
        print('Pinned synthetic scorer qualification failed; no clinical result accepted.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
