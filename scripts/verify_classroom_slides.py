#!/usr/bin/env python3
"""Verify one registered classroom draft, then optionally sync its preview.

This orchestrates existing copy-approval, page-contract, browser and sync checks;
it never approves content or promotes a draft to authority/release.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(command, cwd=ROOT):
    print('+ ' + ' '.join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deck-id', required=True)
    parser.add_argument('--sync', action='store_true', help='Refresh generated workspace previews after verification')
    args = parser.parse_args()
    registry = json.loads((ROOT / 'course/open-slide-workspace.json').read_text())
    deck = next((d for d in registry['html_decks'] if d['id'] == args.deck_id), None)
    if deck is None:
        parser.error('Unknown registered deck id')
    # The existing checker binds the historical baseline or verifies the profiled
    # source, registered lesson, contract, saved browser evidence and fresh rendering.
    command = [sys.executable, ROOT / 'scripts/sync_open_slide_workspace.py', '--deck-id', args.deck_id]
    if not args.sync:
        command.append('--check-only')
    run(command)
    print('PASS: current draft copy, identity, browser evidence and requested preview checks; no approval/release promotion')


if __name__ == '__main__':
    try:
        main()
    except (subprocess.CalledProcessError, ValueError, OSError, KeyError) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        raise SystemExit(1)
