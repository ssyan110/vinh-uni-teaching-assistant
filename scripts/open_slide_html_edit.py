#!/usr/bin/env python3
"""Apply a single, conflict-checked visual edit to a classroom HTML source."""
import html
import re
from html.parser import HTMLParser


VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}


class Elements(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0]
        for match in re.finditer('\n', source):
            self.lines.append(match.end())
        self.stack = []
        self.pages = []

    def source_offset(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.source_offset()
        raw = self.get_starttag_text()
        parent = self.stack[-1] if self.stack else None
        node = {'tag': tag, 'attrs': dict(attrs), 'start': start, 'start_end': start + len(raw), 'children': [], 'end_start': None, 'text': '', 'text_nodes': []}
        if parent is not None:
            parent['children'].append(node)
        if 'os-page' in (node['attrs'].get('class') or '').split():
            self.pages.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1]['tag'] == tag:
            self.stack.pop()['end_start'] = self.source_offset()

    def add_text(self, data, raw_length):
        for node in self.stack:
            node['text'] += data
        if self.stack:
            entries = self.stack[-1]['text_nodes']
            start = self.source_offset()
            if entries and entries[-1]['end'] == start:
                entries[-1]['end'] = start + raw_length
                entries[-1]['value'] += data
            else:
                entries.append({'start': start, 'end': start + raw_length, 'value': data})

    def handle_data(self, data):
        self.add_text(data, len(data))

    def handle_entityref(self, name):
        raw = '&' + name
        if self.source[self.source_offset() + len(raw):].startswith(';'):
            raw += ';'
        self.add_text(html.unescape(raw), len(raw))

    def handle_charref(self, name):
        raw = '&#' + name
        if self.source[self.source_offset() + len(raw):].startswith(';'):
            raw += ';'
        self.add_text(html.unescape(raw), len(raw))


def apply_edit(source, page, path, operation):
    parser = Elements(source)
    parser.feed(source)
    if type(page) is not int or page < 0 or page >= len(parser.pages) or not isinstance(path, list):
        raise ValueError('Invalid page or element path')
    node = parser.pages[page]
    for index in path:
        if type(index) is not int or index < 0 or index >= len(node['children']):
            raise ValueError('Element path is stale')
        node = node['children'][index]
    if node['tag'] != operation.get('tag'):
        raise ValueError('Element no longer matches')
    start, end = node['start'], node['start_end']
    opening = source[start:end]
    if operation.get('kind') == 'text-run':
        index = operation.get('textIndex')
        if type(index) is not int or index < 0 or index >= len(node['text_nodes']):
            raise ValueError('Text position is stale')
        run = node['text_nodes'][index]
        if run['value'] != operation.get('previous'):
            raise ValueError('Text changed elsewhere; reload before editing')
        value = operation.get('value')
        if not isinstance(value, str) or len(value) > 10000:
            raise ValueError('Invalid text')
        return source[:run['start']] + html.escape(value, quote=False) + source[run['end']:]
    if operation.get('kind') == 'text':
        if node['children'] or node['end_start'] is None:
            raise ValueError('Select a text element without nested elements')
        previous = html.unescape(source[end:node['end_start']])
        if previous != operation.get('previous'):
            raise ValueError('Text changed elsewhere; reload before editing')
        value = operation.get('value')
        if not isinstance(value, str) or len(value) > 10000:
            raise ValueError('Invalid text')
        return source[:end] + html.escape(value, quote=False) + source[node['end_start']:]
    if operation.get('kind') == 'move':
        x, y = operation.get('x'), operation.get('y')
        if type(x) not in (int, float) or type(y) not in (int, float) or not (-5000 <= x <= 5000 and -5000 <= y <= 5000):
            raise ValueError('Invalid position')
        style = node['attrs'].get('style', '')
        if node['text'] != operation.get('previousText') or (node['attrs'].get('alt') or '') != operation.get('previousAlt', ''):
            raise ValueError('Element content changed; reload before editing')
        if style != operation.get('previousStyle', ''):
            raise ValueError('Style changed elsewhere; reload before editing')
        style = re.sub(r'(?:^|;)\s*translate\s*:[^;]*', '', style, flags=re.I).strip(' ;')
        style = (style + '; ' if style else '') + f'translate: {x}px {y}px'
        encoded = html.escape(style, quote=True)
        pattern = r'\s+style\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+)'
        if re.search(pattern, opening, flags=re.I):
            opening = re.sub(pattern, lambda _: f' style="{encoded}"', opening, count=1, flags=re.I)
        else:
            opening = re.sub(r'\s*(/?>)$', lambda m: f' style="{encoded}"{m.group(1)}', opening)
        return source[:start] + opening + source[end:]
    raise ValueError('Unsupported edit')
