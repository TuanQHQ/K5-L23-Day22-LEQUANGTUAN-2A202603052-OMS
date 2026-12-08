"""Merge member exports into team before/after CVAT XMLs (reviewer E)."""
import copy, sys, xml.etree.ElementTree as ET
from pathlib import Path
U = Path(sys.argv[1])          # _unsorted_result
OUT = Path(sys.argv[2])        # repo root
def images(p):
    return [im for im in ET.parse(p).getroot().findall('image')]
def write(ims, path):
    root = ET.Element('annotations'); v = ET.SubElement(root, 'version'); v.text = '1.1'
    for i, im in enumerate(sorted(ims, key=lambda e: e.get('name'))):
        im = copy.deepcopy(im); im.set('id', str(i)); root.append(im)
    ET.indent(root, '  ')
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
def attr(node, name, value):
    for a in node.findall('attribute'):
        if a.get('name') == name: a.text = value; return
    a = ET.SubElement(node, 'attribute', name=name); a.text = value

A_OMS, A_POSE = U/'Ngoc Anh/oms.xml', U/'Ngoc Anh/pose.xml'
B_OMS, B_POSE = U/'Tran Hai/B-OMS-before.xml', U/'Tran Hai/B-Pose-before.xml'
C_OMS = U/'Nam/annotations.xml'

# ---- before: first-pass exports of A, B, C exactly as annotated
oms_before = images(A_OMS) + images(B_OMS) + images(C_OMS)
pose_before = images(A_POSE) + images(B_POSE)
write(oms_before, OUT/'exports/before/oms.xml')
write(pose_before, OUT/'exports/before/pose.xml')

# ---- after: reviewer fixes
oms_after = [copy.deepcopy(im) for im in oms_before]
log = []
for im in oms_after:
    n = im.get('name')
    for b in im.findall('box'):
        a = {x.get('name'): x.text for x in b.findall('attribute')}
        if b.get('label') != 'person':
            continue
        if n == 'd22_wa11.jpg' and a.get('seat') == 'S1':
            attr(b, 'seat', 'S3'); b.set('occluded', '0'); log.append((n, 'seat S1->S3'))
        if n in ('d22_wa09.jpg', 'd22_wa12.jpg') and a.get('age') == 'adult' and a.get('belt') != 'unknown':
            attr(b, 'belt', 'unknown'); log.append((n, 'belt -> unknown (torso in shadow)'))
        if a.get('age') == 'child' and a.get('can_review') != 'true':
            attr(b, 'can_review', 'true'); log.append((n, f"can_review child {a.get('seat')}"))
pose_after = [copy.deepcopy(im) for im in pose_before]
for im in pose_after:
    if im.get('name') != 'd22_wa09.jpg':
        continue
    for p in im.iter('points'):
        x, y = map(float, p.get('points').split(','))
        if p.get('outside') == '0' and y > 640:
            p.set('points', f'{x:.2f},639.50'); log.append(('d22_wa09.jpg', f"pose point {p.get('label')} y {y} -> 639.50"))
write(oms_after, OUT/'exports/after/oms.xml')
write(pose_after, OUT/'exports/after/pose.xml')
for row in log: print(*row)
