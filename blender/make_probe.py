# -*- coding: utf-8 -*-
"""生成探针页：在游戏加载后采样 groundAt，验证第三层可站立"""
import os
ROOT = r"d:\AI编程\开发游戏软件\game"
src = open(os.path.join(ROOT, "star3d.html"), encoding="utf-8").read()

probe = """
<pre id="__probe" style="position:fixed;left:0;top:0;z-index:99999;color:#0f0;background:#000;font-size:13px;white-space:pre"></pre>
<script>
setTimeout(function () {
  var out = [];
  function g(x, z, tag) {
    var v = groundAt(x, z, 1000);
    out.push(tag + ' (' + x + ',' + z + ') = ' + (Math.round(v * 100) / 100));
  }
  g(16, 0, 'skyE');
  g(0, 0, 'skyMid');
  g(-16, 0, 'skyW');
  g(22, -9, 'bridge_T3_skyE');
  g(8, 0, 'bridge_E_mid');
  g(-8, 0, 'bridge_mid_W');
  g(-9, -12, 'bridge_T2_skyW');
  g(-58, 0, 'allyBase');
  g(28, -18, 'T3');
  g(0, 0, 'x');
  var el = document.getElementById('__probe');
  el.textContent = out.join('\\n');
  document.title = 'PROBE_DONE';
}, 1500);
</script>
"""

out = src.replace("</body>", probe + "</body>", 1)
p = os.path.join(ROOT, "probe_sky.html")
open(p, "w", encoding="utf-8").write(out)
print("PROBE_WRITTEN", p)
