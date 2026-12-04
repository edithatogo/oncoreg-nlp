"""Synthetic-only control-plane manifest. Not data admission or a scientific result."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
DIGEST_KEYS = frozenset({
    'protocol', 'sources', 'rights', 'split', 'reference', 'annotation_schema',
    'preprocessing', 'extractor_config', 'standards', 'mapping', 'terminology',
    'rules', 'evaluator', 'runtime_lock', 'runtime_environment',
})
INPUT_KEYS = frozenset({
    'schema_version', 'scope', 'source_revision', 'freeze_id', 'seed',
    'backend', 'model_manifest_sha256', 'digests',
})
MAX_JSON_BYTES = 65536


def exact_digest(value, length):
    return (type(value) is str and re.fullmatch(f'[0-9a-f]{{{length}}}', value)
            is not None and value != '0' * length)


def canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('ascii')


def validate_inputs(inputs):
    if type(inputs) is not dict or set(inputs) != INPUT_KEYS:
        raise ValueError('invalid input manifest keys')
    if type(inputs['schema_version']) is not int or inputs['schema_version'] != 1:
        raise ValueError('unsupported schema version')
    if inputs['scope'] != 'synthetic':
        raise ValueError('only synthetic scope is supported')
    if not exact_digest(inputs['source_revision'], 40):
        raise ValueError('invalid source commit')
    label = inputs['freeze_id']
    if type(label) is not str or not re.fullmatch('[a-z0-9][a-z0-9-]{0,79}', label):
        raise ValueError('invalid freeze label')
    if type(inputs['seed']) is not int or not 0 <= inputs['seed'] <= 2**32 - 1:
        raise ValueError('invalid seed')
    digests = inputs['digests']
    if type(digests) is not dict or set(digests) != DIGEST_KEYS:
        raise ValueError('incomplete or unexpected digest roles')
    if not all(exact_digest(value, 64) for value in digests.values()):
        raise ValueError('invalid input digest')
    backend, model = inputs['backend'], inputs['model_manifest_sha256']
    if backend == 'deterministic' and model is None:
        return
    if backend == 'external-model' and exact_digest(model, 64):
        return
    raise ValueError('invalid backend or model binding')


def freeze(inputs):
    validate_inputs(inputs)
    encoded = canonical_bytes(inputs)
    return {
        'schema_version': 1,
        'run_id': 'sha256:' + hashlib.sha256(encoded).hexdigest(),
        'inputs': json.loads(encoded),
    }


def validate_frozen(frozen):
    if (type(frozen) is not dict or set(frozen) != {'schema_version', 'run_id', 'inputs'}
            or type(frozen['schema_version']) is not int or frozen['schema_version'] != 1):
        raise ValueError('invalid frozen manifest envelope')
    if frozen != freeze(frozen['inputs']):
        raise ValueError('frozen manifest identity mismatch')


def verify_assets(frozen, directory):
    """Verify fixed-name synthetic role manifests, not clinical inputs or admission."""
    validate_frozen(frozen)
    inputs = frozen['inputs']
    expected = {role + '.json': digest for role, digest in inputs['digests'].items()}
    if inputs['backend'] == 'external-model':
        expected['model_manifest.json'] = inputs['model_manifest_sha256']
    # This qualification path is for the Linux hosted runner, with no symlink
    # traversal at the bundle/leaf boundary and no variable paths from input.
    # Use only a private, stable bundle; this is not a concurrent-writer sandbox.
    limit = 4 * 1024 * 1024
    try:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if set(os.listdir(fd)) != set(expected):
                raise ValueError('incomplete or unexpected asset inventory')
            for name, digest in sorted(expected.items()):
                leaf = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                with os.fdopen(leaf, 'rb') as stream:
                    before = os.fstat(stream.fileno())
                    if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
                        raise ValueError('invalid or oversized role manifest')
                    content = stream.read(limit + 1)
                    after = os.fstat(stream.fileno())
                    if (len(content) > limit or len(content) != before.st_size
                            or (before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                            != (after.st_size, after.st_mtime_ns, after.st_ctime_ns)
                            or hashlib.sha256(content).hexdigest() != digest):
                        raise ValueError('asset identity mismatch')
            if set(os.listdir(fd)) != set(expected):
                raise ValueError('asset inventory changed')
        finally:
            os.close(fd)
    except OSError:
        raise ValueError('unavailable or unsafe asset bundle') from None


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def reject_constant(_value):
    raise ValueError('nonfinite JSON value')


def load_json(path):
    with Path(path).open('rb') as stream:
        data = stream.read(MAX_JSON_BYTES + 1)
    if len(data) > MAX_JSON_BYTES:
        raise ValueError('manifest exceeds size limit')
    obj = json.loads(data.decode('utf-8'), object_pairs_hook=unique_object,
                     parse_constant=reject_constant)
    if type(obj) is not dict:
        raise ValueError('manifest must be an object')
    return obj


def write_frozen(path, frozen, repo_root=ROOT):
    validate_frozen(frozen)
    path = Path(path)
    destination = path.parent.resolve(strict=True) / path.name
    if destination.is_relative_to(Path(repo_root).resolve()):
        raise ValueError('manifest destination must be outside source tree')
    # Exclusive creation refuses existing files and symlinks. Never replace a freeze.
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(canonical_bytes(frozen) + b'\n')
        stream.flush()
        os.fsync(stream.fileno())


def verify_checkout(revision):
    head = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                                   stderr=subprocess.DEVNULL).decode('ascii').strip()
    status = subprocess.check_output(['git', '-C', str(ROOT), 'status', '--porcelain',
                                      '--untracked-files=normal'], stderr=subprocess.DEVNULL)
    if head != revision or status:
        raise ValueError('checkout differs from frozen source or is dirty')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('freeze')
    create.add_argument('inputs', type=Path)
    create.add_argument('output', type=Path)
    check = commands.add_parser('verify')
    check.add_argument('manifest', type=Path)
    check.add_argument('--assets', type=Path, help='Verify fixed-name synthetic role manifests')
    args = parser.parse_args()
    try:
        if args.command == 'freeze':
            frozen = freeze(load_json(args.inputs))
            verify_checkout(frozen['inputs']['source_revision'])
            write_frozen(args.output, frozen)
        else:
            frozen = load_json(args.manifest)
            validate_frozen(frozen)
            if args.assets is not None:
                verify_assets(frozen, args.assets)
    except (ValueError, TypeError, OSError, RecursionError, subprocess.CalledProcessError):
        print('Synthetic manifest validation failed; no qualification asserted.', file=sys.stderr)
        return 1
    if args.command == 'verify' and args.assets is not None:
        print('Synthetic role manifest bytes verified; no source admission or execution asserted.')
    else:
        print('Synthetic manifest identity verified; source admission and execution remain separate.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
