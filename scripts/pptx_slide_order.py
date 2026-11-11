"""Resolve PowerPoint playback order from the presentation relationships."""
import re
from xml.etree import ElementTree as ET

P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'


def ordered_slide_parts(package):
    names = package.namelist()
    if len(set(names)) != len(names):
        raise ValueError('Duplicate PPTX package part')
    presentation = ET.fromstring(package.read('ppt/presentation.xml'))
    slide_parts = {n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)}
    rel_part = 'ppt/_rels/presentation.xml.rels'
    if rel_part not in names:
        raise ValueError('Missing presentation relationships')
    office_rel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    relations = {}
    for rel in ET.fromstring(package.read(rel_part)):
        rid = rel.get('Id')
        if not rid or rid in relations:
            raise ValueError('Missing or duplicate presentation relationship ID')
        relations[rid] = rel
    slide_paths = []
    ids = set()
    for slide in presentation.findall(f'{P}sldIdLst/{P}sldId'):
        sid = slide.get('id')
        rel = relations.get(slide.get(f'{{{office_rel}}}id'))
        if not sid or sid in ids or rel is None or rel.get('Type') != office_rel + '/slide' or rel.get('TargetMode', 'Internal') != 'Internal':
            raise ValueError('Invalid presentation slide ID or relationship')
        ids.add(sid)
        target = rel.get('Target', '')
        name = target[1:] if target.startswith('/') else 'ppt/' + target
        if name not in slide_parts or name in slide_paths:
            raise ValueError('Invalid or repeated slide target')
        slide_paths.append(name)
    if not slide_paths or set(slide_paths) != slide_parts:
        raise ValueError('PPTX slide inventory does not match presentation order')
    return slide_paths
