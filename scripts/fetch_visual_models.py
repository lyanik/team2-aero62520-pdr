"""Fetch pinned manufacturer visual meshes; these are NOT print or collision models.

Run once before render_cad.py. Network access is needed only for this preparation step.
The upstream BSD license is retained alongside the cached assets.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'hardware/CAD/reference/mycobot_visual'
COMMIT = '03e6f94e522c84ee8a07e8c08c0860b976169717'
BASE = f'https://raw.githubusercontent.com/elephantrobotics/mycobot_ros2/{COMMIT}/mycobot_description/'
MANIFEST = CACHE / 'manifest.json'
EXPECTED = {row['path']: row['sha256'] for row in json.loads(MANIFEST.read_text()).get('files', [])} if MANIFEST.exists() else {}
FILES = ['LICENSE', 'urdf/mycobot_280_pi/mycobot_280_pi_adaptive_gripper.urdf']
FILES += [f'urdf/mycobot_280_pi/{n}.dae' for n in ['joint1_pi','joint2','joint3','joint4','joint5','joint6','joint7']]
FILES += [f'urdf/adaptive_gripper/{n}.dae' for n in ['gripper_base','gripper_left1','gripper_left2','gripper_left3','gripper_right1','gripper_right2','gripper_right3']]
FILES += [f'urdf/mycobot_280_pi/joint{i}.png' for i in range(1,8)]

def fetch(path):
    dest=CACHE/path
    if not dest.exists():
        req=urllib.request.Request(BASE+path,headers={'User-Agent':'Aero-design-renderer'})
        data=urllib.request.urlopen(req,timeout=90).read()
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    data=dest.read_bytes()
    if path in EXPECTED and hashlib.sha256(data).hexdigest() != EXPECTED[path]:
        raise ValueError(f'Checksum mismatch: {path}; remove the cached file and retry.')
    return {'path':path,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool: records=list(pool.map(fetch,FILES))
    (CACHE/'manifest.json').write_text(json.dumps({'repository':'elephantrobotics/mycobot_ros2','commit':COMMIT,'files':records},indent=2)+'\n')
    print(f'Prepared {len(records)} pinned assets in {CACHE}')
