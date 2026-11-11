#!/usr/bin/env python3
"""Render and safely save a registered classroom HTML deck for the editor."""
import hashlib
import html as html_module
import base64
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.parse import unquote

from open_slide_html_edit import Elements, apply_edit
from sync_open_slide_workspace import adapt_html, embed_images

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'course/open-slide-workspace.json'
RECOVERY = ROOT / 'classroom-tools/openslide-mac/html-decks.json'


def registry_path():
    override = os.environ.get('VINH_EDITOR_TEST_REGISTRY')
    if override:
        candidate = Path(override).resolve(strict=True)
        if not candidate.is_relative_to((ROOT / '.agent/runs').resolve()):
            raise ValueError('Unsafe test registry')
        return candidate
    return REGISTRY if REGISTRY.is_file() else RECOVERY


def resolve_source(deck_id):
    if not isinstance(deck_id, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', deck_id):
        raise ValueError('Invalid deck identifier')
    registry = registry_path()
    entries = json.loads(registry.read_text())['html_decks']
    matches = [entry for entry in entries if entry.get('id') == deck_id]
    if len(matches) != 1:
        raise ValueError('Deck is not uniquely registered')
    candidate = ROOT / matches[0]['source']
    resolved = candidate.resolve(strict=True)
    allowed = resolved.is_relative_to((ROOT / 'lessons').resolve())
    if os.environ.get('VINH_EDITOR_TEST_REGISTRY'):
        allowed = allowed or resolved.is_relative_to((ROOT / '.agent/runs').resolve())
    if not allowed or not resolved.is_file() or resolved.suffix != '.html':
        raise ValueError('Unsafe deck source')
    return resolved


def tag_page(html, page):
    parser = Elements(html)
    parser.feed(html)
    if type(page) is not int or page < 0 or page >= len(parser.pages):
        raise ValueError('Invalid page')
    additions = []
    def visit(node, path):
        if node['tag'] not in {'script', 'style'}:
            end = node['start_end']
            pos = end - 2 if html[end - 2:end] == '/>' else end - 1
            source_style = html_module.escape(node['attrs'].get('style') or '', quote=True)
            additions.append((pos, f' data-vinh-edit-path="{",".join(map(str, path))}" data-vinh-source-style="{source_style}"'))
        for index, child in enumerate(node['children']):
            visit(child, path + [index])
    visit(parser.pages[page], [])
    for offset, value in sorted(additions, reverse=True):
        html = html[:offset] + value + html[offset:]
    return html


def embed_stylesheet_assets(document, source):
    """Keep relative CSS images and fonts available at the editor URL."""
    pattern = re.compile(r'url\(\s*([\'"]?)([^\'"\)]+)\1\s*\)', re.I)
    def embed_style(match):
        def embed_url(url_match):
            name = url_match.group(2).strip()
            if name.startswith(('data:', 'http:', 'https:', '#')):
                return url_match.group(0)
            asset = (source.parent / unquote(name.split('?', 1)[0])).resolve(strict=True)
            if not asset.is_relative_to(source.parent.resolve()) or not asset.is_file():
                raise ValueError('Unsafe CSS asset')
            mime = mimetypes.guess_type(asset.name)[0] or 'application/octet-stream'
            data = base64.b64encode(asset.read_bytes()).decode('ascii')
            return f'url("data:{mime};base64,{data}")'
        return pattern.sub(embed_url, match.group(0))
    return re.sub(r'<style\b[^>]*>.*?</style\s*>', embed_style, document, flags=re.I | re.S)


def main(request):
    source = resolve_source(request.get('deck'))
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    page = request.get('page')
    if request.get('action') == 'render':
        rendered = tag_page(adapt_html(embed_stylesheet_assets(embed_images(source, page), source)), page)
        return {'html': rendered, 'sha256': digest}
    if request.get('action') != 'save' or request.get('sha256') != digest:
        raise ValueError('Source changed; reload the page before saving')
    updated = apply_edit(data.decode('utf-8'), page, request.get('path'), request.get('operation', {})).encode('utf-8')
    if updated == data:
        return {'sha256': digest, 'changed': False}
    runs = (ROOT / '.agent/runs').resolve(strict=True)
    if not runs.is_relative_to(ROOT.resolve()):
        raise ValueError('Unsafe run directory')
    backup_dir = runs / 'openslide-editor-history' / request['deck']
    if not backup_dir.resolve().is_relative_to(runs):
        raise ValueError('Unsafe backup path')
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f'{time.time_ns()}-{digest}.html'
    with backup.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    fd, temp = tempfile.mkstemp(prefix='.openslide-edit-', dir=source.parent)
    try:
        os.fchmod(fd, source.stat().st_mode & 0o777)
        with os.fdopen(fd, 'wb') as f:
            f.write(updated)
            f.flush()
            os.fsync(f.fileno())
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError('Source changed while saving; retry after reload')
        os.replace(temp, source)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return {'sha256': hashlib.sha256(updated).hexdigest(), 'changed': True, 'backup': str(backup.relative_to(ROOT))}


if __name__ == '__main__':
    try:
        print(json.dumps(main(json.load(sys.stdin)), ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({'error': str(error)}, ensure_ascii=False))
        sys.exit(1)
