"""Recalculate published aggregate facts only, never patient-level results."""

from fractions import Fraction
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError('expected a nonnegative integer')
    return value


def ratio_bp(numerator, denominator):
    if not 0 <= count(numerator) <= count(denominator) or denominator == 0:
        raise ValueError('invalid ratio')
    return round(Fraction(numerator * 10000, denominator))


def audit(data):
    if data['scope'] != 'published_aggregate_arithmetic_only':
        raise ValueError('unsupported audit scope')
    internal = data['internal']
    n = count(internal['reports'])
    tp, fn, fp, tn = (count(internal['confusion'][k]) for k in ('tp', 'fn', 'fp', 'tn'))
    if tp + fn + fp + tn != n:
        raise ValueError('report denominator mismatch')
    majority = {
        'accuracy': ratio_bp(tp + tn, n),
        'sensitivity': ratio_bp(tp, tp + fn),
        'specificity': ratio_bp(tn, tn + fp),
    }
    if majority != internal['reported_majority_bp']:
        raise ValueError('report-level aggregate mismatch')
    total = count(internal['pooled_total'])
    if total != n * count(internal['runs']):
        raise ValueError('case-run denominator mismatch')
    pooled = ratio_bp(internal['pooled_correct'], total)
    if pooled != internal['reported_pooled_bp']:
        raise ValueError('pooled aggregate mismatch')
    organs = internal['organs']
    if len(organs) != 10 or len({row['organ'] for row in organs}) != len(organs):
        raise ValueError('invalid organ inventory')
    scores = [count(row['accuracy_bp']) for row in organs]
    fields = sum(count(row['fields']) for row in organs)
    if any(score > 10000 for score in scores) or fields != 192:
        raise ValueError('invalid published organ scope')
    macro = round(Fraction(sum(scores), len(scores)))
    if macro != internal['reported_macro_bp']:
        raise ValueError('rounded macro aggregate mismatch')
    if data['external']['status'] != 'reported_only':
        raise ValueError('external estimates are not independently reproduced')
    return {
        'scope': 'published_aggregate_arithmetic_only',
        'report_majority': {'denominator': n, **{k + '_bp': v for k, v in majority.items()}},
        'pooled_case_runs': {'denominator': total, 'accuracy_bp': pooled},
        'internal_organ_macro': {'organ_count': len(organs), 'field_count': fields, 'accuracy_bp': macro},
        'external_status': 'reported_only',
    }


if __name__ == '__main__':
    print(json.dumps(audit(json.loads((ROOT / 'research/digital-registrar-aggregates.json').read_text())), indent=2))
