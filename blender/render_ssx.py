# -*- coding: utf-8 -*-
"""渲染单英雄预览（孙尚香致敬版）—— 三分之四前视 + 悬浮星台 + 轮廓光"""
import bpy, math
from mathutils import Vector

spec_path = r"d:\AI编程\开发游戏软件\game\blender\build_roster.py"
src = open(spec_path, encoding="utf-8").read()
src = src.split("# ==================== 逐个导出 ====================")[0]
ns = {"__name__": "roster_defs", "__file__": spec_path}
exec(compile(src, spec_path, "exec"), ns)

clear_scene = ns['clear_scene']
build = ns['build']
mat = ns['mat']
ROSTER = ns['ROSTER']

target = next(s for s in ROSTER if s['tag'] == 'ssx')
clear_scene()
build(target)

# 悬浮星台底座
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.35, depth=0.14, location=(0, 0, -0.075))
ped = bpy.context.active_object
ped.name = "Pedestal"
ped.data.materials.clear()
ped.data.materials.append(mat("ssx", "ped", (0.05, 0.07, 0.13), 0.7))
bpy.ops.mesh.primitive_torus_add(major_radius=1.30, minor_radius=0.035, major_segments=48,
                                 minor_segments=8, location=(0, 0, 0.005))
ring = bpy.context.active_object
ring.data.materials.clear()
ring.data.materials.append(mat("ssx", "ring", (1.0, 0.76, 0.32), 0.3, emit=3.0))

sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900
sc.render.resolution_y = 1120
try:
    sc.eevee.taa_render_samples = 64
except Exception:
    pass

w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.015, 0.022, 0.045, 1)
bg.inputs[1].default_value = 1.0

cd = bpy.data.cameras.new("C")
cd.lens = 68
cam = bpy.data.objects.new("C", cd)
sc.collection.objects.link(cam)
cam.location = Vector((0.98, 5.05, 1.62))
d = Vector((0.06, 0.05, 1.16)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

# 主光 / 补光 / 背光轮廓 / 底部星台反射光
for loc, e, s, col in (
    ((2.6, 3.6, 3.2), 420, 3.0, (1.0, 0.96, 0.92)),
    ((-2.8, 2.6, 2.0), 190, 3.5, (0.80, 0.88, 1.0)),
    ((-1.2, -3.2, 2.6), 260, 2.5, (1.0, 0.78, 0.88)),
    ((0.0, 1.6, -0.4), 90, 2.0, (1.0, 0.72, 0.42)),
):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = e
    ld.size = s
    ld.color = col
    lo = bpy.data.objects.new("L", ld)
    lo.location = Vector(loc)
    dd = Vector((0, 0, 1.1)) - Vector(loc)
    lo.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(lo)

sc.render.filepath = r"d:\AI编程\开发游戏软件\game\models\preview_ssx.png"
bpy.ops.render.render(write_still=True)
print("SSX_PREVIEW_OK")
