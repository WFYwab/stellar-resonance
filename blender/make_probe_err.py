# -*- coding: utf-8 -*-
"""抓取页面运行时错误"""
import sys, os
ROOT = r"d:\AI编程\开发游戏软件\game"
src = open(os.path.join(ROOT, "star3d.html"), encoding="utf-8").read()

catcher = """<pre id="__err" style="position:fixed;left:0;top:0;z-index:99999;color:#f66;background:#000;font-size:12px;white-space:pre-wrap;max-width:1200px"></pre>
<script>
window.__errs = [];
window.onerror = function (m, s, l, c, e) {
  window.__errs.push('ERR: ' + m + ' @line ' + l + ':' + c);
  document.getElementById('__err').textContent = window.__errs.join('\\n');
};
window.addEventListener('unhandledrejection', function (ev) {
  window.__errs.push('REJ: ' + ev.reason);
});
</script>
"""
out = src.replace("<body>", "<body>" + catcher, 1)
open(os.path.join(ROOT, "probe_err.html"), "w", encoding="utf-8").write(out)
print("OK")
