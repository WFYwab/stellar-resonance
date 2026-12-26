# -*- coding: utf-8 -*-
"""把 three.js 与 Blender 导出的原创英雄模型内联进单文件游戏 HTML"""
import os
import re

ROOT = r"d:\AI编程\开发游戏软件\game"
HTML = os.path.join(ROOT, "index3d.html")
THREE = os.path.join(ROOT, "lib", "three.module.js")
MODELS = os.path.join(ROOT, "models")

html = open(HTML, encoding="utf-8").read()
three = open(THREE, encoding="utf-8").read()

# 1) three.js：export {...} -> window.THREE = {...}
m = re.search(r'export\s*\{(.*?)\};', three, re.S)
if not m:
    raise SystemExit("ERROR: three.js export block not found")
inlined = three[:m.start()] + "window.THREE = {" + m.group(1) + "};"
three_block = "<script>\n(function(){\n" + inlined + "\n})();\nconst THREE = window.THREE;"

old_script = "<script type=\"module\">\nimport * as THREE from './lib/three.module.js';"
if old_script not in html:
    raise SystemExit("ERROR: import line not found in index3d.html")
html = html.replace(old_script, three_block, 1)

# 2) 注入 Blender 模型数据（全部英雄与皮肤）
import glob
parts = []
files = sorted(glob.glob(os.path.join(MODELS, "hero_*.json")))
if not files:
    raise SystemExit("ERROR: no hero models found in " + MODELS)
for path in files:
    tag = os.path.basename(path)[5:-5]
    parts.append('"%s":%s' % (tag, open(path, encoding="utf-8").read()))
models_js = "const HERO_MODELS = {%s};" % ",".join(parts)

if "const HERO_MODELS = {};" not in html:
    raise SystemExit("ERROR: HERO_MODELS placeholder not found")
html = html.replace("const HERO_MODELS = {};", models_js, 1)

# 2.5) 注入星台战场场景资产
arena_path = os.path.join(MODELS, "arena.json")
if os.path.exists(arena_path):
    arena_js = "const ARENA_MODEL = %s;" % open(arena_path, encoding="utf-8").read()
    if "const ARENA_MODEL = null;" not in html:
        raise SystemExit("ERROR: ARENA_MODEL placeholder not found")
    html = html.replace("const ARENA_MODEL = null;", arena_js, 1)
    print("ARENA_INJECTED")

# 3) 输出
for name in ("star3d.html", "星枢共振3D.html"):
    out = os.path.join(ROOT, name)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("BUILD_OK", name, "%.1f MB" % (os.path.getsize(out) / 1024 / 1024))
