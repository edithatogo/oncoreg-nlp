"""Keep the synthetic and coverage builds on the same exact Rust release."""
import tomllib
import unittest
from pathlib import Path

from scripts.rust_toolchain import exact_release, require_compiler, validate_release

ROOT = Path(__file__).resolve().parents[1]


class ToolchainTests(unittest.TestCase):
    def test_workflows_share_the_checked_in_toolchain(self):
        declared = tomllib.loads((ROOT / 'rust-toolchain.toml').read_text())['toolchain']['channel']
        self.assertEqual(exact_release(), declared)
        require_compiler(f'rustc {declared} (synthetic)')
        workflow = (ROOT / '.github/workflows/native-research-smoke.yml').read_text()
        self.assertEqual(workflow.count('toolchain: ${{ steps.rust.outputs.release }}'), 2)
        self.assertEqual(workflow.count('python3 -m scripts.rust_toolchain >>'), 2)
        self.assertEqual(workflow.count('python3 -m scripts.rust_toolchain --check'), 2)
        self.assertNotIn('rustc --version | cut', workflow)

    def test_wrong_compiler_or_release_is_rejected(self):
        for version in ('rustc 0.0.0 (test)', 'rustc ' + exact_release() + '0 (test)',
                        'rustc ' + exact_release() + '-nightly (test)',
                        'cargo ' + exact_release() + ' (test)', 'rustc'):
            with self.subTest(version=version), self.assertRaises(ValueError):
                require_compiler(version)

    def test_no_floating_toolchains_or_output_injection(self):
        for bad in ('stable', 'nightly', '1.90', '1.90.1\nrelease=stable',
                    '1.90.1 ', '1.90.1-beta', True, None):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                validate_release(bad)
