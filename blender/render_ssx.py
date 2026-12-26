# -*- coding: utf-8 -*-
"""渲染单英雄预览（孙尚香致敬版）"""
import bpy, math
from mathutils import Vector

spec_path = r"d:\AI编程\开发游戏软件\game\blender\build_roster.py"
src = open(spec_path, encoding="utf-8").read()
src = src.split("# ==================== 逐个导出 ====================")[0]
ns = {"__name__": "roster_defs", "__file__": spec_path}
exec(compile(src, spec_path, "exec"), ns)

clear_scene = ns['clear_scene']
build = ns['build']
ROSTER = ns['ROSTER']

target = next(s for s in ROSTER if s['tag'] == 'ssx')
clear_scene()
build(target)

sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 820
sc.render.resolution_y = 1000

w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.028, 0.055, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

cd = bpy.data.cameras.new("C")
cd.lens = 62
cam = bpy.data.objects.new("C", cd)
sc.collection.objects.link(cam)
cam.location = Vector((3.2, 5.1, 2.7))
d = Vector((0.15, 0, 1.15)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

for loc, e, s in (((3.2, 4.5, 3.6), 320, 5), ((-3.5, 3.0, 2.2), 150, 5), ((0, -3.5, 2.4), 90, 6)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = e
    ld.size = s
    lo = bpy.data.objects.new("L", ld)
    lo.location = Vector(loc)
    dd = Vector((0, 0, 1.2)) - Vector(loc)
    lo.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(lo)

sc.render.filepath = r"d:\AI编程\开发游戏软件\game\models\preview_ssx.png"
bpy.ops.render.render(write_still=True)
print("SSX_PREVIEW_OK")
