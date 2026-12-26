# -*- coding: utf-8 -*-
"""星枢共振 原创英雄建模（第二版：修正比例与材质发光强度）"""
import bpy, math, json, os
from mathutils import Vector

OUT_DIR = r"d:\AI编程\开发游戏软件\game\models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for b in list(block):
            if b.users == 0:
                block.remove(b)


def mat(name, rgb, metal=0.1, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = 0.38
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def finish(o, name, material, smooth=True):
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cone(name, r_bottom, r_top, depth, loc, rot=(0, 0, 0), material=None, verts=14, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r_bottom, radius2=r_top,
                                    depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.active_object, name, material, smooth)


def cube(name, size, loc, rot=(0, 0, 0), material=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    return finish(o, name, material, smooth=False)


def sphere(name, r, loc, scale=(1, 1, 1), material=None, seg=16, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg,
                                         ring_count=max(8, seg // 2))
    o = bpy.context.active_object
    o.scale = scale
    return finish(o, name, material, smooth)


def ico(name, r, loc, sub=1, material=None, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=sub, location=loc)
    return finish(bpy.context.active_object, name, material, smooth)


# ---------------- 脉导·逐光 ----------------
def build_zhuguang():
    clear_scene()
    cloth = mat("ZG_Cloth", (0.09, 0.24, 0.50), metal=0.15)
    plate = mat("ZG_Plate", (0.16, 0.40, 0.68), metal=0.65)
    glow = mat("ZG_Glow", (0.45, 0.85, 1.00), metal=0.30, emit=1.6)
    dark = mat("ZG_Dark", (0.03, 0.07, 0.14), metal=0.25)

    # 骨盆 / 躯干 / 胸甲
    cube("ZG_Pelvis", (0.32, 0.22, 0.20), (0, 0, 1.03), material=cloth)
    cone("ZG_Torso", 0.27, 0.33, 0.62, (0, 0, 1.38), material=cloth)
    cube("ZG_Chest", (0.42, 0.24, 0.26), (0, 0, 1.60), material=plate)
    sphere("ZG_Core", 0.105, (0, 0.13, 1.62), material=glow)
    # 肩甲 + 手臂
    for sx in (-1, 1):
        sphere("ZG_Shoulder_%d" % sx, 0.145, (0.29 * sx, 0, 1.66), material=plate)
        cone("ZG_UpperArm_%d" % sx, 0.075, 0.09, 0.40, (0.34 * sx, 0, 1.40),
             rot=(0, math.radians(-6 * sx), 0), material=dark)
        cone("ZG_Forearm_%d" % sx, 0.065, 0.085, 0.38, (0.37 * sx, 0.02, 1.04),
             rot=(math.radians(-6), 0, math.radians(-4 * sx)), material=plate)
        ico("ZG_Hand_%d" % sx, 0.085, (0.39 * sx, 0.06, 0.83), sub=1, material=dark)
        # 腿
        cone("ZG_Thigh_%d" % sx, 0.10, 0.135, 0.46, (0.145 * sx, 0, 0.78), material=dark)
        cone("ZG_Shin_%d" % sx, 0.075, 0.10, 0.44, (0.15 * sx, 0.01, 0.34), material=plate)
        cube("ZG_Foot_%d" % sx, (0.16, 0.28, 0.09), (0.15 * sx, 0.06, 0.10), material=dark)
    # 颈 / 头 / 面罩
    cone("ZG_Neck", 0.065, 0.065, 0.10, (0, 0, 1.80), material=dark)
    ico("ZG_Head", 0.185, (0, 0, 1.96), sub=2, material=plate)
    cube("ZG_Visor", (0.24, 0.05, 0.055), (0, 0.155, 1.97), material=glow)
    # 头顶悬浮星枢冠（三片竖立尖晶）
    for i, ang in enumerate((0, 120, 240)):
        a = math.radians(ang)
        cone("ZG_Crown_%d" % i, 0.055, 0.005, 0.30,
             (0.20 * math.sin(a), 0.20 * math.cos(a), 2.20),
             rot=(math.radians(14 * math.cos(a)), math.radians(-14 * math.sin(a)), 0),
             material=glow, verts=4, smooth=False)
    # 导脉杖
    cone("ZG_Staff", 0.028, 0.028, 2.00, (0.52, 0.10, 1.42), material=dark)
    ico("ZG_StaffTip", 0.095, (0.52, 0.10, 2.44), sub=1, material=glow)
    return "zg"


# ---------------- 荧猎·碎萤 ----------------
def build_suiying():
    clear_scene()
    shell = mat("SY_Shell", (0.34, 0.07, 0.09), metal=0.30)
    ember = mat("SY_Ember", (1.00, 0.40, 0.10), metal=0.40, emit=1.8)
    bone = mat("SY_Bone", (0.72, 0.66, 0.56), metal=0.05)
    dark = mat("SY_Dark", (0.08, 0.04, 0.04), metal=0.15)

    # 前倾躯干（猎手压低重心）
    cone("SY_Torso", 0.24, 0.34, 0.66, (0, 0.06, 1.24), rot=(math.radians(16), 0, 0), material=shell)
    sphere("SY_Back", 0.30, (0, -0.14, 1.32), scale=(1.05, 0.62, 1.10), material=dark)
    cube("SY_Pelvis", (0.28, 0.20, 0.18), (0, 0.02, 0.94), material=shell)
    # 头（低伏前伸）
    cone("SY_Neck", 0.07, 0.07, 0.12, (0, 0.22, 1.58), rot=(math.radians(40), 0, 0), material=dark)
    ico("SY_Head", 0.165, (0, 0.34, 1.68), sub=1, material=bone)
    for sx in (-1, 1):
        sphere("SY_Eye_%d" % sx, 0.052, (0.085 * sx, 0.44, 1.71), material=ember, seg=10)
    # 刃臂
    for sx in (-1, 1):
        sphere("SY_Shoulder_%d" % sx, 0.115, (0.26 * sx, 0.10, 1.42), material=dark)
        cone("SY_UpperArm_%d" % sx, 0.075, 0.095, 0.44, (0.34 * sx, 0.20, 1.24),
             rot=(math.radians(38), 0, math.radians(-12 * sx)), material=shell)
        cube("SY_Blade_%d" % sx, (0.05, 0.42, 0.12), (0.40 * sx, 0.30, 0.95),
             rot=(math.radians(24), math.radians(20 * sx), math.radians(-12 * sx)), material=ember)
        # 反关节腿
        cone("SY_Thigh_%d" % sx, 0.11, 0.145, 0.50, (0.20 * sx, -0.06, 0.68),
             rot=(math.radians(-26), 0, 0), material=shell)
        cone("SY_Shin_%d" % sx, 0.065, 0.10, 0.50, (0.21 * sx, 0.16, 0.26),
             rot=(math.radians(36), 0, 0), material=dark)
        cube("SY_Claw_%d" % sx, (0.14, 0.30, 0.075), (0.21 * sx, 0.36, 0.04), material=bone)
    # 背脊荧刺
    for i in range(3):
        cone("SY_Spike_%d" % i, 0.06 - i * 0.012, 0.004, 0.22,
             (0, -0.28 + i * 0.06, 1.52 + i * 0.18),
             rot=(math.radians(-26), 0, 0), material=ember, verts=5, smooth=False)
    return "sy"


# ---------------- 导出 ----------------
def export_json(tag):
    parts = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        me = o.data
        me.calc_loop_triangles()
        mw = o.matrix_world
        verts = []
        for v in me.vertices:
            co = mw @ v.co
            verts.extend([round(co.x, 4), round(co.y, 4), round(co.z, 4)])
        idx = []
        for lt in me.loop_triangles:
            idx.extend([lt.vertices[0], lt.vertices[1], lt.vertices[2]])
        color = [0.8, 0.8, 0.8]
        emissive = [0, 0, 0]
        if me.materials and me.materials[0] and me.materials[0].use_nodes:
            bsdf = me.materials[0].node_tree.nodes.get("Principled BSDF")
            if bsdf:
                c = bsdf.inputs["Base Color"].default_value
                color = [round(c[0], 3), round(c[1], 3), round(c[2], 3)]
                es = bsdf.inputs["Emission Strength"].default_value
                if es > 0:
                    ec = bsdf.inputs["Emission Color"].default_value
                    emissive = [round(ec[0], 3), round(ec[1], 3), round(ec[2], 3), round(min(es, 3), 2)]
        parts.append({"n": o.name, "v": verts, "i": idx, "c": color, "e": emissive})
    path = os.path.join(OUT_DIR, "hero_%s.json" % tag)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"tag": tag, "parts": parts}, f, separators=(",", ":"))
    print("JSON_OK", tag, "parts=", len(parts), "tris=", sum(len(p["i"]) // 3 for p in parts))


def export_assets(tag):
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "hero_%s.glb" % tag),
                              export_format='GLB', use_selection=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "hero_%s.blend" % tag))
    print("ASSET_OK", tag)


for builder in (build_zhuguang, build_suiying):
    t = builder()
    export_json(t)
    export_assets(t)
print("ALL_DONE")
