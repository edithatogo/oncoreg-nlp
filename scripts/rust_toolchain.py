"""Read one exact Rust pin for native installation, checks and synthetic replay."""
import argparse
from pathlib import Path
import re
import subprocess
import tomllib

LOCK = Path(__file__).resolve().parents[1] / 'rust-toolchain.toml'


def validate_release(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', value):
        raise ValueError('expected an exact Rust release')
    return value


def exact_release():
    with LOCK.open('rb') as stream:
        return validate_release(tomllib.load(stream)['toolchain']['channel'])


def require_compiler(version):
    if not version.startswith(f'rustc {exact_release()} '):
        raise ValueError('unexpected Rust compiler')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    if parser.parse_args().check:
        require_compiler(subprocess.check_output(['rustc', '--version'], text=True, timeout=15))
    else:
        print(f'release={exact_release()}')
