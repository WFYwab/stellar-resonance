# -*- coding: utf-8 -*-
"""模拟探针：手动推进 update() 若干帧，验证 5v5 战场逻辑（不依赖渲染帧率）"""
import os
ROOT = r"d:\AI编程\开发游戏软件\game"
src = open(os.path.join(ROOT, "star3d.html"), encoding="utf-8").read()

probe = """
<pre id="__sim" style="position:fixed;left:0;top:0;z-index:99999;color:#0f0;background:#000;font-size:12px;white-space:pre-wrap"></pre>
<script>
setTimeout(function () {
  function snap() {
    return heroes.map(function (h) {
      return h.def.name + '|' + h.team + '|' + h.pos.x.toFixed(1) + ',' + h.pos.y.toFixed(1) + ',' + h.pos.z.toFixed(1) + '|' + Math.round(h.hp);
    });
  }
  var before = [];
  try { before = snap(); } catch (e0) { err = 'snap0:' + e0.message; }
  var err = '';
  try { for (var i = 0; i < 400; i++) update(0.05); } catch (e) { err = e.message + ' @' + (e.stack || '').split('\\n')[1]; }
  var after = snap();
  var nodeInfo = nodes.map(function (n) { return n.lane + ':' + n.owner + ':' + Math.round(n.capProgress); });
  document.getElementById('__sim').textContent = JSON.stringify({
    state: game.state, time: Math.round(game.time), heroes: heroes.length, err: err,
    before: before, after: after,
    nodes: nodeInfo, flows: flows.length,
    res: [Math.round(game.res.ally), Math.round(game.res.enemy)]
  }, null, 1);
}, 1500);
</script>
"""

out = src.replace("</body>", probe + "</body>", 1)
open(os.path.join(ROOT, "probe_sim.html"), "w", encoding="utf-8").write(out)
print("OK")


