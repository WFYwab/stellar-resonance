# -*- coding: utf-8 -*-
import bpy, math
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"d:\AI编程\开发游戏软件\game\models\arena_5v5.blend")
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1400
sc.render.resolution_y = 900

w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.035, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

cd = bpy.data.cameras.new("C")
cd.lens = 32
cam = bpy.data.objects.new("C", cd)
sc.collection.objects.link(cam)
cam.location = Vector((105, -150, 120))
d = Vector((0, -2, 6)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

for loc, e, s in (((40, -60, 70), 4200, 40), ((-50, -30, 40), 2000, 40), ((0, 60, 30), 1200, 40)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = e
    ld.size = s
    lo = bpy.data.objects.new("L", ld)
    lo.location = Vector(loc)
    dd = Vector((0, 0, 4)) - Vector(loc)
    lo.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(lo)

sc.render.filepath = r"d:\AI编程\开发游戏软件\game\models\arena_5v5.png"
bpy.ops.render.render(write_still=True)
print("ARENA_PREVIEW_OK")

