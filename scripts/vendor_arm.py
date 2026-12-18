"""Pinned Elephant Robotics visual meshes with URDF transforms and mimic joints.

Collada asset units are read per file (mixed metres/millimetres); URDF origins are metres.
This is an illustrative display pose, not a validated motion/collision model.
"""
from functools import lru_cache
from pathlib import Path
import xml.etree.ElementTree as ET
import io
import collada
import numpy as np
import trimesh

CACHE = Path(__file__).resolve().parents[1] / 'hardware/CAD/reference/mycobot_visual'
# Base housing ports face forwards; joint 1 turns the links towards the front-right.
POSE = (2.8, -0.55, 1.25, -0.70, 0.0, 0.0)

def origin(element):
    if element is None:
        return np.eye(4)
    xyz = np.fromstring(element.get('xyz', '0 0 0'), sep=' ') * 1000
    rpy = np.fromstring(element.get('rpy', '0 0 0'), sep=' ')
    T = trimesh.transformations.euler_matrix(*rpy, axes='sxyz')
    T[:3, 3] = xyz
    return T

@lru_cache(maxsize=1)
def visual_parts():
    path = CACHE / 'urdf/mycobot_280_pi/mycobot_280_pi_adaptive_gripper.urdf'
    if not path.exists():
        raise FileNotFoundError('Run python scripts/fetch_visual_models.py first.')
    root = ET.parse(path).getroot()
    joints = root.findall('joint')
    angles = {j.get('name'): q for j, q in zip([j for j in joints if j.get('type') == 'revolute'][:6], POSE)}
    angles['gripper_controller'] = -0.35
    T0 = trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1])
    T0[:3, 3] = [0, 0, 83]
    frames = {'g_base': T0}
    pending = joints.copy()
    while pending:
        progress = False
        for j in pending[:]:
            parent, child = j.find('parent').get('link'), j.find('child').get('link')
            if parent not in frames:
                continue
            angle = angles.get(j.get('name'), 0)
            mimic = j.find('mimic')
            if mimic is not None:
                angle = angles[mimic.get('joint')] * float(mimic.get('multiplier', 1)) + float(mimic.get('offset', 0))
            R = np.eye(4)
            if j.get('type') == 'revolute':
                axis = np.fromstring(j.find('axis').get('xyz'), sep=' ')
                R = trimesh.transformations.rotation_matrix(angle, axis)
            frames[child] = frames[parent] @ origin(j.find('origin')) @ R
            pending.remove(j)
            progress = True
        if not progress:
            raise ValueError('Unresolved URDF link tree')
    parts = []
    for link in root.findall('link'):
        name = link.get('name')
        if name == 'g_base':  # factory mounting plate replaced by the acrylic table
            continue
        for v in link.findall('visual'):
            element = v.find('geometry/mesh')
            file = element.get('filename').split('mycobot_description/', 1)[1]
            # Collada asset units vary between links. Repair one upstream broken
            # material reference in memory; preserve every source byte in the cache.
            source = (CACHE / file).read_text(encoding='utf-8-sig')
            if file.endswith('/joint5.dae'):
                source = source.replace('target="#a0000000-0000-0000-0000-000000000000"',
                                        'target="#Material_001-material"')
            dae = collada.Collada(io.BytesIO(source.encode()))
            pieces = []
            for bound in dae.scene.objects('geometry'):
                for primitive in bound.primitives():
                    if hasattr(primitive, 'triangleset'):
                        primitive = primitive.triangleset()
                    pieces.append(trimesh.Trimesh(primitive.vertex, primitive.vertex_index, process=False))
            if not pieces:
                raise ValueError(f'Empty manufacturer link: {file}')
            mesh = trimesh.util.concatenate(pieces)
            mesh.apply_scale(float(dae.assetInfo.unitmeter or 1) * 1000)
            if not 10 < max(mesh.extents) < 200:
                raise ValueError(f'Unexpected link scale: {file}: {mesh.extents}')
            if name == 'joint1':
                assert np.allclose(mesh.extents, [98.473, 92.635, 80.900], atol=.2), mesh.extents
            mesh.apply_scale(np.fromstring(element.get('scale', '1 1 1'), sep=' '))
            mesh.apply_transform(frames[name] @ origin(v.find('origin')))
            color = '#a3a8ae' if name == 'joint1' else '#e3e6e9'
            if name.endswith(('left2', 'right2', 'left3', 'right3')):
                color = '#737d88'
            parts.append((name, mesh, color, 'arm'))
    return parts
