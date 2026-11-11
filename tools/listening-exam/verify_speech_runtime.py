"""Verify the pinned, offline Mandarin runtime before its first recording."""
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verify():
    manifest = json.loads((HERE / 'speech-runtime.json').read_text())
    if sys.version.split()[0] != manifest['python']:
        raise ValueError(f"Use Python {manifest['python']}")
    for entry in (HERE / 'speech-requirements.txt').read_text().splitlines():
        package, expected = entry.split('==')
        if version(package) != expected:
            raise ValueError(f'Incorrect installed version for {package}')
    for name, expected in manifest['files'].items():
        file = HERE / '.runtime/model' / name
        with file.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
                raise ValueError(f'Model file hash differs: {name}')


if __name__ == '__main__':
    verify()
    print('Verified Python, installed package versions and four Kokoro files.')
