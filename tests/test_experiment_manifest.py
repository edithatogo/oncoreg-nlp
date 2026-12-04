import copy
import hashlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts.experiment_manifest import freeze, load_json, validate_frozen, verify_checkout, write_frozen, verify_assets


def synthetic_inputs():
    return {
        'schema_version': 1,
        'scope': 'synthetic',
        'source_revision': '1' * 40,
        'freeze_id': 'fictional-pilot-v1',
        'seed': 23,
        'backend': 'deterministic',
        'model_manifest_sha256': None,
        'digests': {
            key: '2' * 64 for key in (
                'protocol', 'sources', 'rights', 'split', 'reference',
                'annotation_schema', 'preprocessing', 'extractor_config',
                'standards', 'mapping', 'terminology', 'rules', 'evaluator',
                'runtime_lock', 'runtime_environment',
            )
        },
    }


class ExperimentManifestTests(unittest.TestCase):
    def test_order_independent_identity_and_exact_binding(self):
        inputs = synthetic_inputs()
        frozen = freeze(inputs)
        reordered = dict(reversed(list(inputs.items())))
        reordered['digests'] = dict(reversed(list(inputs['digests'].items())))
        self.assertEqual(frozen, freeze(reordered))
        validate_frozen(frozen)
        for field in inputs['digests']:
            revised = copy.deepcopy(inputs)
            revised['digests'][field] = '3' * 64
            self.assertNotEqual(frozen['run_id'], freeze(revised)['run_id'])
        revised = copy.deepcopy(inputs)
        revised['seed'] += 1
        self.assertNotEqual(frozen['run_id'], freeze(revised)['run_id'])
        inputs['digests']['split'] = '4' * 64
        validate_frozen(frozen)  # no shared mutable input reference

    def test_invalid_or_unreviewed_inputs_fail_closed(self):
        for edit in (
            lambda x: x.update(scope='clinical'),
            lambda x: x.update(source_revision='main'),
            lambda x: x.update(source_revision='0' * 40),
            lambda x: x.update(schema_version=True),
            lambda x: x.update(seed=True),
            lambda x: x.update(seed=-1),
            lambda x: x.update(seed=1.5),
            lambda x: x.update(freeze_id='raw/report'),
            lambda x: x.update(attempt_timestamp='anything'),
            lambda x: x['digests'].pop('split'),
            lambda x: x['digests'].update(split='latest'),
            lambda x: x['digests'].update(split='0' * 64),
            lambda x: x['digests'].update(unreviewed='2' * 64),
        ):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                inputs = synthetic_inputs()
                edit(inputs)
                freeze(inputs)

    def test_backend_contract_and_tamper_detection(self):
        inputs = synthetic_inputs()
        inputs['backend'] = 'external-model'
        with self.assertRaises(ValueError):
            freeze(inputs)
        inputs['model_manifest_sha256'] = '3' * 64
        model = freeze(inputs)
        validate_frozen(model)
        self.assertNotEqual(model['run_id'], freeze(synthetic_inputs())['run_id'])
        model['inputs']['seed'] = 999
        with self.assertRaises(ValueError):
            validate_frozen(model)
        inputs['backend'] = 'deterministic'
        with self.assertRaises(ValueError):
            freeze(inputs)

    def test_json_duplicate_keys_and_nonfinite_values_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'input.json'
            for value in ('{"seed":1,"seed":2}', '{"seed":NaN}', '[]'):
                path.write_text(value)
                with self.assertRaises(ValueError):
                    load_json(path)

    def test_checkout_identity_rejects_dirty_or_stale_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(['git', '-C', directory, *args], stderr=subprocess.DEVNULL)
            git('init', '-q')
            (root / 'fictional.txt').write_text('fictional input')
            git('add', 'fictional.txt')
            git('-c', 'user.name=Synthetic test', '-c', 'user.email=synthetic@invalid',
                'commit', '-qm', 'Synthetic fixture')
            revision = git('rev-parse', 'HEAD').decode().strip()
            with patch('scripts.experiment_manifest.ROOT', root):
                verify_checkout(revision)
                with self.assertRaises(ValueError):
                    verify_checkout('1' * 40)
                (root / 'fictional.txt').write_text('changed fictional input')
                with self.assertRaises(ValueError):
                    verify_checkout(revision)
                git('restore', 'fictional.txt')
                (root / 'untracked.txt').write_text('untracked fixture')
                with self.assertRaises(ValueError):
                    verify_checkout(revision)

    def test_verify_complete_asset_bytes_and_detect_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = synthetic_inputs()
            for role in inputs['digests']:
                value = ('fictional-' + role).encode()
                (root / (role + '.json')).write_bytes(value)
                inputs['digests'][role] = hashlib.sha256(value).hexdigest()
            frozen = freeze(inputs)
            verify_assets(frozen, root)
            (root / 'rules.json').write_bytes(b'changed fictional rules')
            with self.assertRaises(ValueError):
                verify_assets(frozen, root)
            (root / 'rules.json').unlink()
            with self.assertRaises(ValueError):
                verify_assets(frozen, root)

    def test_asset_bundle_rejects_extra_files_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'bundle'
            root.mkdir()
            inputs = synthetic_inputs()
            raw = b'fictional fixture'
            for role in inputs['digests']:
                (root / (role + '.json')).write_bytes(raw)
                inputs['digests'][role] = hashlib.sha256(raw).hexdigest()
            frozen = freeze(inputs)
            extra = root / 'extra.json'
            extra.write_bytes(raw)
            with self.assertRaises(ValueError):
                verify_assets(frozen, root)
            extra.unlink()
            external = Path(directory) / 'external.json'
            external.write_bytes(raw)
            (root / 'split.json').unlink()
            (root / 'split.json').symlink_to(external)
            with self.assertRaises(ValueError):
                verify_assets(frozen, root)

    def test_external_model_bundle_is_required_and_hash_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = synthetic_inputs()
            raw = b'fictional fixture'
            digest = hashlib.sha256(raw).hexdigest()
            for role in inputs['digests']:
                (root / (role + '.json')).write_bytes(raw)
                inputs['digests'][role] = digest
            inputs.update(backend='external-model', model_manifest_sha256=digest)
            frozen = freeze(inputs)
            with self.assertRaises(ValueError):
                verify_assets(frozen, root)
            (root / 'model_manifest.json').write_bytes(raw)
            verify_assets(frozen, root)
            with self.assertRaises(ValueError):
                verify_assets(freeze(synthetic_inputs()), root)

    def test_create_only_and_source_tree_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / 'source'
            repo.mkdir()
            path = root / 'frozen.json'
            frozen = freeze(synthetic_inputs())
            write_frozen(path, frozen, repo)
            self.assertEqual(load_json(path), frozen)
            with self.assertRaises(FileExistsError):
                write_frozen(path, frozen, repo)
            with self.assertRaises(ValueError):
                write_frozen(repo / 'frozen.json', frozen, repo)
            alias = root / 'alias'
            alias.symlink_to(repo, target_is_directory=True)
            with self.assertRaises(ValueError):
                write_frozen(alias / 'frozen.json', frozen, repo)
            broken = copy.deepcopy(frozen)
            broken['run_id'] = 'sha256:' + '9' * 64
            with self.assertRaises(ValueError):
                write_frozen(root / 'bad.json', broken, repo)
            self.assertFalse((root / 'bad.json').exists())


if __name__ == '__main__':
    unittest.main()
