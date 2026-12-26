# -*- coding: utf-8 -*-
"""星枢共振 星台战场场景资产（支持 1v1 / 5v5 两套地图）
按游戏内 PLATFORMS / BRIDGES 数据在 Blender 中重建星台、桥体、符文与远景浮岛。
"""
import bpy, math, json, os
from mathutils import Vector

OUT = r"d:\AI编程\开发游戏软件\game\models"
os.makedirs(OUT, exist_ok=True)

MAPS = {
    # ---------------- 1v1 孤枢竞锋 ----------------
    '1v1': dict(
        platforms=[
            dict(id='allyBase', x=-58, y=0, z=0, r=9),
            dict(id='enemyBase', x=58, y=0, z=0, r=9),
            dict(id='T1', x=-30, y=0, z=-18, r=5, node=True),
            dict(id='T2', x=-2, y=3, z=-24, r=5, node=True),
            dict(id='T3', x=28, y=6, z=-18, r=5, node=True),
            dict(id='B1', x=-30, y=0, z=18, r=5, node=True),
            dict(id='B2', x=-2, y=3, z=24, r=5, node=True),
            dict(id='B3', x=28, y=6, z=18, r=5, node=True),
            dict(id='vortex', x=0, y=8, z=0, r=7),
            dict(id='corner', x=-30, y=0, z=30, r=3.5),
            dict(id='skyW', x=-16, y=10.5, z=0, r=4.5, sky=True),
            dict(id='skyMid', x=0, y=10.5, z=0, r=6, sky=True),
            dict(id='skyE', x=16, y=10.5, z=0, r=4.5, sky=True),
        ],
        bridges=[
            dict(x1=-53, y1=0, z1=-2, x2=-33, y2=0, z2=-15, w=3),
            dict(x1=-27, y1=0, z1=-20, x2=-5, y2=3, z2=-22.5, w=3),
            dict(x1=1, y1=3, z1=-22.5, x2=25, y2=6, z2=-19.5, w=3),
            dict(x1=31, y1=6, z1=-16, x2=53, y2=0, z2=-2, w=3),
            dict(x1=-53, y1=0, z1=2, x2=-33, y2=0, z2=15, w=3),
            dict(x1=-27, y1=0, z1=20, x2=-5, y2=3, z2=22.5, w=3),
            dict(x1=1, y1=3, z1=22.5, x2=25, y2=6, z2=19.5, w=3),
            dict(x1=31, y1=6, z1=16, x2=53, y2=0, z2=2, w=3),
            dict(x1=-1.5, y1=3, z1=-19.5, x2=-0.5, y2=8, z2=-6.5, w=2.6),
            dict(x1=-1.5, y1=3, z1=19.5, x2=-0.5, y2=8, z2=6.5, w=2.6),
            dict(x1=-30, y1=0, z1=21, x2=-30, y2=0, z2=27, w=2.4),
            dict(x1=28, y1=6, z1=-18, x2=16, y2=10.5, z2=0, w=2.6),
            dict(x1=28, y1=6, z1=18, x2=16, y2=10.5, z2=0, w=2.6),
            dict(x1=16, y1=10.5, z1=0, x2=0, y2=10.5, z2=0, w=3.2),
            dict(x1=0, y1=10.5, z1=0, x2=-16, y2=10.5, z2=0, w=3.2),
            dict(x1=-2, y1=3, z1=-24, x2=-16, y2=10.5, z2=0, w=2.6),
            dict(x1=-2, y1=3, z1=24, x2=-16, y2=10.5, z2=0, w=2.6),
        ],
        decor=[(-90, -14, -60, 7), (95, -20, 45, 9), (10, -30, -80, 6), (-40, 22, 70, 5), (60, -34, -50, 8)],
        void=[(-16, 1.5, -8, 1.5), (-10, -3.0, -34, 2.2), (12, 2.2, -38, 1.8), (18, -4.5, -6, 2.6),
              (-20, 3.4, 34, 1.9), (8, -5.0, 36, 2.4), (24, 1.2, 4, 1.6), (-8, -6.5, 8, 2.8),
              (0, 12.5, -14, 1.4), (0, 13.5, 14, 1.3), (-42, -8.0, 6, 2.0), (44, -7.5, -6, 2.1),
              (-55, 4.0, -30, 1.7), (56, 4.5, 30, 1.9)],
        vortex=(0, 8, 0, 7),
    ),
    # ---------------- 5v5 星枢会战 ----------------
    '5v5': dict(
        platforms=[
            dict(id='allyBase', x=-62, y=0, z=0, r=10),
            dict(id='enemyBase', x=62, y=0, z=0, r=10),
            dict(id='T1', x=-34, y=0, z=-34, r=5, node=True),
            dict(id='T2', x=0, y=4, z=-40, r=5, node=True),
            dict(id='T3', x=34, y=7, z=-34, r=5, node=True),
            dict(id='M1', x=-30, y=0, z=0, r=5, node=True),
            dict(id='M2', x=30, y=7, z=0, r=5, node=True),
            dict(id='B1', x=-34, y=0, z=34, r=5, node=True),
            dict(id='B2', x=0, y=4, z=40, r=5, node=True),
            dict(id='B3', x=34, y=7, z=34, r=5, node=True),
            dict(id='vortex', x=0, y=6, z=0, r=7),
            dict(id='skyN', x=0, y=10, z=-14, r=4.5, sky=True),
            dict(id='skyMid', x=0, y=10, z=0, r=6, sky=True),
            dict(id='skyS', x=0, y=10, z=14, r=4.5, sky=True),
        ],
        bridges=[
            dict(x1=-57, y1=0, z1=-3, x2=-36, y2=0, z2=-32, w=3),
            dict(x1=-31, y1=0, z1=-36, x2=-3, y2=4, z2=-39.5, w=3),
            dict(x1=3, y1=4, z1=-39.5, x2=31, y2=7, z2=-36, w=3),
            dict(x1=38, y1=7, z1=-30, x2=57, y2=0, z2=-3, w=3),
            dict(x1=-53, y1=0, z1=-1, x2=-33, y2=0, z2=0, w=3.2),
            dict(x1=-26, y1=0, z1=0, x2=-6, y2=6, z2=0, w=3),
            dict(x1=6, y1=6, z1=0, x2=26, y2=7, z2=0, w=3),
            dict(x1=35, y1=7, z1=0, x2=53, y2=0, z2=1, w=3.2),
            dict(x1=-57, y1=0, z1=3, x2=-36, y2=0, z2=32, w=3),
            dict(x1=-31, y1=0, z1=36, x2=-3, y2=4, z2=39.5, w=3),
            dict(x1=3, y1=4, z1=39.5, x2=31, y2=7, z2=36, w=3),
            dict(x1=38, y1=7, z1=30, x2=57, y2=0, z2=3, w=3),
            dict(x1=0, y1=10, z1=-14, x2=0, y2=10, z2=0, w=3.2),
            dict(x1=0, y1=10, z1=0, x2=0, y2=10, z2=14, w=3.2),
            dict(x1=0, y1=4, z1=-40, x2=0, y2=10, z2=-14, w=2.6),
            dict(x1=0, y1=4, z1=40, x2=0, y2=10, z2=14, w=2.6),
        ],
        decor=[(-120, -16, -80, 9), (125, -24, 70, 11), (15, -34, -105, 8),
               (-70, 26, 95, 7), (95, -38, -70, 10), (-10, 30, -20, 6)],
        void=[(-30, 2.0, -6, 2.2), (-45, -4.0, -46, 2.6), (45, -5.0, 48, 2.8), (20, 2.5, -12, 1.8),
              (-20, -6.0, 14, 2.4), (55, 3.0, -20, 2.0), (-58, -7.0, 26, 2.5), (30, 12.0, -30, 1.7),
              (30, 13.0, 30, 1.6), (-35, 11.5, 10, 1.5), (0, -9.0, 20, 2.3), (0, -8.5, -20, 2.1)],
        vortex=(0, 6, 0, 7),
    ),
}


