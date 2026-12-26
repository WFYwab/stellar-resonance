# -*- coding: utf-8 -*-
"""渲染原创英雄名册全家福"""
import bpy, sys, os
sys.path.insert(0, r"d:\AI编程\开发游戏软件\game\blender")
from mathutils import Vector

import importlib.util
spec_path = r"d:\AI编程\开发游戏软件\game\blender\build_roster.py"
# 只导入定义部分：读取源码到 ALL_EXPORTED 之前再执行，避免重复导出
src = open(spec_path, encoding="utf-8").read()
src = src.split("# ==================== 逐个导出 ====================")[0]
ns = {"__name__": "roster_defs", "__file__": spec_path}
exec(compile(src, spec_path, "exec"), ns)

clear_scene = ns['clear_scene']
build = ns['build']
mat = ns['mat']
ROSTER = ns['ROSTER']
SKINS = ns['SKINS']

clear_scene()
all_specs = []
for s in ROSTER:
    all_specs.append(s)
for sk in SKINS:
    base = next(x for x in ROSTER if x['tag'] == sk['base'])
    m = dict(base)
    m['tag'] = sk['tag']
    m['colors'] = sk['colors']
    all_specs.append(m)

spacing = 2.7
for i, s in enumerate(all_specs):
    build(s, offset_x=(i - (len(all_specs) - 1) / 2) * spacing)

sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1800
sc.render.resolution_y = 620
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.025, 0.05, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

cam_d = bpy.data.cameras.new("Cam")
cam_d.lens = 26
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
cam.location = Vector((0, 21.0, 3.9))
d = Vector((0, 0, 1.25)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

for loc, energy, size in (((6, 10, 8), 2600, 8), ((-7, 8, 5), 1600, 8), ((0, -8, 4), 1400, 10)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new("L", ld)
    lo.location = Vector(loc)
    dd = Vector((0, 0, 1.2)) - Vector(loc)
    lo.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(lo)

sc.render.filepath = r"d:\AI编程\开发游戏软件\game\models\roster_lineup.png"
bpy.ops.render.render(write_still=True)
print("LINEUP_OK")

