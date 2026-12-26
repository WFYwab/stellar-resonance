# -*- coding: utf-8 -*-
"""星枢共振 战场场景资产（1v1 / 5v5）
质心设计：连续可行走大地图 + 三路车道 + 中央星流 + 野区灌木岩石 + 高台走廊
坐标系：Blender 中通过 gp() 把游戏坐标 (x, y=高度, z) 映射为 (x, -z, y)
"""
import bpy, math, json, os
from mathutils import Vector

OUT = r"d:\AI编程\开发游戏软件\game\models"
os.makedirs(OUT, exist_ok=True)

# 地图整体放大倍率（逻辑层 index3d.html 使用同一数值）
S = 1.4

MAPS = {
    # ---------------- 1v1 孤枢竞锋 ----------------
    '1v1': dict(
        ground_r=76,
        platforms=[
            dict(id='allyBase', x=-58, y=0, z=0, r=9),
            dict(id='enemyBase', x=58, y=0, z=0, r=9),
            dict(id='T1', x=-30, y=0.4, z=-18, r=5, node=True),
            dict(id='T2', x=-2, y=0.4, z=-24, r=5, node=True),
            dict(id='T3', x=28, y=0.4, z=-18, r=5, node=True),
            dict(id='B1', x=-30, y=0.4, z=18, r=5, node=True),
            dict(id='B2', x=-2, y=0.4, z=24, r=5, node=True),
            dict(id='B3', x=28, y=0.4, z=18, r=5, node=True),
            dict(id='vortex', x=0, y=0.4, z=0, r=7),
            dict(id='corner', x=-30, y=0.4, z=30, r=3.5),
            dict(id='skyW', x=-16, y=7, z=0, r=4.5, sky=True),
            dict(id='skyMid', x=0, y=7, z=0, r=6, sky=True),
            dict(id='skyE', x=16, y=7, z=0, r=4.5, sky=True),
        ],
        bridges=[
            dict(x1=-53, y1=0, z1=-2, x2=-33, y2=0.4, z2=-15, w=3),
            dict(x1=-27, y1=0.4, z1=-20, x2=-5, y2=0.4, z2=-22.5, w=3),
            dict(x1=1, y1=0.4, z1=-22.5, x2=25, y2=0.4, z2=-19.5, w=3),
            dict(x1=31, y1=0.4, z1=-16, x2=53, y2=0, z2=-2, w=3),
            dict(x1=-53, y1=0, z1=2, x2=-33, y2=0.4, z2=15, w=3),
            dict(x1=-27, y1=0.4, z1=20, x2=-5, y2=0.4, z2=22.5, w=3),
            dict(x1=1, y1=0.4, z1=22.5, x2=25, y2=0.4, z2=19.5, w=3),
            dict(x1=31, y1=0.4, z1=16, x2=53, y2=0, z2=2, w=3),
            dict(x1=-1.5, y1=0.4, z1=-19.5, x2=-0.5, y2=7, z2=-6.5, w=2.6),
            dict(x1=-1.5, y1=0.4, z1=19.5, x2=-0.5, y2=7, z2=6.5, w=2.6),
            dict(x1=28, y1=0.4, z1=-18, x2=16, y2=7, z2=0, w=2.6),
            dict(x1=28, y1=0.4, z1=18, x2=16, y2=7, z2=0, w=2.6),
            dict(x1=16, y1=7, z1=0, x2=0, y2=7, z2=0, w=3.2),
            dict(x1=0, y1=7, z1=0, x2=-16, y2=7, z2=0, w=3.2),
            dict(x1=-2, y1=0.4, z1=-24, x2=-16, y2=7, z2=0, w=2.6),
            dict(x1=-2, y1=0.4, z1=24, x2=-16, y2=7, z2=0, w=2.6),
        ],
        waypoints={
            'top': [[-54, 0, -2], [-30, 0.4, -18], [-2, 0.4, -24], [28, 0.4, -18], [54, 0, -2], [57, 0, 0]],
            'bot': [[-54, 0, 2], [-30, 0.4, 18], [-2, 0.4, 24], [28, 0.4, 18], [54, 0, 2], [57, 0, 0]],
        },
        decor=[(-92, -14, -62, 7), (98, -20, 46, 9), (10, -30, -84, 6), (-42, 22, 74, 5), (62, -34, -52, 8)],
        void=[(-16, 1.5, -8, 1.5), (-10, -3.0, -34, 2.2), (12, 2.2, -38, 1.8), (18, -4.5, -6, 2.6),
              (-20, 3.4, 34, 1.9), (8, -5.0, 36, 2.4), (24, 1.2, 4, 1.6), (-8, -6.5, 8, 2.8),
              (0, 12.5, -14, 1.4), (0, 13.5, 14, 1.3), (-44, -8.0, 6, 2.0), (46, -7.5, -6, 2.1),
              (-58, 4.0, -30, 1.7), (58, 4.5, 30, 1.9)],
        vortex=(0, 0.4, 0, 7),
        jungle_walls=[(-40, -12, -20, -14), (40, 12, 20, 14), (-40, 12, -20, 14), (40, -12, 20, -14)],
        extra_bushes=[(-34, -8), (34, 8), (-6, -14), (6, 14), (-46, 3), (46, -3)],
    ),
    # ---------------- 5v5 星枢会战 ----------------
    '5v5': dict(
        ground_r=90,
        platforms=[
            dict(id='allyBase', x=-62, y=0, z=0, r=10),
            dict(id='enemyBase', x=62, y=0, z=0, r=10),
            dict(id='T1', x=-34, y=0.4, z=-34, r=5, node=True),
            dict(id='T2', x=0, y=0.4, z=-40, r=5, node=True),
            dict(id='T3', x=34, y=0.4, z=-34, r=5, node=True),
            dict(id='M1', x=-30, y=0.4, z=0, r=5, node=True),
            dict(id='M2', x=30, y=0.4, z=0, r=5, node=True),
            dict(id='B1', x=-34, y=0.4, z=34, r=5, node=True),
            dict(id='B2', x=0, y=0.4, z=40, r=5, node=True),
            dict(id='B3', x=34, y=0.4, z=34, r=5, node=True),
            dict(id='vortex', x=0, y=0.4, z=0, r=7),
            dict(id='skyN', x=0, y=7, z=-14, r=4.5, sky=True),
            dict(id='skyMid', x=0, y=7, z=0, r=6, sky=True),
            dict(id='skyS', x=0, y=7, z=14, r=4.5, sky=True),
        ],
        bridges=[
            dict(x1=-57, y1=0, z1=-3, x2=-36, y2=0.4, z2=-32, w=3),
            dict(x1=-31, y1=0.4, z1=-36, x2=-3, y2=0.4, z2=-39.5, w=3),
            dict(x1=3, y1=0.4, z1=-39.5, x2=31, y2=0.4, z2=-36, w=3),
            dict(x1=38, y1=0.4, z1=-30, x2=57, y2=0, z2=-3, w=3),
            dict(x1=-53, y1=0, z1=-1, x2=-33, y2=0.4, z2=0, w=3.2),
            dict(x1=-26, y1=0.4, z1=0, x2=-6, y2=0.4, z2=0, w=3),
            dict(x1=6, y1=0.4, z1=0, x2=26, y2=0.4, z2=0, w=3),
            dict(x1=35, y1=0.4, z1=0, x2=53, y2=0, z2=1, w=3.2),
            dict(x1=-57, y1=0, z1=3, x2=-36, y2=0.4, z2=32, w=3),
            dict(x1=-31, y1=0.4, z1=36, x2=-3, y2=0.4, z2=39.5, w=3),
            dict(x1=3, y1=0.4, z1=39.5, x2=31, y2=0.4, z2=36, w=3),
            dict(x1=38, y1=0.4, z1=30, x2=57, y2=0, z2=3, w=3),
            dict(x1=0, y1=7, z1=-14, x2=0, y2=7, z2=0, w=3.2),
            dict(x1=0, y1=7, z1=0, x2=0, y2=7, z2=14, w=3.2),
            dict(x1=0, y1=0.4, z1=-40, x2=0, y2=7, z2=-14, w=2.6),
            dict(x1=0, y1=0.4, z1=40, x2=0, y2=7, z2=14, w=2.6),
        ],
        waypoints={
            'top': [[-58, 0, -3], [-34, 0.4, -34], [0, 0.4, -40], [34, 0.4, -34], [58, 0, -3], [62, 0, 0]],
            'mid': [[-58, 0, 0], [-30, 0.4, 0], [0, 0.4, 0], [30, 0.4, 0], [58, 0, 0], [62, 0, 0]],
            'bot': [[-58, 0, 3], [-34, 0.4, 34], [0, 0.4, 40], [34, 0.4, 34], [58, 0, 3], [62, 0, 0]],
        },
        decor=[(-124, -16, -82, 9), (128, -24, 72, 11), (15, -34, -108, 8),
               (-72, 26, 96, 7), (97, -38, -72, 10), (-10, 30, -22, 6)],
        void=[(-30, 2.0, -6, 2.2), (-46, -4.0, -48, 2.6), (46, -5.0, 50, 2.8), (20, 2.5, -12, 1.8),
              (-20, -6.0, 14, 2.4), (56, 3.0, -20, 2.0), (-58, -7.0, 26, 2.5), (30, 12.0, -30, 1.7),
              (30, 13.0, 30, 1.6), (-35, 11.5, 10, 1.5), (0, -9.0, 20, 2.3), (0, -8.5, -20, 2.1)],
        vortex=(0, 0.4, 0, 7),
        jungle_walls=[(-46, -14, -26, -18), (46, 14, 26, 18), (-46, 14, -26, 18), (46, -14, 26, -18),
                      (-12, 26, 12, 26), (-12, -26, 12, -26)],
        extra_bushes=[(-38, -14), (38, 14), (-38, 14), (38, -14),
                      (-8, 26), (8, -26), (-52, -8), (52, 8)],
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
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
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


def slab(name, gx, gy, gz, r, thick, m, sides=8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=thick,
                                        location=gp(gx, gy - thick / 2, gz))
    return finish(bpy.context.active_object, name, m, False)


def ring(name, gx, gy, gz, R, minor, m, seg=32):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=minor, major_segments=seg,
                                     minor_segments=6, location=gp(gx, gy, gz))
    return finish(bpy.context.active_object, name, m)


def cone_under(name, gx, gy, gz, r, depth, m):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=r, radius2=0.02, depth=depth,
                                    location=gp(gx, gy - depth / 2, gz), rotation=(math.pi, 0, 0))
    return finish(bpy.context.active_object, name, m, False)


