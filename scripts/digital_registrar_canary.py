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
    'configs/organ_code.yaml': 'f81b2b2c1c712c62308b71083f680425a55341f9',
    'scripts/_config_loader.py': '3bb17e88ba3baf08f628181e9c7286cf416ae113',
    'scripts/eval/cli.py': '8ab92f470da10998ff71f3f1a64be9ca782c25af',
    'src/digital_registrar_research/paths.py': '7bf4bae77f9028bba0a294ee4b719c73fa3c5669',
    'src/digital_registrar_research/benchmarks/organs.py': '9177acb166e615564fb65115a2ac1fe11aaed366',
    'src/digital_registrar_research/benchmarks/eval/multi_primary.py': '81f8daa0a43135238d8a0e8f3b9ae07df83a638d',
    'src/digital_registrar_research/benchmarks/eval/ci.py': 'a6fa699b5b51f67495a08cb8f7021dc892ab3d85',
    'scripts/eval/_common/args.py': '470766a8826a6348c1e48d9979e1bf06ee5d4426',
    'scripts/eval/_common/paths.py': 'd496141e067749d71b4b46d7d1e8d2d4b56b7ed6',
    'scripts/eval/_common/reporting.py': '4726e85a45673f3f05f048c55b90b821f1fd4b80',
    'scripts/eval/_common/stratify.py': '901243c7cac25e0638626db450f43796c19c94a7',
    'scripts/eval/_common/stats_extra.py': 'c87f8af5e0342a78fb1ca24e4b414afc7336013e',
    'scripts/eval/cascade/__init__.py': '44773dc39f5fae24cc65f581c6dc431053c05a4d',
    'scripts/eval/cascade/run_cascade.py': '042c1ccc696758ef7f2674ad99ff952793b3715b',
    'scripts/eval/cascade/biomarkers.py': 'b50302ac6860dbab27868269efcb820d69a09426',
    'scripts/eval/cascade/others.py': '61994c275cb6402b5384a4cd93e1dc4e0401914c',
    'scripts/eval/cascade/paired_tests.py': 'f242d7af7c7f45d87c665297664a4e728d101f3b',
    'scripts/eval/cascade/nested_reductions.py': 'b78bbdb4f5da64b54c38dcabd79537444b3118b6',
    'scripts/eval/cascade/reductions.py': '28b7408cc22be24215e4af69de2912cd03e590c9',
    'src/digital_registrar_research/benchmarks/eval/stats/__init__.py': 'da86a32e8e8117de5cdd5ac6f59111f1c24e5eda',
    'src/digital_registrar_research/benchmarks/eval/stats/cascade_diag.py': 'a68c10923a626b3c1acc78aa0aa649a498aa64b3',
    'src/digital_registrar_research/benchmarks/eval/stats/ci.py': 'c962950ac48b4e03382fc388c9b03906bafcedae',
    'src/digital_registrar_research/benchmarks/eval/stats/concordance.py': '73c18c61ddffe53b41448b2c0eb37b03c2c7f6de',
    'src/digital_registrar_research/benchmarks/eval/stats/effect_size.py': '989a0f3279da7586720129b93d6b97898bf326e6',
    'src/digital_registrar_research/benchmarks/eval/stats/heterogeneity.py': 'a56ed7260f287476102c11cc6a8062b77b3b89f5',
    'src/digital_registrar_research/benchmarks/eval/stats/multiple_comparisons.py': 'e517e2ef8ea9c72a384beb00e18a818d5656e4d3',
    'src/digital_registrar_research/benchmarks/eval/stats/paired.py': '6d6ac1e5ac1b2b43c98ce8ba495bc9752eb40604',
    'src/digital_registrar_research/benchmarks/eval/stats/reliability.py': '5c34915f55abbff504ec7572c219b2d15df852cc',
    'src/digital_registrar_research/benchmarks/eval/stats/result.py': '3f1c34be64912841d96d12166ab5a9a3da03f92e',
    'src/digital_registrar_research/benchmarks/eval/stats/thresholds.py': '9e909723322e6538f59a528dfbd6205b50e2c5bd',
}
VERSIONS = {'pandas': '3.0.3', 'numpy': '2.4.6', 'python-dateutil': '2.9.0.post0', 'six': '1.17.0',
            'scipy': '1.17.1', 'scikit-learn': '1.8.0', 'joblib': '1.5.3',
            'threadpoolctl': '3.6.0', 'pyarrow': '24.0.0', 'PyYAML': '6.0.3'}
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


