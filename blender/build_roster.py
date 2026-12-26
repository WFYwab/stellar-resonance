# -*- coding: utf-8 -*-
"""星枢共振 原创英雄名册批量建模
参数化生成 8 位原创英雄 + 2 套皮肤，导出 .blend / .glb / 运行用 JSON，
并渲染一张全家福预览。
"""
import bpy, math, json, os
from mathutils import Vector

OUT_DIR = r"d:\AI编程\开发游戏软件\game\models"
os.makedirs(OUT_DIR, exist_ok=True)


# ==================== 基础工具 ====================
def clear_scene():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for b in list(block):
            if b.users == 0:
                block.remove(b)


def mat(prefix, key, rgb, metal=0.2, emit=0.0):
    m = bpy.data.materials.new("%s_%s" % (prefix, key))
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = 0.4
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def finish(o, name, material, smooth=True):
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cone(n, rb, rt, d, loc, rot=(0, 0, 0), m=None, v=14, s=True):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=rb, radius2=rt, depth=d, location=loc, rotation=rot)
    return finish(bpy.context.active_object, n, m, s)


def cube(n, size, loc, rot=(0, 0, 0), m=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    return finish(o, n, m, False)


def sph(n, r, loc, scale=(1, 1, 1), m=None, seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg // 2))
    o = bpy.context.active_object
    o.scale = scale
    return finish(o, n, m, True)


def ico(n, r, loc, sub=1, m=None):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=sub, location=loc)
    return finish(bpy.context.active_object, n, m, True)


def torus(n, R, r, loc, rot=(0, 0, 0), m=None, maj=20, minr=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj,
                                     minor_segments=minr, location=loc, rotation=rot)
    return finish(bpy.context.active_object, n, m, True)


# ==================== 部件 ====================
def torso(tag, c, o, bulk=1.0, lean=0.0):
    """躯干：骨盆 + 上身 + 胸甲"""
    w = 0.30 * bulk
    cube("%s_Pelvis" % tag, (w * 1.05, 0.22, 0.20), (0, 0 + o, 1.03), m=c['cloth'])
    cone("%s_Torso" % tag, w * 0.9, w * 1.12, 0.62, (0, 0 + o, 1.38),
         rot=(math.radians(lean), 0, 0), m=c['cloth'])
    cube("%s_Chest" % tag, (w * 1.4, 0.24 * bulk, 0.26), (0, 0.01 + o, 1.60), m=c['plate'])
    return w


def arms(tag, c, w, o, bulk=1.0, sleeve=None):
    for sx in (-1, 1):
        sph("%s_Shoulder_%d" % (tag, sx), 0.145 * bulk, (w * 0.98 * sx, 0.0 + o, 1.66), m=c['plate'])
        cone("%s_UpperArm_%d" % (tag, sx), 0.075 * bulk, 0.09 * bulk, 0.40,
             (w * 1.13 * sx, 0.0 + o, 1.40), rot=(0, math.radians(-6 * sx), 0), m=sleeve or c['dark'])
        cone("%s_Forearm_%d" % (tag, sx), 0.065 * bulk, 0.085 * bulk, 0.38,
             (w * 1.23 * sx, 0.02 + o, 1.04), rot=(math.radians(-6), 0, math.radians(-4 * sx)), m=c['plate'])
        ico("%s_Hand_%d" % (tag, sx), 0.085 * bulk, (w * 1.3 * sx, 0.06 + o, 0.83), sub=1, m=c['dark'])


def legs(tag, c, o, bulk=1.0, leg_len=1.0):
    for sx in (-1, 1):
        cone("%s_Thigh_%d" % (tag, sx), 0.10 * bulk, 0.135 * bulk, 0.46 * leg_len,
             (0.145 * bulk * sx, 0.0 + o, 0.78), m=c['dark'])
        cone("%s_Shin_%d" % (tag, sx), 0.075 * bulk, 0.10 * bulk, 0.44 * leg_len,
             (0.15 * bulk * sx, 0.01 + o, 0.34), m=c['plate'])
        cube("%s_Foot_%d" % (tag, sx), (0.16 * bulk, 0.28, 0.09), (0.15 * bulk * sx, 0.06 + o, 0.10), m=c['dark'])


def head(tag, c, o, kind='visor'):
    cone("%s_Neck" % tag, 0.065, 0.065, 0.10, (0, 0 + o, 1.80), m=c['dark'])
    if kind == 'stone':
        cube("%s_Head" % tag, (0.30, 0.28, 0.32), (0, 0.0 + o, 1.97), m=c['plate'])
        cube("%s_Eye" % tag, (0.22, 0.05, 0.05), (0, 0.15 + o, 1.99), m=c['glow'])
    elif kind == 'cute':
        ico("%s_Head" % tag, 0.185, (0, 0.005 + o, 1.96), sub=2, m=c['plate'])
        sph("%s_Fringe" % tag, 0.192, (0, 0.030 + o, 1.995), scale=(1.02, 0.88, 0.60),
            m=c.get('hair') or c['cloth'], seg=16)
        for sx in (-1, 1):
            cube("%s_Eye_%d" % (tag, sx), (0.050, 0.024, 0.026), (0.063 * sx, 0.176 + o, 1.895), m=c['glow'])
        cube("%s_Mouth" % tag, (0.036, 0.02, 0.012), (0, 0.176 + o, 1.845), m=c['dark'])
    else:
        ico("%s_Head" % tag, 0.185, (0, 0.0 + o, 1.96), sub=2, m=c['plate'])
        cube("%s_Visor" % tag, (0.24, 0.05, 0.055), (0, 0.155 + o, 1.97), m=c['glow'])
    if kind == 'hood':
        cone("%s_Hood" % tag, 0.34, 0.06, 0.46, (0, -0.02 + o, 2.08), m=c['dark'], v=10)
    if kind == 'beast':
        for sx in (-1, 1):
            cone("%s_Horn_%d" % (tag, sx), 0.05, 0.004, 0.26, (0.13 * sx, 0.02 + o, 2.16),
                 rot=(math.radians(-16), math.radians(22 * sx), 0), m=c['glow'], v=6, s=False)
    if kind == 'stone':
        for sx in (-1, 1):
            cube("%s_Pauldron_%d" % (tag, sx), (0.20, 0.24, 0.14), (0.34 * sx, 0 + o, 1.76), m=c['glow'])


def crown(tag, c, o):
    for i, ang in enumerate((0, 120, 240)):
        a = math.radians(ang)
        cone("%s_Crown_%d" % (tag, i), 0.055, 0.005, 0.30,
             (0.20 * math.sin(a), 0.20 * math.cos(a) + o, 2.20),
             rot=(math.radians(14 * math.cos(a)), math.radians(-14 * math.sin(a)), 0),
             m=c['glow'], v=4, s=False)


def weapon_staff(tag, c, o):
    cone("%s_Staff" % tag, 0.028, 0.028, 2.0, (0.52, 0.10 + o, 1.42), m=c['dark'])
    ico("%s_StaffTip" % tag, 0.095, (0.52, 0.10 + o, 2.44), sub=1, m=c['glow'])


def weapon_blades(tag, c, o):
    for sx in (-1, 1):
        cube("%s_Blade_%d" % (tag, sx), (0.05, 0.42, 0.12), (0.40 * sx, 0.30 + o, 0.95),
             rot=(math.radians(24), math.radians(20 * sx), math.radians(-12 * sx)), m=c['glow'])


def weapon_shield(tag, c, o):
    cube("%s_Shield" % tag, (0.10, 0.62, 0.86), (-0.58, 0.26 + o, 1.24),
         rot=(0, math.radians(10), math.radians(8)), m=c['plate'])
    ico("%s_ShieldBoss" % tag, 0.16, (-0.58, 0.40 + o, 1.28), sub=1, m=c['glow'])
    cone("%s_ShieldSpike" % tag, 0.09, 0.004, 0.34, (-0.58, 0.52 + o, 1.28),
         rot=(math.radians(90), 0, 0), m=c['glow'], v=6, s=False)


def weapon_bow(tag, c, o):
    torus("%s_Bow" % tag, 0.52, 0.035, (0.50, 0.16 + o, 1.34), rot=(0, math.radians(90), 0), m=c['glow'])
    cube("%s_Arrow" % tag, (0.02, 0.03, 0.60), (0.50, 0.30 + o, 1.34), m=c['plate'])


def weapon_hammer(tag, c, o):
    cone("%s_Haft" % tag, 0.035, 0.035, 1.5, (0.50, 0.10 + o, 1.30), rot=(0, math.radians(12), 0), m=c['dark'])
    cube("%s_Head" % tag, (0.34, 0.34, 0.30), (0.60, 0.10 + o, 2.02), rot=(0, math.radians(12), 0), m=c['plate'])
    ico("%s_HeadCore" % tag, 0.12, (0.60, 0.10 + o, 2.02), sub=1, m=c['glow'])


def weapon_daggers(tag, c, o):
    for sx in (-1, 1):
        cone("%s_Dagger_%d" % (tag, sx), 0.055, 0.004, 0.44, (0.38 * sx, 0.28 + o, 0.90),
             rot=(math.radians(76), 0, math.radians(-8 * sx)), m=c['glow'], v=4, s=False)


def weapon_chime(tag, c, o):
    """音环 + 三支悬鸣管"""
    torus("%s_Chime" % tag, 0.30, 0.03, (0.46, 0.14 + o, 1.62), rot=(math.radians(70), 0, 0), m=c['glow'])
    for i in range(3):
        cone("%s_Rod_%d" % (tag, i), 0.022, 0.022, 0.42 - i * 0.09,
             (0.40 + i * 0.07, 0.14 + o, 1.20 + i * 0.03), m=c['plate'])


def weapon_gauntlet(tag, c, o):
    for sx in (-1, 1):
        cube("%s_Fist_%d" % (tag, sx), (0.30, 0.34, 0.30), (0.40 * sx, 0.10 + o, 0.76), m=c['plate'])
        cone("%s_Knuckle_%d" % (tag, sx), 0.09, 0.02, 0.22, (0.40 * sx, 0.34 + o, 0.86),
             rot=(math.radians(90), 0, 0), m=c['glow'], v=6, s=False)


def weapon_cannon(tag, c, o, side=1):
    """单侧斜扛重炮：向外张开 18 度，避免遮挡躯干"""
    tilt = math.radians(-82)          # 炮轴上仰 8 度并指向 +Y
    tz = math.radians(-18 * side)     # 再向体侧外张
    base = (0.34 * side, -0.04 + o, 1.30)
    dx, dy, dz = 0.306 * side, 0.940, 0.139   # 炮轴单位向量

    def along(k):
        return (base[0] + dx * k, base[1] + dy * k, base[2] + dz * k)

    cube("%s_CN_Grip" % tag, (0.11, 0.30, 0.10), along(0.14), rot=(tilt, 0, tz), m=c['dark'])
    cube("%s_CN_Stock" % tag, (0.12, 0.18, 0.15), along(-0.14), rot=(tilt, 0, tz), m=c['dark'])
    cone("%s_CN_Drum" % tag, 0.125, 0.125, 0.24, along(-0.22), rot=(tilt, 0, tz), m=c['dark'], v=14)
    cone("%s_CN_Barrel" % tag, 0.100, 0.086, 0.92, along(0.46), rot=(tilt, 0, tz), m=c['plate'], v=16)
    cone("%s_CN_Muzzle" % tag, 0.122, 0.110, 0.13, along(0.95), rot=(tilt, 0, tz), m=c['dark'], v=16, s=False)
    torus("%s_CN_MuzzleRing" % tag, 0.128, 0.026, along(1.01), rot=(tilt, 0, tz), m=c['glow'])
    torus("%s_CN_Band" % tag, 0.112, 0.024, along(0.70), rot=(tilt, 0, tz), m=c['glow'])
    torus("%s_CN_Band2" % tag, 0.108, 0.022, along(0.22), rot=(tilt, 0, tz), m=c['glow'])
    ico("%s_CN_Core" % tag, 0.055, along(0.02), sub=1, m=c['glow'])


def hair_twintail(tag, c, o):
    """双马尾：发顶 + 刘海 + 侧发 + 三段下垂马尾 + 发圈"""
    m = c.get('hair') or c['cloth']
    sph("%s_HairCap" % tag, 0.198, (0, -0.012 + o, 2.005), scale=(1.02, 1.03, 0.97), m=m, seg=16)
    for sx in (-1, 1):
        cone("%s_SideHair_%d" % (tag, sx), 0.022, 0.070, 0.36, (0.190 * sx, 0.045 + o, 1.82),
             rot=(math.radians(6), 0, math.radians(-8 * sx)), m=m, v=8)
        ico("%s_HairTie_%d" % (tag, sx), 0.062, (0.200 * sx, -0.035 + o, 2.00), sub=1, m=c['glow'])
        cone("%s_Tail1_%d" % (tag, sx), 0.058, 0.086, 0.50, (0.235 * sx, -0.13 + o, 1.75),
             rot=(math.radians(14), 0, math.radians(-9 * sx)), m=m, v=10)
        cone("%s_Tail2_%d" % (tag, sx), 0.040, 0.062, 0.46, (0.285 * sx, -0.19 + o, 1.27),
             rot=(math.radians(4), 0, math.radians(-5 * sx)), m=m, v=10)
        cone("%s_Tail3_%d" % (tag, sx), 0.010, 0.044, 0.34, (0.315 * sx, -0.22 + o, 0.87),
             rot=(math.radians(-8), 0, math.radians(-3 * sx)), m=m, v=10)


def coat_tails(tag, c, o, bulk=1.0):
    """腰后双片短披风"""
    for sx in (-1, 1):
        cube("%s_Coat_%d" % (tag, sx), (0.17 * bulk, 0.045, 0.50),
             (0.15 * sx, -0.30 + o, 0.88),
             rot=(math.radians(-14), 0, math.radians(6 * sx)), m=c['cloth'])


def belt_gold(tag, c, o):
    torus("%s_Belt" % tag, 0.245, 0.028, (0, 0.01 + o, 1.02), rot=(0, 0, 0), m=c['glow'])


def boots_trim(tag, c, o, bulk=1.0):
    for sx in (-1, 1):
        torus("%s_BootTrim_%d" % (tag, sx), 0.128 * bulk, 0.020,
              (0.15 * bulk * sx, 0.01 + o, 0.62), rot=(0, 0, 0), m=c['glow'])


def ssx_detail(tag, c, o):
    """高精度致敬造型：分层辫发、裙褶披风、护甲结构与多段重炮"""
    # ---------- 躯干 ----------
    sph("%s_Pelvis" % tag, 0.165, (0, 0.0 + o, 0.995), scale=(1.12, 0.78, 0.74), m=c['cloth'], seg=24)
    cone("%s_Corset" % tag, 0.142, 0.182, 0.32, (0, 0.005 + o, 1.17), m=c['cloth'], v=28)
    cone("%s_BustPlate" % tag, 0.178, 0.150, 0.30, (0, 0.012 + o, 1.50), m=c['plate'], v=28)
    cube("%s_ChestPanel" % tag, (0.20, 0.03, 0.22), (0, 0.145 + o, 1.46), m=c['cloth'])
    cone("%s_ChestTrim" % tag, 0.168, 0.144, 0.11, (0, 0.02 + o, 1.655), m=c['plate'], v=28)
    torus("%s_Collar" % tag, 0.112, 0.022, (0, 0.02 + o, 1.70), m=c['glow'], maj=28, minr=10)
    torus("%s_BeltRing" % tag, 0.176, 0.026, (0, 0.0 + o, 1.03), m=c['glow'], maj=32, minr=10)
    # 裙 + 褶片
    cone("%s_Skirt" % tag, 0.285, 0.180, 0.34, (0, 0.01 + o, 0.855), m=c['cloth'], v=32)
    for i in range(10):
        a = math.radians(i * 36)
        cube("%s_SkirtPleat_%d" % (tag, i), (0.026, 0.032, 0.26),
             (0.232 * math.sin(a), 0.01 + 0.232 * math.cos(a) + o, 0.865),
             rot=(0, 0, -a), m=c['cloth'])
    # 腰后披风
    for sx in (-1, 1):
        cube("%s_Coat_%d" % (tag, sx), (0.150, 0.038, 0.46), (0.130 * sx, -0.205 + o, 0.80),
             rot=(math.radians(-12), 0, math.radians(6 * sx)), m=c['cloth'])
        cube("%s_CoatHem_%d" % (tag, sx), (0.155, 0.042, 0.055), (0.145 * sx, -0.235 + o, 0.575),
             rot=(math.radians(-12), 0, math.radians(6 * sx)), m=c['plate'])
    # 斜挎背带
    cube("%s_Strap" % tag, (0.048, 0.05, 0.60), (-0.02, 0.10 + o, 1.42),
         rot=(math.radians(22), 0, math.radians(16)), m=c['dark'])
    # ---------- 手臂 ----------
    for sx in (-1, 1):
        sph("%s_ShoulderPad_%d" % (tag, sx), 0.108, (0.240 * sx, 0.0 + o, 1.655),
            scale=(1.04, 0.94, 0.84), m=c['plate'], seg=20)
        torus("%s_ShoulderRing_%d" % (tag, sx), 0.090, 0.016, (0.240 * sx, 0.0 + o, 1.600),
              m=c['glow'], maj=24, minr=8)
        cone("%s_UpperArm_%d" % (tag, sx), 0.058, 0.070, 0.34, (0.272 * sx, 0.0 + o, 1.455),
             rot=(0, math.radians(-4 * sx), 0), m=c['plate'], v=18)
        ico("%s_Elbow_%d" % (tag, sx), 0.060, (0.282 * sx, 0.012 + o, 1.275), sub=2, m=c['dark'])
        cone("%s_Forearm_%d" % (tag, sx), 0.049, 0.058, 0.30, (0.292 * sx, 0.02 + o, 1.10),
             rot=(math.radians(-5), 0, 0), m=c['plate'], v=18)
        torus("%s_WristRing_%d" % (tag, sx), 0.060, 0.013, (0.295 * sx, 0.024 + o, 0.955),
              m=c['glow'], maj=22, minr=8)
        sph("%s_Hand_%d" % (tag, sx), 0.070, (0.298 * sx, 0.038 + o, 0.895),
            scale=(1.0, 1.06, 1.15), m=c['dark'], seg=20)
    # ---------- 腿 ----------
    for sx in (-1, 1):
        cone("%s_Thigh_%d" % (tag, sx), 0.080, 0.104, 0.40, (0.135 * sx, 0.0 + o, 0.775),
             m=c['dark'], v=20)
        ico("%s_Knee_%d" % (tag, sx), 0.072, (0.140 * sx, 0.01 + o, 0.565), sub=2, m=c['plate'])
        torus("%s_Garter_%d" % (tag, sx), 0.096, 0.015, (0.138 * sx, 0.01 + o, 0.545),
              m=c['glow'], maj=24, minr=8)
        cone("%s_Boot_%d" % (tag, sx), 0.068, 0.092, 0.42, (0.143 * sx, 0.012 + o, 0.325),
             m=c['plate'], v=20)
        torus("%s_BootTop_%d" % (tag, sx), 0.090, 0.015, (0.142 * sx, 0.012 + o, 0.515),
              m=c['glow'], maj=24, minr=8)
        cube("%s_Foot_%d" % (tag, sx), (0.142, 0.235, 0.062), (0.143 * sx, 0.055 + o, 0.045), m=c['plate'])
        cube("%s_Heel_%d" % (tag, sx), (0.072, 0.072, 0.10), (0.143 * sx, -0.048 + o, 0.058), m=c['dark'])
    # ---------- 头 ----------
    cone("%s_Neck" % tag, 0.050, 0.050, 0.11, (0, 0.0 + o, 1.755), m=c['dark'], v=16)
    sph("%s_Head" % tag, 0.182, (0, 0.006 + o, 1.965), scale=(0.98, 1.0, 1.0), m=c['skin'], seg=28)
    for sx in (-1, 1):
        sph("%s_Eye_%d" % (tag, sx), 0.031, (0.060 * sx, 0.163 + o, 1.950),
            scale=(1.0, 0.55, 1.25), m=c['glow'], seg=16)
        ico("%s_Brow_%d" % (tag, sx), 0.019, (0.062 * sx, 0.173 + o, 1.995), sub=1, m=c['hair'])
    sph("%s_Mouth" % tag, 0.015, (0, 0.175 + o, 1.888), scale=(1.5, 0.5, 0.6), m=c['dark'], seg=12)
    # ---------- 头发 ----------
    sph("%s_HairCap" % tag, 0.206, (0, -0.010 + o, 2.000), scale=(1.02, 1.03, 0.97), m=c['hair'], seg=28)
    for i, sx in enumerate((-2, -1, 0, 1, 2)):
        cone("%s_Fringe_%d" % (tag, i), 0.013, 0.058, 0.13,
             (0.080 * sx, 0.150 + o, 2.012),
             rot=(math.radians(-12), 0, math.radians(-9 * sx)), m=c['hair'], v=10)
    for sx in (-1, 1):
        cone("%s_SideHair_%d" % (tag, sx), 0.019, 0.070, 0.40, (0.180 * sx, 0.045 + o, 1.80),
             rot=(math.radians(5), 0, math.radians(-7 * sx)), m=c['hair'], v=12)
        cone("%s_SideHair2_%d" % (tag, sx), 0.011, 0.044, 0.26, (0.194 * sx, 0.02 + o, 1.58),
             rot=(math.radians(2), 0, math.radians(-4 * sx)), m=c['hair'], v=10)
        # 发结蝴蝶结
        ico("%s_HairBow_%d" % (tag, sx), 0.055, (0.205 * sx, -0.05 + o, 2.02), sub=2, m=c['glow'])
        cone("%s_BowWing_%d" % (tag, sx), 0.052, 0.010, 0.15, (0.243 * sx, -0.05 + o, 2.048),
             rot=(0, math.radians(30 * sx), 0), m=c['cloth'], v=10)
        # 四节马尾
        cone("%s_Tail1_%d" % (tag, sx), 0.050, 0.086, 0.42, (0.222 * sx, -0.140 + o, 1.80),
             rot=(math.radians(18), 0, math.radians(-10 * sx)), m=c['hair'], v=14)
        cone("%s_Tail2_%d" % (tag, sx), 0.038, 0.060, 0.40, (0.262 * sx, -0.235 + o, 1.42),
             rot=(math.radians(-4), 0, math.radians(-6 * sx)), m=c['hair'], v=14)
        cone("%s_Tail3_%d" % (tag, sx), 0.025, 0.046, 0.34, (0.282 * sx, -0.245 + o, 1.05),
             rot=(math.radians(6), 0, math.radians(-4 * sx)), m=c['hair'], v=14)
        cone("%s_Tail4_%d" % (tag, sx), 0.006, 0.029, 0.26, (0.296 * sx, -0.222 + o, 0.76),
             rot=(math.radians(16), 0, math.radians(-3 * sx)), m=c['hair'], v=12)
    # ---------- 重炮（右侧斜扛） ----------
    tilt = math.radians(-82)
    tz = math.radians(-18)
    bx, by, bz = 0.30, -0.04, 1.30
    dx, dy, dz = 0.306, 0.940, 0.139

    def along(k):
        return (bx + dx * k, by + dy * k, bz + dz * k)

    cube("%s_CN_Grip" % tag, (0.085, 0.24, 0.085), along(0.10), rot=(tilt, 0, tz), m=c['dark'])
    cube("%s_CN_Stock" % tag, (0.10, 0.16, 0.13), along(-0.20), rot=(tilt, 0, tz), m=c['dark'])
    cone("%s_CN_Drum" % tag, 0.102, 0.102, 0.26, along(-0.37), rot=(tilt, 0, tz), m=c['dark'], v=24)
    torus("%s_CN_DrumRing" % tag, 0.104, 0.015, along(-0.245), rot=(tilt, 0, tz), m=c['glow'], maj=28, minr=8)
    cone("%s_CN_Body" % tag, 0.110, 0.104, 0.34, along(0.06), rot=(tilt, 0, tz), m=c['plate'], v=28)
    cone("%s_CN_Barrel" % tag, 0.080, 0.072, 0.60, along(0.56), rot=(tilt, 0, tz), m=c['plate'], v=28)
    for k, rr in ((0.32, 0.098), (0.62, 0.088), (0.86, 0.080)):
        torus("%s_CN_Band_%d" % (tag, int(k * 100)), rr, 0.017, along(k),
              rot=(tilt, 0, tz), m=c['glow'], maj=28, minr=10)
    cone("%s_CN_Muzzle" % tag, 0.124, 0.096, 0.16, along(0.95), rot=(tilt, 0, tz), m=c['plate'], v=28)
    torus("%s_CN_MuzzleRing" % tag, 0.122, 0.019, along(1.03), rot=(tilt, 0, tz), m=c['glow'], maj=32, minr=10)
    cone("%s_CN_Bore" % tag, 0.082, 0.082, 0.02, along(1.055), rot=(tilt, 0, tz), m=c['dark'], v=24)
    ico("%s_CN_Core" % tag, 0.044, along(0.10), sub=3, m=c['glow'])
    torus("%s_CN_CoreRing" % tag, 0.060, 0.011, along(0.10), rot=(tilt, 0, tz), m=c['glow'], maj=24, minr=8)
    cone("%s_CN_Scope" % tag, 0.030, 0.030, 0.17, along(0.20), rot=(tilt, 0, tz), m=c['dark'], v=16)
    for sx in (-1, 1):
        cube("%s_CN_SideFin_%d" % (tag, sx), (0.018, 0.20, 0.09), along(0.14), rot=(tilt, 0, tz), m=c['plate'])


def skirt(tag, c, o, bulk=1.0):
    cone("%s_Skirt" % tag, 0.27 * bulk, 0.20 * bulk, 0.30, (0, 0.01 + o, 0.99), m=c['cloth'], v=14)


def goggles(tag, c, o):
    cube("%s_Goggle" % tag, (0.26, 0.07, 0.07), (0, 0.16 + o, 2.06), m=c['glow'])


WEAPONS = {
    'staff': weapon_staff, 'blades': weapon_blades, 'shield': weapon_shield,
    'bow': weapon_bow, 'hammer': weapon_hammer, 'daggers': weapon_daggers,
    'chime': weapon_chime, 'gauntlet': weapon_gauntlet, 'cannon': weapon_cannon,
}


# ==================== 名册配置 ====================
ROSTER = [
    dict(tag='zg', name='脉导·逐光', role='星辉法师',
         colors=dict(cloth=(0.09, 0.24, 0.50), plate=(0.16, 0.40, 0.68), glow=(0.45, 0.85, 1.00), dark=(0.03, 0.07, 0.14)),
         weapon='staff', head='visor', crown=True, bulk=1.0, leg=1.0),

    dict(tag='sy', name='荧猎·碎萤', role='荧火刺客',
         colors=dict(cloth=(0.34, 0.07, 0.09), plate=(0.42, 0.09, 0.10), glow=(1.00, 0.40, 0.10), dark=(0.08, 0.04, 0.04)),
         weapon='blades', head='beast', lean=16, bulk=0.95, leg=0.96, hunch=0.06),

    dict(tag='yb', name='砚星·守碑', role='星碑重卫',
         colors=dict(cloth=(0.20, 0.22, 0.25), plate=(0.36, 0.42, 0.46), glow=(0.55, 0.92, 1.00), dark=(0.07, 0.08, 0.09)),
         weapon='shield', head='stone', bulk=1.35, leg=0.92),

    dict(tag='xy', name='弦月·引潮', role='潮汐弓手',
         colors=dict(cloth=(0.14, 0.26, 0.42), plate=(0.55, 0.72, 0.86), glow=(0.60, 0.95, 0.98), dark=(0.05, 0.09, 0.16)),
         weapon='bow', head='hood', bulk=0.92, leg=1.02),

    dict(tag='rl', name='熔律·铸心', role='星炉战匠',
         colors=dict(cloth=(0.30, 0.15, 0.06), plate=(0.62, 0.44, 0.16), glow=(1.00, 0.62, 0.14), dark=(0.10, 0.06, 0.04)),
         weapon='hammer', head='stone', bulk=1.22, leg=0.98),

    dict(tag='yz', name='影篆·缄言', role='篆文影刺',
         colors=dict(cloth=(0.16, 0.10, 0.26), plate=(0.30, 0.20, 0.44), glow=(0.72, 0.52, 1.00), dark=(0.05, 0.03, 0.09)),
         weapon='daggers', head='hood', bulk=0.90, leg=1.0),

    dict(tag='cm', name='潮鸣·鼓澜', role='律动咏者',
         colors=dict(cloth=(0.07, 0.28, 0.26), plate=(0.22, 0.56, 0.52), glow=(0.42, 1.00, 0.82), dark=(0.03, 0.10, 0.10)),
         weapon='chime', head='visor', crown=True, bulk=0.95, leg=1.0),

    dict(tag='pz', name='磐枢·载岳', role='山岳载者',
         colors=dict(cloth=(0.26, 0.20, 0.13), plate=(0.46, 0.38, 0.26), glow=(1.00, 0.80, 0.35), dark=(0.09, 0.07, 0.05)),
         weapon='gauntlet', head='stone', bulk=1.42, leg=0.90),

    # 致敬造型：火炮大小姐（高精度版：分层辫发 + 粉白护甲 + 多段重炮）
    dict(tag='ssx', name='火炮·孙尚香（致敬版）', role='重炮射手',
         colors=dict(cloth=(0.86, 0.36, 0.54), plate=(0.94, 0.92, 0.95), glow=(1.00, 0.76, 0.32),
                     dark=(0.10, 0.06, 0.10), hair=(0.96, 0.56, 0.70), skin=(0.99, 0.84, 0.78)),
         weapon='cannon', head='cute', twintail=True, skirt=True, coat=True, boots=True,
         detail=True, bulk=0.86, leg=1.06),
]

SKINS = [
    dict(tag='zg_frost', base='zg', name='逐光·霜夜',
         colors=dict(cloth=(0.12, 0.18, 0.30), plate=(0.62, 0.76, 0.92), glow=(0.75, 0.95, 1.00), dark=(0.05, 0.08, 0.14))),
    dict(tag='sy_ember', base='sy', name='碎萤·赤潮',
         colors=dict(cloth=(0.22, 0.04, 0.10), plate=(0.72, 0.16, 0.22), glow=(1.00, 0.72, 0.25), dark=(0.06, 0.02, 0.04))),
]


def build(spec, offset_x=0.0, materials=None):
    c = materials or {
        'cloth': mat(spec['tag'], 'cloth', spec['colors']['cloth'], 0.20),
        'plate': mat(spec['tag'], 'plate', spec['colors']['plate'], 0.60),
        'glow': mat(spec['tag'], 'glow', spec['colors']['glow'], 0.30, emit=1.5),
        'dark': mat(spec['tag'], 'dark', spec['colors']['dark'], 0.30),
    }
    if 'hair' in spec['colors'] and 'hair' not in c:
        c['hair'] = mat(spec['tag'], 'hair', spec['colors']['hair'], 0.15)
    if 'skin' in spec['colors'] and 'skin' not in c:
        c['skin'] = mat(spec['tag'], 'skin', spec['colors']['skin'], 0.05)
    tag = spec['tag']
    bulk = spec.get('bulk', 1.0)
    leg = spec.get('leg', 1.0)
    lean = spec.get('lean', 0)
    before = set(bpy.context.scene.objects.keys())
    o = spec.get('hunch', 0) + offset_x * 0  # 前倾体现在躯干旋转
    if spec.get('detail'):
        ssx_detail(tag, c, 0)
    else:
        w = torso(tag, c, 0, bulk=bulk, lean=lean)
        arms(tag, c, w, 0, bulk=bulk)
        legs(tag, c, 0, bulk=bulk, leg_len=leg)
        head(tag, c, 0, kind=spec.get('head', 'visor'))
        if spec.get('crown'):
            crown(tag, c, 0)
        if spec.get('twintail'):
            hair_twintail(tag, c, 0)
        if spec.get('goggles'):
            goggles(tag, c, 0)
        if spec.get('coat'):
            coat_tails(tag, c, 0, bulk=bulk)
            belt_gold(tag, c, 0)
        if spec.get('boots'):
            boots_trim(tag, c, 0, bulk=bulk)
        if spec.get('skirt'):
            skirt(tag, c, 0, bulk=bulk)
        WEAPONS[spec['weapon']](tag, c, 0)
    # 仅平移本次新建的物体
    if offset_x:
        for ob in bpy.context.scene.objects:
            if ob.name not in before and ob.type == 'MESH':
                ob.location.x += offset_x
    return c


def export(tag):
    # 关键：新建物体的 matrix_world 是惰性更新的，先刷新再导出，否则最后一个物体的缩放不会生效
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
            v.extend([round(co.x, 4), round(co.y, 4), round(co.z, 4)])
        for lt in me.loop_triangles:
            idx.extend([lt.vertices[0], lt.vertices[1], lt.vertices[2]])
        color, emissive = [0.8, 0.8, 0.8], [0, 0, 0]
        m0 = me.materials[0] if me.materials else None
        if m0 and m0.use_nodes:
            b = next((n for n in m0.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b:
                cc = b.inputs["Base Color"].default_value
                color = [round(cc[0], 3), round(cc[1], 3), round(cc[2], 3)]
                es = b.inputs["Emission Strength"].default_value
                if es > 0:
                    ec = b.inputs["Emission Color"].default_value
                    emissive = [round(ec[0], 3), round(ec[1], 3), round(ec[2], 3), round(min(es, 3), 2)]
        parts.append({"n": ob.name, "v": v, "i": idx, "c": color, "e": emissive})
    path = os.path.join(OUT_DIR, "hero_%s.json" % tag)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"tag": tag, "parts": parts}, f, separators=(",", ":"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "hero_%s.glb" % tag),
                              export_format='GLB', use_selection=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "hero_%s.blend" % tag))
    print("EXPORT_OK", tag, "parts=", len(parts), "tris=", sum(len(p["i"]) // 3 for p in parts))


# ==================== 逐个导出 ====================
for spec in ROSTER:
    clear_scene()
    build(spec)
    export(spec['tag'])

for sk in SKINS:
    base = next(s for s in ROSTER if s['tag'] == sk['base'])
    merged = dict(base)
    merged['tag'] = sk['tag']
    merged['colors'] = sk['colors']
    merged['name'] = sk['name']
    clear_scene()
    build(merged)
    export(sk['tag'])

print("ALL_EXPORTED")