def rbox(name, gx, gy, gz, sx, sy, sz, m, yaw=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=gp(gx, gy, gz))
    o = bpy.context.active_object
    o.scale = (sx, sy, sz)
    o.rotation_euler = (0, 0, yaw)
    return finish(o, name, m, False)


def shard(name, gx, gy, gz, size, m, squash=1.0, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=size, subdivisions=sub, location=gp(gx, gy, gz))
    o = bpy.context.active_object
    o.scale = (1.0, 1.0, squash)
    return finish(o, name, m, False)


def mk_mat():
    return dict(
        ground=mat("A_Ground", (0.045, 0.105, 0.100), 0.15, 0.0, 0.85),
        grass=mat("A_Grass", (0.080, 0.235, 0.150), 0.05, 0.0, 0.9),
        grass2=mat("A_Grass2", (0.105, 0.290, 0.170), 0.05, 0.0, 0.9),
        moss=mat("A_Moss", (0.135, 0.275, 0.130), 0.03, 0.0, 0.95),
        path=mat("A_Path", (0.185, 0.205, 0.255), 0.25, 0.0, 0.7),
        pathglow=mat("A_PathGlow", (0.32, 0.85, 0.95), 0.2, emit=1.05),
        jungle=mat("A_Jungle", (0.040, 0.150, 0.105), 0.05, 0.0, 0.95),
        water=mat("A_StarRiver", (0.16, 0.52, 0.86), 0.1, emit=1.1),
        rock=mat("A_Rock", (0.085, 0.115, 0.165), 0.35, 0.0, 0.65),
        tree=mat("A_Tree", (0.045, 0.115, 0.095), 0.05, 0.0, 0.9),
        stone=mat("A_Stone", (0.105, 0.155, 0.265), 0.5, 0.0, 0.5),
        deep=mat("A_Deep", (0.030, 0.055, 0.115), 0.3, 0.0, 0.8),
        rim=mat("A_Rim", (0.30, 0.62, 1.00), 0.4, emit=1.35),
        rune=mat("A_Rune", (0.55, 0.88, 1.00), 0.2, emit=0.9),
        warm=mat("A_Warm", (1.00, 0.72, 0.35), 0.3, emit=1.9),
        halo=mat("A_Halo", (0.42, 0.72, 1.00), 0.2, emit=0.95),
    )


