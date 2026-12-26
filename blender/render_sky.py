# -*- coding: utf-8 -*-
import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"d:\AI编程\开发游戏软件\game\models\arena.blend")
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
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.06, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

cd = bpy.data.cameras.new("C")
cd.lens = 35
cam = bpy.data.objects.new("C", cd)
sc.collection.objects.link(cam)
cam.location = Vector((38, -44, 34))
target = Vector((0, 6, 12))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

for loc, e, s in (((30, -40, 50), 5000, 45), ((-40, -20, 20), 1800, 45), ((0, 40, 20), 1200, 45)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = e
    ld.size = s
    lo = bpy.data.objects.new("L", ld)
    lo.location = Vector(loc)
    dd = target - Vector(loc)
    lo.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(lo)

sc.render.filepath = r"d:\AI编程\开发游戏软件\game\models\arena_sky.png"
bpy.ops.render.render(write_still=True)
print("SKY_OK")
