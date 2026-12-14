"""Fixed-fixture medallion smoke. Not an admission pathway for clinical sources."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ('fictional-synoptic/v1\r\nComment: café\r\nSite: breast\r\nLaterality: left\r\n'
           'Laterality: right\r\nBehaviour: invasive\r\nSize mm: unknown\r\n').encode('utf-8')
FIXTURE_SHA256 = '8dc60218faf5c4557df6bf72800592c11905cf796b0bfa08ec1c01357a4cfe8f'
PROFILE = 'fictional-synoptic/v1'
SCOPED_RULE = 'fictional-synoptic/v2/scoped-behaviour-candidate'


def verified_bytes(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('bronze asset must be regular')
            raw = stream.read(len(FIXTURE) + 1)
    except OSError:
        raise ValueError('unsafe bronze asset') from None
    if raw != FIXTURE or hashlib.sha256(raw).hexdigest() != FIXTURE_SHA256:
        raise ValueError('bronze asset integrity failure')
    return raw


def stage_bronze(root, raw, expected_sha256):
    # Admission is deliberately limited to the one exact reviewed synthetic asset.
    if raw != FIXTURE or expected_sha256 != FIXTURE_SHA256 or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('unadmitted synthetic asset')
    root = Path(root)
    if root.is_symlink() or not root.is_dir() or root.resolve().is_relative_to(ROOT):
        raise ValueError('invalid private storage root')
    if stat.S_IMODE(root.stat().st_mode) & 0o077:
        raise ValueError('bronze directory must be private')
    target = root / expected_sha256
    with tempfile.NamedTemporaryFile(dir=root, prefix='.staging-', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
            try:
                # Publish atomically without replacing an existing asset.
                os.link(temporary, target)
            except FileExistsError:
                pass
            verified_bytes(target)
        finally:
            temporary.unlink()
    return target


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def run_pipeline(binary, root):
    root.mkdir(mode=0o700)
    bronze = root / 'bronze'
    bronze.mkdir(mode=0o700)
    asset = stage_bronze(bronze, FIXTURE, FIXTURE_SHA256)
    raw = verified_bytes(asset)
    output = subprocess.run([str(binary)], input=raw, capture_output=True, check=True, timeout=10).stdout
    report = json.loads(output)
    # Independently authored oracle: verify complete structured output and byte spans.
    expected = [
        ('site', 'observed', 'breast', b'Site: breast'),
        ('laterality', 'observed', 'left', b'Laterality: left'),
        ('laterality', 'observed', 'right', b'Laterality: right'),
        ('behaviour', 'observed', 'invasive', b'Behaviour: invasive'),
        ('size_mm', 'unknown', None, b'Size mm: unknown'),
    ]
    observed = [{'field': field, 'state': state, 'value': value,
                 'start': raw.index(line), 'end': raw.index(line) + len(line)}
                for field, state, value, line in expected]
    fields = [
        {'field': 'site', 'state': 'observed', 'value': 'breast', 'evidence': [0]},
        {'field': 'laterality', 'state': 'conflict', 'value': None, 'evidence': [1, 2]},
        {'field': 'behaviour', 'state': 'observed', 'value': 'invasive', 'evidence': [3]},
        {'field': 'size_mm', 'state': 'unknown', 'value': None, 'evidence': [4]},
    ]
    oracle = {'schema_version': 1, 'profile': PROFILE, 'observations': observed, 'fields': fields,
              'rule': PROFILE + '/behaviour-candidate', 'disposition': 'candidate'}
    if canonical(report) != canonical(oracle):
        raise ValueError('synthetic medallion result differs from oracle')
    # The trusted caller binds identity only after exact-byte/hash admission above.
    # Rust checks binding equality and parser replay, not SHA-256 or admission.
    scope = {'subject_id': 'fictional-subject-1', 'specimen_id': 'fictional-specimen-1',
             'document_id': 'fictional-document-1', 'document_revision': '1',
             'profile_edition': PROFILE, 'observed_at': 0, 'source_sha256': FIXTURE_SHA256}
    scoped_output = subprocess.run(
        [str(binary), '--scoped-v2', *(str(scope[key]) for key in
         ('subject_id', 'specimen_id', 'document_id', 'document_revision',
          'profile_edition', 'observed_at', 'source_sha256'))],
        input=raw, capture_output=True, check=True, timeout=10).stdout
    scoped_report = json.loads(scoped_output)
    scoped_oracle = {'schema_version': 2, 'profile': PROFILE, 'scope': scope,
                     'scope_binding': 'caller_supplied', 'observations': observed, 'fields': fields,
                     'rule': SCOPED_RULE, 'disposition': 'abstain',
                     'reasons': [{'code': 'conflicting_field', 'field': 'laterality'}],
                     'checked_evidence': [0, 1, 2, 3, 4]}
    if canonical(scoped_report) != canonical(scoped_oracle):
        raise ValueError('scoped synthetic result differs from oracle')
    source = {'schema_version': 1, 'sha256': FIXTURE_SHA256, 'bytes': len(raw),
              'source': 'authored-fictional-fixture', 'scope': 'synthetic', 'format': 'text/plain'}
    silver = {'schema_version': 1, 'source_sha256': FIXTURE_SHA256,
              'profile': PROFILE, 'coordinate_space': 'utf8-byte-half-open', 'observations': observed}
    gold = {'schema_version': 1, 'source_sha256': FIXTURE_SHA256, 'profile': PROFILE,
            'silver_sha256': hashlib.sha256((canonical(silver) + '\n').encode()).hexdigest(),
            'fields': fields, 'rule': oracle['rule'], 'disposition': oracle['disposition'],
            'rule_evidence': [3], 'scope': 'fictional_candidate_not_registry_notification'}
    scoped_gold = {'schema_version': 2, 'source_sha256': FIXTURE_SHA256, 'profile': PROFILE,
                   'silver_sha256': gold['silver_sha256'], 'scope': scope,
                   'fields': fields, 'rule': SCOPED_RULE, 'disposition': 'abstain',
                   'reasons': scoped_oracle['reasons'], 'checked_evidence': [0, 1, 2, 3, 4],
                   'purpose': 'fictional_candidate_not_registry_notification'}
    digests = {}
    for name, obj in [('bronze.jsonl', source), ('silver.jsonl', silver), ('gold.jsonl', gold),
                      ('gold-scoped-v2.jsonl', scoped_gold)]:
        content = (canonical(obj) + '\n').encode()
        with (root / name).open('xb') as stream:
            stream.write(content)
        digests[name] = hashlib.sha256(content).hexdigest()
    return digests


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError('expected native executable')
        binary = Path(sys.argv[1]).resolve(strict=True)
        with tempfile.TemporaryDirectory(prefix='oncoreg-fictional-') as directory:
            root = Path(directory)
            first = run_pipeline(binary, root / 'first')
            second = run_pipeline(binary, root / 'second')
            if first != second:
                raise ValueError('non-deterministic replay')
        print('synthetic medallion: byte identity, evidence, scoped refusal and replay verified')
        return 0
    except (ValueError, OSError, subprocess.SubprocessError):
        print('synthetic medallion qualification failed', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