def lane_ribbon(c, wps, M, tag, width=7.2):
    """沿路点铺出可读的车道带 + 两侧发光边线 + 路口圆盘"""
    for i in range(len(wps) - 1):
        x1, y1, z1 = wps[i]
        x2, y2, z2 = wps[i + 1]
        dx, dz = x2 - x1, z2 - z1
        length = math.hypot(dx, dz)
        if length < 0.5:
            continue
        mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
        my = (y1 + y2) / 2
        yaw = math.atan2(dx, dz)
        # 车道面（贴地薄板，避免看起来像悬空灰板）
        rbox("%s_lane_%d" % (tag, i), mx, my + 0.04, mz, width, length + 0.6, 0.07, M['path'], yaw=yaw)
        # 两侧边线
        nx, nz = math.cos(yaw), -math.sin(yaw)
        for s in (-1, 1):
            rbox("%s_laneedge_%d_%d" % (tag, i, s),
                 mx + nx * s * (width / 2 - 0.15), my + 0.07, mz + nz * s * (width / 2 - 0.15),
                 0.14, length + 0.6, 0.05, M['pathglow'], yaw=yaw)
    # 路口圆盘，收口更自然
    for j, w in enumerate(wps):
        slab("%s_pad_%d" % (tag, j), w[0], w[1] + 0.05, w[2], width * 0.5, 0.08, M['path'], sides=20)
    # 车道中线虚线
    for i in range(len(wps) - 1):
        x1, y1, z1 = wps[i]
        x2, y2, z2 = wps[i + 1]
        dx, dz = x2 - x1, z2 - z1
        length = math.hypot(dx, dz)
        if length < 3:
            continue
        yaw = math.atan2(dx, dz)
        n = max(1, int(length / 9))
        for k in range(n):
            t = (k + 0.5) / n
            mx, mz = x1 + dx * t, z1 + dz * t
            my = y1 + (y2 - y1) * t
            rbox("%s_dash_%d_%d" % (tag, i, k), mx, my + 0.08, mz, 0.30, 2.2, 0.04,
                 M['pathglow'], yaw=yaw)


