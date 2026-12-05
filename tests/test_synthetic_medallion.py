"""Synthetic admission and immutable bronze controls."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.synthetic_medallion import FIXTURE, FIXTURE_SHA256, stage_bronze


class BronzeTests(unittest.TestCase):
    def test_verified_duplicate_is_idempotent_and_corruption_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            asset = stage_bronze(root, FIXTURE, FIXTURE_SHA256)
            self.assertEqual(asset.read_bytes(), FIXTURE)
            self.assertEqual(asset.name, hashlib.sha256(FIXTURE).hexdigest())
            self.assertEqual(stage_bronze(root, FIXTURE, FIXTURE_SHA256), asset)
            asset.write_bytes(b'corrupted fictional asset')
            with self.assertRaises(ValueError):
                stage_bronze(root, FIXTURE, FIXTURE_SHA256)

    def test_only_exact_authored_fixture_admitted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            changed = FIXTURE + b'\n'
            for raw, digest in ((changed, FIXTURE_SHA256),
                                (changed, hashlib.sha256(changed).hexdigest()),
                                (FIXTURE, '0' * 64)):
                with self.assertRaises(ValueError):
                    stage_bronze(root, raw, digest)
            self.assertEqual(list(root.iterdir()), [])

    def test_symlink_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / 'fictional-target'
            target.write_bytes(FIXTURE)
            (root / FIXTURE_SHA256).symlink_to(target)
            with self.assertRaises(ValueError):
                stage_bronze(root, FIXTURE, FIXTURE_SHA256)