# Independently tallied single-run, nine-fictional-report cohort. The funnel
# counts gate agreement (including true negatives), not actual rows entering
# the next chapter. Keep these two denominators distinct.
COHORT_EXPECTED = {
    'eligibility': [9, 6, 5, 1, 2, 1],  # total, correct, TP, FP, FN, TN
    'organ': [5, 4],                     # actual Stage B rows, correct
    'size': [3, 2, 1],                   # eligible, attempted, correct
    'funnel': {'A': [9, 6, 3], 'B': [6, 4, 2], 'C': [4, 3, 1]},
    'stage_cases': [9, 5, 3],
    'missing_prediction_cases': 1,
    'others_ledger_rows': 1,
    'nested_fields_present': ['margins', 'regional_lymph_node'],
}


def check_cohort_results(actual):
    if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(
            COHORT_EXPECTED, sort_keys=True, allow_nan=False):
        raise ValueError('upstream cohort denominators differ from synthetic oracle')


def write_cohort(root):
    """Author fixed fictional JSON records in the upstream path convention."""
    gold_dir = root / 'data/tcga/annotations/gold/1'
    pred_dir = root / 'results/predictions/tcga/llm/fictional/run01/1'
    gold_dir.mkdir(parents=True)
    pred_dir.mkdir(parents=True)

    def breast(size, side='left', category='proximal'):
        return {'cancer_excision_report': True, 'cancer_category': 'breast',
                'cancer_data': {'tumor_size': size,
                                'margins': [{'margin_category': category,
                                             'margin_involved': False, 'distance': 4}],
                                'regional_lymph_node': [{'lymph_node_side': side,
                                                         'lymph_node_category': 'sentinel',
                                                         'examined': 5, 'involved': 2}]}}

    gold = breast(12)
    missing_field = {'cancer_excision_report': True, 'cancer_category': 'breast',
                     'cancer_data': {}}
    others = {'cancer_excision_report': True, 'cancer_category': 'others'}
    negative = {'cancer_excision_report': False}
    pairs = [(gold, breast(14)), (gold, breast(15, 'right', 'distal')),
             (gold, missing_field),
             (gold, {'cancer_excision_report': True, 'cancer_category': 'lung'}),
             (gold, negative), (gold, None), (others, others),
             (negative, negative), (negative, gold)]
    for index, (reference, prediction) in enumerate(pairs, 1):
        name = f'fictional-{index:02d}.json'
        (gold_dir / name).write_text(json.dumps(reference, sort_keys=True), encoding='utf-8')
        if prediction is not None:
            (pred_dir / name).write_text(json.dumps(prediction, sort_keys=True), encoding='utf-8')



# The first run has three eligibility errors; two complete fictional
# runs deliberately agree with the reference. They are not model results.
MULTIRUN_EXPECTED = {
    'eligibility': [27, 24, 19, 1, 2, 5],
    'organ': [19, 18],
    'size': [15, 14, 13],
    'funnel': {'A': [9, 9, 0], 'B': [9, 7, 2], 'C': [7, 6, 1]},
    'stage_cases': [9, 7, 6],
    'missing_prediction_cases': 1,
    'others_ledger_rows': 3,
    'nested_fields_present': ['margins', 'regional_lymph_node'],
    'unique_cases': 9,
    'case_runs': [27, 19, 15],
    'majority_correct_eligibility': 9,
    'run_count': 3,
}


def check_multirun_results(actual):
    if json.dumps(actual, sort_keys=True, allow_nan=False) != json.dumps(
            MULTIRUN_EXPECTED, sort_keys=True, allow_nan=False):
        raise ValueError('upstream repeated cohort differs from synthetic oracle')


def write_repeated_predictions(root):
    gold = root / 'data/tcga/annotations/gold/1'
    predictions = root / 'results/predictions/tcga/llm/fictional'
    # Authored fictional control arms only, never an inference pathway.
    for run in ('run02', 'run03'):
        dest = predictions / run / '1'
        dest.mkdir(parents=True)
        for source in sorted(gold.glob('*.json')):
            (dest / source.name).write_bytes(source.read_bytes())