def bush_cluster(M, tag, gx, gz, r=3.4, bushes=None):
    """草丛：视觉灌木 + 记录隐身判定圆"""
    for k in range(4):
        shard("%s_%d" % (tag, k), gx + math.sin(k * 2.1) * r * 0.5, 0.95,
              gz + math.cos(k * 2.1) * r * 0.5, 1.55, M['jungle'], squash=0.62, sub=2)
    shard("%s_c" % tag, gx, 0.8, gz, 1.35, M['jungle'], squash=0.5, sub=2)
    if bushes is not None:
        bushes.append(dict(x=round(gx, 2), z=round(gz, 2), r=r))


def rock_wall(M, tag, x1, z1, x2, z2, walls, r=1.55, h=4.0):
    """岩墙：一排巨石，同时记录一个胶囊碰撞段"""
    length = math.hypot(x2 - x1, z2 - z1)
    n = max(2, int(length / 3.0))
    for k in range(n):
        t = (k + 0.5) / n
        wx = x1 + (x2 - x1) * t
        wz = z1 + (z2 - z1) * t
        shard("%s_%d" % (tag, k), wx, 1.0 + (k % 2) * 0.35, wz, 1.9 + (k % 3) * 0.25,
              M['rock'], squash=1.5)
    walls.append(dict(x1=round(x1, 2), z1=round(z1, 2), x2=round(x2, 2), z2=round(z2, 2),
                      r=r, h=h))


