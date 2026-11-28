"""Stream cached worksheet values with Excel column addresses, preserving sparse cells."""
import posixpath
import re
from xml.etree import ElementTree as ET

def sheet_paths(archive):
    relationships = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
    targets = {r.get('Id'): posixpath.normpath(posixpath.join('xl',r.get('Target'))).lstrip('/') for r in relationships}
    root = ET.fromstring(archive.read('xl/workbook.xml'))
    return {s.get('name'):targets[s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
            for s in root.findall('.//{*}sheet')}


def shared_strings(archive):
    if 'xl/sharedStrings.xml' not in archive.namelist():
        return []
    return [''.join(t.text or '' for t in s.findall('.//{*}t')) for s in ET.fromstring(archive.read('xl/sharedStrings.xml'))]


def rows(archive, path, strings):
    with archive.open(path) as stream:
        for _, row in ET.iterparse(stream, events=['end']):
            if not row.tag.endswith('}row'):
                continue
            result = {}
            for cell in row.findall('{*}c'):
                value = cell.findtext('{*}v')
                if cell.get('t') == 'inlineStr':
                    value = ''.join(t.text or '' for t in cell.findall('.//{*}t'))
                if value is not None:
                    if cell.get('t') == 's':
                        value = strings[int(value)]
                    result[re.sub(r'\d+$','',cell.attrib['r'])] = value
            if result:
                yield int(row.attrib['r']),result
            row.clear()
