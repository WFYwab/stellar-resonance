import bpy, math, os
from mathutils import Vector

OUT = r"d:\AI编程\开发游戏软件\game\models"

def setup_and_render(blend, png):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 480
    sc.render.resolution_y = 620
    sc.render.film_transparent = False
    # world
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.03, 0.06, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    # camera
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    cam.location = Vector((2.6, 4.6, 2.4))
    direction = Vector((0, 0, 1.25)) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    # lights
    for loc, energy, size in (((3, -4, 5), 900, 3), ((-3, -2, 2), 400, 4), ((0, 4, 3), 500, 3)):
        ld = bpy.data.lights.new("L", 'AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new("L", ld)
        lo.location = Vector(loc)
        d = Vector((0, 0, 1.2)) - Vector(loc)
        lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(lo)
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", png, flush=True)

for tag in ("zg", "sy"):
    setup_and_render(os.path.join(OUT, "hero_%s.blend" % tag), os.path.join(OUT, "preview_%s.png" % tag))
print("DONE")