def run_cohort(cli, root, repeated=False):
    """Run original cascade CLI and inspect its persisted output, not a mock."""
    import csv
    import pandas as pd
    import tempfile
    from contextlib import redirect_stdout

    with tempfile.TemporaryDirectory(prefix='dr-fictional-') as directory:
        fixture = Path(directory)
        write_cohort(fixture)
        run_ids = ['run01']
        if repeated:
            write_repeated_predictions(fixture)
            run_ids += ['run02', 'run03']
        out = fixture / 'evaluation'
        cwd = Path.cwd()
        try:
            os.chdir(root)
            # Only aggregate receipt JSON belongs on stdout. All upstream
            # outputs here are fictional; no user-controlled input accepted.
            with redirect_stdout(sys.stderr):
                result = cli.main(['cascade', '--root', str(fixture), '--dataset', 'tcga',
                                   '--method', 'llm', '--model', 'fictional', '--run-ids', *run_ids,
                                   '--organs', '1', '--annotator', 'gold', '--out', str(out)])
        finally:
            os.chdir(cwd)
        if result != 0:
            raise ValueError('original cascade CLI failed')

        def csv_row(relative, field=None):
            with (out / relative).open(encoding='utf-8', newline='') as stream:
                rows = list(csv.DictReader(stream))
            if field is not None:
                rows = [row for row in rows if row.get('field') == field]
            if len(rows) != 1:
                raise ValueError('unexpected cohort reduction cardinality')
            return rows[0]

        a = csv_row('chapter1_eligibility/overall.csv')
        b = csv_row('chapter2_organ_classification/overall.csv')
        size = csv_row('chapter3_field_extraction/per_field_overall.csv', 'tumor_size')
        manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
        if manifest['git_sha'] != REVISION or manifest['extra']['n_runs'] != len(run_ids):
            raise ValueError('unexpected upstream execution identity')
        for chapter in ('chapter4_margins', 'chapter5_lymph_nodes'):
            if not (out / chapter / 'overall.csv').stat().st_size:
                raise ValueError('missing nested cohort reduction')
        atomic = pd.read_parquet(out / 'cascade_atomic.parquet')
        nested = pd.read_parquet(out / 'cascade_nested.parquet')
        stages = [atomic[atomic['cascade_stage'] == stage] for stage in ('A', 'B', 'C')]
        summary = {
            'eligibility': [int(a[key]) for key in ('n_total', 'n_correct', 'tp', 'fp', 'fn', 'tn')],
            'organ': [int(b[key]) for key in ('n_eligible_for_b', 'n_correct')],
            'size': [int(size[key]) for key in ('n_total', 'n_attempted', 'n_correct')],
            'funnel': {stage: [row[key] for key in ('n_total', 'n_passed', 'n_dropped')]
                       for stage, row in manifest['extra']['cascade_funnel'].items()},
            'stage_cases': [int(rows['case_id'].nunique()) for rows in stages],
            'missing_prediction_cases': int(stages[0][stages[0]['parse_error'] == True]['case_id'].nunique()),
            'others_ledger_rows': manifest['extra']['n_others_ledger_rows'],
            'nested_fields_present': sorted(set(nested['field']) & {'margins', 'regional_lymph_node'}),
        }
        if repeated:
            stage_a = stages[0]
            if (stage_a.duplicated(['case_id', 'run_id']).any()
                    or not (stage_a.groupby('case_id')['run_id'].nunique() == len(run_ids)).all()
                    or set(stage_a['run_id']) != set(run_ids)):
                raise ValueError('incomplete or duplicate eligibility case-runs')
            # Count a strict majority of *correctness* across fixed binary
            # eligibility decisions, not a vote over arbitrary field values.
            majority = stage_a.assign(hit=stage_a['correct'].fillna(False).astype(bool))
            hits = majority.groupby('case_id')['hit'].sum()
            for chapter in ('chapter1_eligibility', 'chapter2_organ_classification',
                            'chapter3_field_extraction', 'chapter4_margins', 'chapter5_lymph_nodes'):
                if not (out / chapter / 'multirun_consistency.csv').stat().st_size:
                    raise ValueError('missing repeated-run reduction')
            summary.update(unique_cases=int(stage_a['case_id'].nunique()),
                           case_runs=[len(rows[['case_id', 'run_id']].drop_duplicates()) for rows in stages],
                           majority_correct_eligibility=int((hits > len(run_ids) / 2).sum()),
                           run_count=len(run_ids))
        return summary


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
        from scripts.eval import cli
        if Path(cli.__file__).resolve() != root / 'scripts/eval/cli.py':
            raise ValueError('unexpected cascade CLI module')
        cohort = run_cohort(cli, root)
        check_cohort_results(cohort)
        check_cohort_results(run_cohort(cli, root))
        repeated = run_cohort(cli, root, repeated=True)
        check_multirun_results(repeated)
        print(json.dumps({'schema_version': 4, 'scope': 'fixed-synthetic-field-structured-and-repeated-cohort-scorer',
                          'consumer_revision': consumer, 'upstream_revision': REVISION,
                          'upstream_tree': TREE, 'source_sha256': digests,
                          'python': sys.version.split()[0], 'dependencies': versions,
                          'run': os.environ['GITHUB_RUN_ID'], 'attempt': os.environ['GITHUB_RUN_ATTEMPT'],
                          'outcomes': actual, 'structured_outcomes': structured, 'cohort': cohort,
                          'repeated_cohort': repeated,
                          'result': 'pass'}, sort_keys=True, allow_nan=False))
    except (ValueError, OSError, KeyError, ImportError, subprocess.SubprocessError):
        print('Pinned synthetic scorer qualification failed; no clinical result accepted.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