def clear_scene():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for blk in (bpy.data.meshes, bpy.data.materials):
        for b in list(blk):
            if b.users == 0:
                blk.remove(b)


def mat(name, rgb, metal=0.3, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def finish(o, name, m, smooth=True):
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def gp(gx, gy, gz):
    return (gx, -gz, gy)


def slab(name, gx, gy, gz, r, thick, m, sides=6):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=thick,
                                        location=gp(gx, gy - thick / 2, gz))
    return finish(bpy.context.active_object, name, m, False)


def ring(name, gx, gy, gz, R, minor, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=minor, major_segments=24,
                                     minor_segments=6, location=gp(gx, gy, gz))
    return finish(bpy.context.active_object, name, m)


def cone_under(name, gx, gy, gz, r, depth, m):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=0.02, depth=depth,
                                    location=gp(gx, gy - depth / 2, gz), rotation=(math.pi, 0, 0))
    return finish(bpy.context.active_object, name, m, False)


def rbox(name, gx, gy, gz, sx, sy, sz, m, yaw=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=gp(gx, gy, gz))
    o = bpy.context.active_object
    o.scale = (sx, sy, sz)
    o.rotation_euler = (0, 0, yaw)
    return finish(o, name, m, False)


def shard(name, gx, gy, gz, size, m, squash=1.0):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=size, subdivisions=1, location=gp(gx, gy, gz))
    o = bpy.context.active_object
    o.scale = (1.0, 1.0, squash)
    return finish(o, name, m, False)


