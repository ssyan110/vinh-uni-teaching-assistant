#!/usr/bin/env python3
"""Convert static .os-page HTML into explicit, source-editable React JSX.

This is a conservative prototype: unsupported dynamic HTML, remote assets and
CSS URLs fail closed. It does not interpret or execute the original scripts.
"""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

import tinycss2
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[1]
RUNS = (ROOT / '.agent/runs').resolve()
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
ATTR = {'class': 'className', 'for': 'htmlFor', 'viewbox': 'viewBox', 'stroke-width': 'strokeWidth', 'stroke-linecap': 'strokeLinecap', 'stroke-linejoin': 'strokeLinejoin', 'font-family': 'fontFamily', 'font-size': 'fontSize', 'text-anchor': 'textAnchor', 'tabindex': 'tabIndex'}
INLINE_TEXT = {'b', 'code', 'del', 'em', 'i', 'ins', 'mark', 's', 'small', 'span', 'strong', 'sub', 'sup', 'u'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inside(path, root):
    path = path.resolve()
    if path == root or not path.is_relative_to(root):
        raise ValueError(f'Path escapes allowed root: {path}')
    return path


def css_style(value):
    result = {}
    for declaration in tinycss2.parse_declaration_list(value, skip_whitespace=True, skip_comments=True):
        if declaration.type != 'declaration' or declaration.important:
            raise ValueError(f'Unsupported inline CSS: {value}')
        key = declaration.name
        if not key.startswith('--'):
            key = re.sub(r'-([a-z])', lambda match: match.group(1).upper(), key)
            if key.startswith('webkit'):
                key = 'W' + key[1:]
        result[key] = tinycss2.serialize(declaration.value).strip()
    return result


def scoped_css(css, namespace):
    """Scope selectors and keyframes; reject at-rules we cannot safely scope."""
    keyframes = {}
    rules = tinycss2.parse_stylesheet(css, skip_whitespace=True, skip_comments=True)
    for rule in rules:
        if rule.type == 'at-rule' and rule.lower_at_keyword in {'keyframes', '-webkit-keyframes'}:
            name = tinycss2.serialize(rule.prelude).strip()
            if not re.fullmatch(r'[A-Za-z_][\w-]*', name):
                raise ValueError(f'Unsupported animation name: {name}')
            keyframes[name] = f'{namespace}-{name}'

    def rename(value):
        for old, new in keyframes.items():
            value = re.sub(r'(?<![\w-])' + re.escape(old) + r'(?![\w-])', new, value)
        return value

    def convert(items):
        out = []
        for rule in items:
            if rule.type == 'qualified-rule':
                groups, current = [], []
                for token in rule.prelude:
                    if token.type == 'literal' and token.value == ',':
                        groups.append(current); current = []
                    else:
                        current.append(token)
                groups.append(current)
                selectors = []
                for group in groups:
                    selector = tinycss2.serialize(group).strip()
                    if not selector:
                        raise ValueError('Empty selector')
                    if re.search(r'(^|[\s>+~])(?:html|body|:root)(?=$|[\s>+~.#[:])', selector):
                        if selector not in {'html', 'body', ':root'}:
                            raise ValueError(f'Unsupported document selector: {selector}')
                        selectors.append('.native-scope')
                    elif selector == '*':
                        selectors.extend(['.native-scope', '.native-scope *'])
                    else:
                        selectors.append('.native-scope ' + selector)
                out.append(', '.join(selectors) + '{' + rename(tinycss2.serialize(rule.content)) + '}')
            elif rule.type == 'at-rule' and rule.lower_at_keyword == 'media' and rule.content is not None:
                nested = tinycss2.parse_rule_list(rule.content, skip_whitespace=True, skip_comments=True)
                out.append('@media ' + tinycss2.serialize(rule.prelude).strip() + '{' + convert(nested) + '}')
            elif rule.type == 'at-rule' and rule.lower_at_keyword in {'keyframes', '-webkit-keyframes'} and rule.content is not None:
                out.append('@' + rule.at_keyword + ' ' + keyframes[tinycss2.serialize(rule.prelude).strip()] + '{' + tinycss2.serialize(rule.content) + '}')
            else:
                raise ValueError(f'Unsupported stylesheet rule: {rule.type} {getattr(rule, "at_keyword", "")}')
        return '\n'.join(out)

    # Keep SVG presentation attributes (including inherited text anchors and
    # fonts) intact. :where keeps the reset less specific than deck rules,
    # including the common universal box-sizing rule.
    reset = '.native-scope :where(:not(svg, svg *)), .native-scope :where(:not(svg, svg *))::before, .native-scope :where(:not(svg, svg *))::after { all: revert; }\n'
    scoped = reset + '.native-scope { line-height: normal; }\n' + convert(rules) + '\n[data-osd-freeze-motion] .native-scope *, [data-osd-freeze-motion] .native-scope *::before, [data-osd-freeze-motion] .native-scope *::after { animation: none !important; transition: none !important; }\n'
    return scoped.replace('.native-scope', '.' + namespace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='New directory inside .agent/runs')
    args = parser.parse_args()
    source = inside(args.source, ROOT)
    output = inside(args.output, RUNS)
    if output.exists():
        raise ValueError(f'Output already exists: {output}')
    soup = BeautifulSoup(source.read_text(encoding='utf-8'), 'html.parser')
    pages = soup.select('.os-page')
    if not pages or any(page.select('.os-page') for page in pages):
        raise ValueError('No pages or nested pages')
    css = '\n'.join(style.get_text() for style in soup.select('style'))
    if re.search(r'url\s*\(|@import\b', css, re.I):
        raise ValueError('Stylesheet URLs/imports need explicit asset handling')
    namespace = 'native-' + sha(source)[:12]
    css = scoped_css(css, namespace)
    output.mkdir(parents=True)
    assets = {}
    mapping = []
    expected = []
    title = soup.title.get_text() if soup.title else source.stem
    lines = ["import React from 'react';", "import './styles.css';", 'export const meta = { title: ' + json.dumps(title, ensure_ascii=False) + ' };', '']
    step = 0

    def emit(node, depth, page_index, path):
        nonlocal step
        indent = '  ' * depth
        if isinstance(node, Comment):
            return
        if isinstance(node, NavigableString):
            text = str(node)
            if text:
                lines.append(indent + '{' + json.dumps(text, ensure_ascii=False) + '}')
                if text.strip():
                    expected.append({'page': page_index, 'path': path, 'text': text, 'jsx_line': len(lines)})
            return
        if not isinstance(node, Tag):
            raise ValueError(f'Unsupported node: {node!r}')
        tag = node.name
        if tag in {'script', 'style', 'iframe', 'object', 'embed'} or '-' in tag:
            raise ValueError(f'Unsupported element: {tag}')
        attrs = []
        # Mark separate inline text objects for the workspace inspector's
        # edit-boundary integration. Without it OpenSlide promotes a click to
        # the parent and replacing one label can overwrite its siblings.
        if tag in INLINE_TEXT and node.get_text(strip=True) and not node.find(True, recursive=False):
            attrs.append('data-osd-edit-boundary="true"')
        for name, value in node.attrs.items():
            if name == 'hidden' and depth == 3:
                continue
            if name in {'data-slide-loc', 'data-osd-source-slides'}:
                continue
            if name.startswith('on') or name in {'srcset', 'formaction'}:
                raise ValueError(f'Unsupported attribute: {name}')
            if isinstance(value, list):
                value = ' '.join(value)
            if name == 'src':
                if not value or re.search(r'^(?:[a-z]+:|/|#)', value, re.I) or '?' in value or '#' in value:
                    raise ValueError(f'Unsupported asset: {value}')
                asset = inside(source.parent / value, source.parent.resolve())
                if not asset.is_file():
                    raise ValueError(f'Missing asset: {asset}')
                dest = inside(output / value, output)
                dest.parent.mkdir(parents=True, exist_ok=True)
                if not dest.exists():
                    shutil.copy2(asset, dest)
                assets[value] = {'source_sha256': sha(asset), 'copy_sha256': sha(dest)}
                value = './' + value
                attrs.append('src={new URL(' + json.dumps(value) + ', import.meta.url).href}')
            elif name == 'style':
                continue
            elif name == 'data-osd-step':
                attrs.append('data-osd-step=' + json.dumps(value))
                # The original script assigns a document-wide counter modulo 8.
                step += 1
            elif name in {'hidden', 'disabled', 'checked', 'multiple', 'selected', 'autofocus'}:
                attrs.append(ATTR.get(name, name) + '={true}')
            else:
                if name == 'class' and depth == 3:
                    value += ' deck-enter'
                attrs.append(ATTR.get(name, name) + '=' + json.dumps(value, ensure_ascii=False))
        inline_style = css_style(node.get('style', ''))
        if node.has_attr('data-osd-step'):
            inline_style['--step'] = str((step - 1) % 8)
        if inline_style:
            attrs.append('style={' + json.dumps(inline_style, ensure_ascii=False) + '}')
        suffix = (' ' + ' '.join(attrs)) if attrs else ''
        line = len(lines) + 1
        mapping.append({'page': page_index, 'path': path, 'tag': tag, 'jsx_line': line, 'source_line': node.sourceline})
        if tag in VOID:
            lines.append(indent + '<' + tag + suffix + ' />')
            return
        lines.append(indent + '<' + tag + suffix + '>')
        for index, child in enumerate(node.children):
            emit(child, depth + 1, page_index, path + '/' + str(index))
        lines.append(indent + '</' + tag + '>')

    for i, page in enumerate(pages, 1):
        lines += [f'function Page{i}() {{', f'  return <div className="{namespace}"><div className="os-frame">']
        emit(page, 3, i, '')
        lines += ['  </div></div>;', '}', '']
    lines.append('export default [' + ', '.join(f'Page{i}' for i in range(1, len(pages) + 1)) + '];')
    (output / 'index.tsx').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    # The slide wrapper supplies the original frame context; no global player code is copied.
    (output / 'styles.css').write_text(css + '\n', encoding='utf-8')
    (output / 'mapping.json').write_text(json.dumps({'source': str(source.relative_to(ROOT)), 'source_sha256': sha(source), 'pages': len(pages), 'elements': mapping, 'text': expected, 'assets': assets, 'limitations': ['OpenSlide supplies navigation; original standalone controls are not copied.', 'Other script effects are not converted.', 'Source mapping is provenance; edits persist to generated JSX only.']}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Generated {len(pages)} pages, {len(expected)} text nodes, {len(assets)} assets: {output}')


if __name__ == '__main__':
    main()