def scatter_jungle(cfg, M, tag, walls, bushes):
    """野区：灌木丛 + 岩石群 + 星树，避开车道中线"""
    R = cfg['ground_r']
    lx, lz = [], []
    for wps in cfg['waypoints'].values():
        lx.extend([w[0] for w in wps])
        lz.extend([w[2] for w in wps])
    idx = 0
    for i in range(46):
        a = i * 2.399  # 黄金角散布
        rr = R * (0.30 + 0.66 * ((i * 37 % 100) / 100.0))
        gx = math.cos(a) * rr
        gz = math.sin(a) * rr
        # 与最近车道点保持距离
        near = min((gx - px) ** 2 + (gz - pz) ** 2 for px, pz in zip(lx, lz))
        if near < 130 * S * S:
            continue
        gx *= S
        gz *= S
        if i % 3 == 0:
            # 星树：树干 + 双层冠（挡路）
            rbox("%s_tree%d_trunk" % (tag, idx), gx, 1.4, gz, 0.5, 0.5, 2.8, M['rock'])
            shard("%s_tree%d_c1" % (tag, idx), gx, 3.4, gz, 2.0, M['tree'], squash=0.82, sub=2)
            shard("%s_tree%d_c2" % (tag, idx), gx, 4.8, gz, 1.4, M['tree'], squash=0.82, sub=2)
            for k in range(4):
                shard("%s_tree%d_root%d" % (tag, idx, k),
                      gx + math.sin(k * 1.6) * 1.5, 0.5, gz + math.cos(k * 1.6) * 1.5,
                      0.55, M['jungle'], squash=0.6)
            walls.append(dict(x1=round(gx, 2), z1=round(gz, 2), x2=round(gx, 2), z2=round(gz, 2),
                              r=1.5, h=6.0))
        elif i % 3 == 1:
            # 草丛（可隐身）
            bush_cluster(M, "%s_bush%d" % (tag, idx), gx, gz, 3.4, bushes)
        else:
            # 岩石群（挡路）
            for k in range(3):
                shard("%s_rock%d_%d" % (tag, idx, k),
                      gx + math.sin(k * 2.4) * 2.0, 0.9 + (k % 2) * 0.5, gz + math.cos(k * 2.4) * 2.0,
                      1.25 + 0.3 * k, M['rock'], squash=1.3)
            walls.append(dict(x1=round(gx, 2), z1=round(gz, 2), x2=round(gx, 2), z2=round(gz, 2),
                              r=2.6, h=3.6))
        idx += 1