def build_map(key):
    cfg = MAPS[key]
    clear_scene()
    STONE = mat("A_Stone", (0.115, 0.175, 0.305), 0.55, 0.0, 0.5)
    DEEP = mat("A_Deep", (0.045, 0.075, 0.145), 0.35, 0.0, 0.7)
    RIM = mat("A_Rim", (0.30, 0.62, 1.00), 0.40, emit=1.35)
    RUNE = mat("A_Rune", (0.55, 0.88, 1.00), 0.20, emit=0.9)
    RAIL = mat("A_Rail", (0.13, 0.21, 0.36), 0.50, 0.0, 0.45)
    WARM = mat("A_Warm", (1.00, 0.72, 0.35), 0.30, emit=1.9)
    FAINT = mat("A_Faint", (0.20, 0.38, 0.70), 0.30, emit=0.5)
    HALO = mat("A_Halo", (0.42, 0.72, 1.00), 0.20, emit=0.95)

    # ---------- 星台 ----------
    for p in cfg['platforms']:
        r = p['r']
        is_sky = p.get('sky', False)
        slab("PL_%s_slab" % p['id'], p['x'], p['y'], p['z'], r, 0.9, STONE)
        slab("PL_%s_top" % p['id'], p['x'], p['y'] + 0.02, p['z'], r * 0.94, 0.06, RAIL)
        ring("PL_%s_rim" % p['id'], p['x'], p['y'] + 0.03, p['z'], r * 0.96,
             max(0.045, r * 0.012), RUNE if is_sky else RIM)
        ring("PL_%s_inner" % p['id'], p['x'], p['y'] + 0.05, p['z'],
             r * (0.52 if p.get('node') else 0.66), 0.035, RUNE)
        if is_sky:
            slab("PL_%s_keel" % p['id'], p['x'], p['y'] - 0.55, p['z'], r * 0.55, 0.35, DEEP)
            ring("PL_%s_keelring" % p['id'], p['x'], p['y'] - 0.75, p['z'], r * 0.60, 0.05, HALO)
        else:
            cone_under("PL_%s_under" % p['id'], p['x'], p['y'] - 0.9, p['z'], r * 0.72, r * 1.25, DEEP)
            cone_under("PL_%s_under2" % p['id'], p['x'], p['y'] - 0.9 - r * 0.55, p['z'], r * 0.44, r * 0.85, STONE)
        for k in range(3):
            a = math.radians(30 + k * 120)
            mid = r * 0.72
            rbox("PL_%s_rune%d" % (p['id'], k), p['x'] + math.sin(a) * mid, p['y'] + 0.07,
                 p['z'] + math.cos(a) * mid, 0.065, r * 0.42, 0.03, RUNE, yaw=a)
        if r >= 7 and not is_sky:
            for k in range(6):
                a = math.radians(k * 60)
                bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, radius2=0.05, depth=1.1,
                                                location=gp(p['x'] + math.sin(a) * r * 0.80, p['y'] + 0.5,
                                                            p['z'] + math.cos(a) * r * 0.80),
                                                rotation=(0, 0, a))
                finish(bpy.context.active_object, "PL_%s_spire%d" % (p['id'], k), RIM, False)
        if p['id'] == 'vortex':
            ring("PL_vortex_bigring", p['x'], p['y'] + 0.10, p['z'], r * 0.80, 0.10, RUNE)
            for k in range(8):
                a = math.radians(k * 45)
                rbox("PL_vortex_blade%d" % k, p['x'] + math.sin(a) * r * 0.55, p['y'] + 0.14,
                     p['z'] + math.cos(a) * r * 0.55, 0.16, r * 0.30, 0.04, RIM, yaw=a)

    # ---------- 桥体 ----------
    for i, b in enumerate(cfg['bridges']):
        dx, dy, dz = b['x2'] - b['x1'], b['y2'] - b['y1'], b['z2'] - b['z1']
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        mid_g = ((b['x1'] + b['x2']) / 2, (b['y1'] + b['y2']) / 2 - 0.18, (b['z1'] + b['z2']) / 2)
        dir_b = Vector((dx, -dz, dy)).normalized()
        quat = Vector((0, 1, 0)).rotation_difference(dir_b)

        def placed(name, local_off, size, m):
            world = Vector(gp(*mid_g)) + quat @ Vector(local_off)
            bpy.ops.mesh.primitive_cube_add(size=1, location=world)
            o = bpy.context.active_object
            o.scale = size
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = quat
            return finish(o, name, m, False)

        w = b['w']
        placed("BR_%d_slab" % i, (0, 0, 0), (w, length, 0.34), STONE)
        placed("BR_%d_glow" % i, (0, 0, -0.19), (w * 0.55, length * 0.98, 0.03), RIM)
        placed("BR_%d_railL" % i, (-w / 2 + 0.09, 0, 0.30), (0.10, length, 0.30), RAIL)
        placed("BR_%d_railR" % i, (w / 2 - 0.09, 0, 0.30), (0.10, length, 0.30), RAIL)
        n = max(2, int(length / 6))
        for k in range(n):
            t = (k + 1) / (n + 1)
            placed("BR_%d_lamp%d" % (i, k), (0, (t - 0.5) * length, 0.55), (0.09, 0.09, 0.55), RAIL)
            placed("BR_%d_lampglow%d" % (i, k), (0, (t - 0.5) * length, 0.86), (0.14, 0.14, 0.12), WARM)

    # ---------- 远景浮岛 ----------
    for i, d in enumerate(cfg['decor']):
        gx, gy, gz, r = d
        slab("DC_%d_top" % i, gx, gy, gz, r, 1.4, STONE)
        cone_under("DC_%d_under" % i, gx, gy - 1.4, gz, r * 0.8, r * 1.8, DEEP)
        ring("DC_%d_rim" % i, gx, gy + 0.04, gz, r * 0.9, 0.05, RIM)

    # ---------- 多层悬浮结构 ----------
    for p in cfg['platforms']:
        r = p['r']
        ring("ML_%s_up1" % p['id'], p['x'], p['y'] + r * 0.44, p['z'], r * 0.55, 0.026, FAINT)
        ring("ML_%s_up2" % p['id'], p['x'], p['y'] + r * 0.78, p['z'], r * 0.34, 0.022, HALO)
        for k in range(4):
            a = math.radians(k * 90 + 45)
            shard("ML_%s_shard%d" % (p['id'], k),
                  p['x'] + math.sin(a) * r * 0.86, p['y'] + r * 0.18 + (0.5 if k % 2 else 0.0),
                  p['z'] + math.cos(a) * r * 0.86, 0.30, STONE, squash=1.35)
        if not p.get('sky'):
            ring("ML_%s_dn1" % p['id'], p['x'], p['y'] - r * 0.62, p['z'], r * 0.50, 0.030, FAINT)
            ring("ML_%s_dn2" % p['id'], p['x'], p['y'] - r * 0.98, p['z'], r * 0.28, 0.024, FAINT)

    vx, vy, vz, vr = cfg['vortex']
    for k, (dy, rr, minor, mt) in enumerate([(0.35, vr * 0.8, 0.06, RUNE), (0.9, vr * 0.62, 0.045, FAINT)]):
        ring("VX_tier%d" % k, vx, vy + dy, vz, rr, minor, mt)
    for k in range(6):
        a = math.radians(k * 60)
        shard("VX_shard%d" % k, vx + math.sin(a + 0.5) * (vr + 1.6), vy + 0.6 + (k % 3) * 0.5,
              vz + math.cos(a + 0.5) * (vr + 1.6), 0.30, STONE, squash=1.4)

    for i, (gx, gy, gz, s) in enumerate(cfg['void']):
        shard("VD_%d_rock" % i, gx, gy, gz, s, STONE, squash=1.5)
        ring("VD_%d_ring" % i, gx, gy + s * 0.35, gz, s * 0.85, 0.03, FAINT)

    # ---------- 导出 ----------
    parts = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        me.calc_loop_triangles()
        mw = ob.matrix_world
        v, idx = [], []
        for vert in me.vertices:
            co = mw @ vert.co
            v.extend([round(co.x, 3), round(co.y, 3), round(co.z, 3)])
        for lt in me.loop_triangles:
            idx.extend([lt.vertices[0], lt.vertices[1], lt.vertices[2]])
        color, emissive = [0.5, 0.5, 0.5], [0, 0, 0]
        m0 = me.materials[0] if me.materials else None
        if m0 and m0.use_nodes:
            b2 = m0.node_tree.nodes.get("Principled BSDF")
            if b2:
                cc = b2.inputs["Base Color"].default_value
                color = [round(cc[0], 3), round(cc[1], 3), round(cc[2], 3)]
                es = b2.inputs["Emission Strength"].default_value
                if es > 0:
                    ec = b2.inputs["Emission Color"].default_value
                    emissive = [round(ec[0], 3), round(ec[1], 3), round(ec[2], 3), round(min(es, 3), 2)]
        parts.append({"n": ob.name, "v": v, "i": idx, "c": color, "e": emissive})

    name = "arena_%s" % key
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"tag": key, "parts": parts}, f, separators=(",", ":"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format='GLB', use_selection=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))
    print("ARENA_OK", key, "parts=", len(parts), "tris=", sum(len(p["i"]) // 3 for p in parts))


for k in MAPS:
    build_map(k)
print("ALL_ARENA_OK")