def build_map(key):
    cfg = MAPS[key]
    clear_scene()
    M = mk_mat()
    R = cfg['ground_r'] * S

    # ---------- 连续地面 ----------
    slab("TM_base", 0, 0, 0, R, 3.0, M['ground'], sides=64)
    slab("TM_top", 0, -0.04, 0, R * 0.995, 0.14, M['grass'], sides=64)
    slab("TM_inner", 0, -0.02, 0, R * 0.62, 0.10, M['jungle'], sides=64)
    ring("TM_rim", 0, 0.12, 0, R * 0.985, 0.34, M['rim'], seg=120)
    ring("TM_rim2", 0, 0.16, 0, R * 0.955, 0.14, M['halo'], seg=120)
    cone_under("TM_under", 0, -3.0, 0, R * 0.96, R * 1.15, M['deep'])
    cone_under("TM_under2", 0, -3.0 - R * 0.62, 0, R * 0.52, R * 0.7, M['stone'])
    # ---------- 外圈礁石：打碎圆形轮廓 ----------
    for k in range(34):
        a = math.radians(k * 10.6)
        rr = R * (0.94 + 0.05 * math.sin(k * 2.7))
        shard("TM_reef%d" % k, math.sin(a) * rr, -0.5 + (k % 3) * 0.25, math.cos(a) * rr,
              2.0 + (k % 4) * 0.8, M['rock'], squash=1.7)
    # 岛缘不规则凸角
    for k in range(6):
        a = math.radians(k * 60 + 15)
        rr = R * 1.02
        cone_under("TM_spit%d" % k, math.sin(a) * rr, -0.2, math.cos(a) * rr,
                   6 + (k % 3) * 3, 12 + (k % 2) * 6, M['ground'])

    # ---------- 地表细节：苔斑 / 石斑 ----------
    lane_pts = []
    lane_segs = []
    for wps in cfg['waypoints'].values():
        pts = [[w[0] * S, w[2] * S] for w in wps]
        lane_pts.extend(pts)
        for i in range(len(pts) - 1):
            lane_segs.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))

    def far_from_lane(gx, gz, minD):
        best = 1e18
        for x1, z1, x2, z2 in lane_segs:
            dx, dz = x2 - x1, z2 - z1
            l2 = dx * dx + dz * dz
            t = 0.0 if l2 < 1e-6 else max(0.0, min(1.0, ((gx - x1) * dx + (gz - z1) * dz) / l2))
            px, pz = x1 + dx * t, z1 + dz * t
            d = (gx - px) ** 2 + (gz - pz) ** 2
            if d < best:
                best = d
        return best > minD * minD

    for i in range(34):
        a = i * 2.3999
        rr = R * (0.14 + 0.78 * ((i * 61 % 100) / 100.0))
        gx, gz = math.cos(a) * rr, math.sin(a) * rr
        size = 4.0 + (i % 5) * 1.7
        if not far_from_lane(gx, gz, 6.5 + size * 0.95):
            continue
        m = M['grass2'] if i % 3 == 0 else (M['moss'] if i % 3 == 1 else M['jungle'])
        shard("DT_patch%d" % i, gx, 0.06, gz, size, m, squash=0.02, sub=1)
    # 节点旁石斑
    for p in cfg['platforms']:
        if p.get('sky') or p['r'] < 4:
            continue
        for k in range(3):
            a = k * 2.1 + p['x']
            shard("DT_stone_%s_%d" % (p['id'], k),
                  p['x'] * S + math.sin(a) * p['r'] * S * 1.5, 0.05,
                  p['z'] * S + math.cos(a) * p['r'] * S * 1.5,
                  3.2, M['stone'], squash=0.03, sub=1)

    # ---------- 车道 ----------
    for name, wps in cfg['waypoints'].items():
        pts = [[w[0] * S, w[1], w[2] * S] for w in wps]
        lane_ribbon(cfg, pts, M, "LN_%s" % name)
        # 车道两侧灯柱
        for i in range(len(pts) - 1):
            x1, y1, z1 = pts[i]
            x2, y2, z2 = pts[i + 1]
            dx, dz = x2 - x1, z2 - z1
            L = math.hypot(dx, dz)
            if L < 6:
                continue
            yaw = math.atan2(dx, dz)
            nx, nz = math.cos(yaw), -math.sin(yaw)
            n = max(1, int(L / 22))
            for k in range(n):
                t = (k + 0.5) / n
                mx, mz = x1 + dx * t, z1 + dz * t
                my = y1 + (y2 - y1) * t
                for s in (-1, 1):
                    px = mx + nx * s * 5.4
                    pz = mz + nz * s * 5.4
                    tag = "PY_%s_%d_%d_%d" % (name, i, k, s)
                    rbox(tag, px, my + 1.3, pz, 0.36, 0.36, 2.8, M['stone'])
                    shard(tag + "_o", px, my + 2.9, pz, 0.28, M['rune'])
                    ring(tag + "_r", px, my + 2.4, pz, 0.42, 0.05, M['halo'], seg=14)

    # ---------- 中央星流 ----------
    vx, vy, vz, vr = cfg['vortex']
    ring("SR_outer", 0, 0.14, 0, R * 0.30, 0.55, M['water'], seg=96)
    ring("SR_inner", 0, 0.16, 0, R * 0.24, 0.28, M['water'], seg=96)
    ring("SR_edge", 0, 0.18, 0, R * 0.335, 0.10, M['halo'], seg=120)

    # ---------- 野区 ----------
    walls, bushes = [], []
    scatter_jungle(cfg, M, "JG", walls, bushes)
    for i, (x1, z1, x2, z2) in enumerate(cfg.get('jungle_walls', [])):
        rock_wall(M, "JW_%d" % i, x1 * S, z1 * S, x2 * S, z2 * S, walls)
    for i, (bx, bz) in enumerate(cfg.get('extra_bushes', [])):
        bush_cluster(M, "EB_%d" % i, bx * S, bz * S, 3.4, bushes)

    # ---------- 平台 / 高台 ----------
    for p in cfg['platforms']:
        r = p['r'] * S
        px, py, pz = p['x'] * S, p['y'], p['z'] * S
        is_sky = p.get('sky', False)
        if is_sky:
            slab("PL_%s_slab" % p['id'], px, py, pz, r, 0.8, M['stone'])
            slab("PL_%s_top" % p['id'], px, py + 0.02, pz, r * 0.94, 0.07, M['path'])
            ring("PL_%s_rim" % p['id'], px, py + 0.04, pz, r * 0.96, max(0.05, r * 0.014), M['rune'])
            slab("PL_%s_keel" % p['id'], px, py - 0.55, pz, r * 0.55, 0.4, M['deep'])
            ring("PL_%s_keelring" % p['id'], px, py - 0.8, pz, r * 0.62, 0.06, M['halo'])
        else:
            # 地面高台：矮台阶 + 边缘发光，可直接走上
            slab("PL_%s_ped" % p['id'], px, py - 0.22, pz, r, 0.5, M['stone'], sides=28)
            slab("PL_%s_top" % p['id'], px, py + 0.02, pz, r * 0.94, 0.08, M['path'], sides=28)
            ring("PL_%s_rim" % p['id'], px, py + 0.05, pz, r * 0.96, max(0.06, r * 0.016), M['rune'], seg=48)
            ring("PL_%s_inner" % p['id'], px, py + 0.07, pz,
                 r * (0.52 if p.get('node') else 0.66), 0.045, M['rune'], seg=36)
        # 平台符文刻线
        for k in range(3):
            a = math.radians(30 + k * 120)
            rbox("PL_%s_rune%d" % (p['id'], k), px + math.sin(a) * r * 0.7, py + 0.09,
                 pz + math.cos(a) * r * 0.7, 0.07, r * 0.4, 0.03, M['rune'], yaw=a)
        if p['id'] == 'vortex':
            ring("PL_vortex_bigring", px, py + 0.10, pz, r * 0.80, 0.12, M['rune'], seg=48)
            for k in range(8):
                a = math.radians(k * 45)
                rbox("PL_vortex_blade%d" % k, px + math.sin(a) * r * 0.55, py + 0.14,
                     pz + math.cos(a) * r * 0.55, 0.18, r * 0.30, 0.04, M['rim'], yaw=a)

    # ---------- 基地建筑 ----------
    for p in cfg['platforms']:
        if p['r'] < 8 or p.get('sky'):
            continue
        px, py, pz = p['x'] * S, p['y'], p['z'] * S
        r = p['r'] * S
        for k in range(6):
            a = math.radians(k * 60)
            bx, bz = px + math.sin(a) * r * 0.82, pz + math.cos(a) * r * 0.82
            rbox("BS_%s_pillar%d" % (p['id'], k), bx, py + 1.6, bz, 0.55, 0.55, 3.2, M['stone'])
            ring("BS_%s_cap%d" % (p['id'], k), bx, py + 3.25, bz, 0.42, 0.07, M['rim'], seg=16)
        ring("BS_%s_bigring" % p['id'], px, py + 0.12, pz, r * 0.62, 0.12, M['warm'], seg=64)
        slab("BS_%s_dais" % p['id'], px, py + 0.10, pz, r * 0.34, 0.22, M['deep'], sides=24)

    # ---------- 桥 / 斜坡 ----------
    for i, b in enumerate(cfg['bridges']):
        x1, y1, z1 = b['x1'] * S, b['y1'], b['z1'] * S
        x2, y2, z2 = b['x2'] * S, b['y2'], b['z2'] * S
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        mid_g = ((x1 + x2) / 2, (y1 + y2) / 2 - 0.14, (z1 + z2) / 2)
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

        w = b['w'] * S
        high = abs(dy) > 2.0
        # 地面已连续可走，只保留通往高空走廊的斜坡，其余平桥不再渲染
        if not high:
            continue
        placed("BR_%d_slab" % i, (0, 0, 0), (w, length, 0.30), M['stone'])
        placed("BR_%d_glow" % i, (0, 0, -0.18), (w * 0.5, length * 0.98, 0.03), M['pathglow'])
        if high:
            placed("BR_%d_railL" % i, (-w / 2 + 0.09, 0, 0.30), (0.10, length, 0.32), M['stone'])
            placed("BR_%d_railR" % i, (w / 2 - 0.09, 0, 0.30), (0.10, length, 0.32), M['stone'])

    # ---------- 远景浮岛 / 虚空碎片 ----------
    for i, d in enumerate(cfg['decor']):
        gx, gy, gz, r = d[0] * S, d[1], d[2] * S, d[3]
        slab("DC_%d_top" % i, gx, gy, gz, r, 1.4, M['stone'])
        cone_under("DC_%d_under" % i, gx, gy - 1.4, gz, r * 0.8, r * 1.8, M['deep'])
        ring("DC_%d_rim" % i, gx, gy + 0.04, gz, r * 0.9, 0.05, M['rim'])

    for i, (gx, gy, gz, s) in enumerate(cfg['void']):
        shard("VD_%d_rock" % i, gx * S, gy, gz * S, s, M['stone'], squash=1.5)
        ring("VD_%d_ring" % i, gx * S, gy + s * 0.35, gz * S, s * 0.85, 0.03, M['halo'])

    # ---------- 中央星涡环 ----------
    for k, (dy, rr, minor, mt) in enumerate([(0.35, vr * 0.8, 0.06, M['rune']), (0.9, vr * 0.62, 0.045, M['halo'])]):
        ring("VX_tier%d" % k, vx * S, vy + dy, vz * S, rr, minor, mt, seg=48)
    for k in range(6):
        a = math.radians(k * 60)
        shard("VX_shard%d" % k, vx * S + math.sin(a + 0.5) * (vr + 1.6), vy + 0.6 + (k % 3) * 0.5,
              vz * S + math.cos(a + 0.5) * (vr + 1.6), 0.30, M['stone'], squash=1.4)

    # ---------- 导出 ----------
    bpy.context.view_layer.update()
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
            b2 = next((n for n in m0.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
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
        json.dump({"tag": key, "parts": parts, "walls": walls, "bushes": bushes}, f,
                  separators=(",", ":"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format='GLB', use_selection=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))
    print("ARENA_OK", key, "parts=", len(parts), "walls=", len(walls), "bushes=", len(bushes),
          "tris=", sum(len(p["i"]) // 3 for p in parts))


for k in MAPS:
    build_map(k)
print("ALL_ARENA_OK")
