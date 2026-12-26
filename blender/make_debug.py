# -*- coding: utf-8 -*-
"""生成带错误捕获的调试副本，用 --dump-dom 读取运行时报错"""
import os
ROOT = r"d:\AI编程\开发游戏软件\game"
src = open(os.path.join(ROOT, "star3d.html"), encoding="utf-8").read()

probe = """<script>
window.__ERRS = [];
function __rec(msg) {
  window.__ERRS.push(String(msg));
  var d = document.getElementById('__errbox');
  if (!d) { d = document.createElement('pre'); d.id = '__errbox'; d.style.cssText='position:fixed;top:0;left:0;z-index:99999;color:#f00;background:#000;font-size:12px;max-width:100%;white-space:pre-wrap'; document.body ? document.body.appendChild(d) : 0; }
  if (d) d.textContent = window.__ERRS.join('\\n---\\n');
}
window.onerror = function(m, s, l, c, e) { __rec('ONERROR ' + m + ' @' + l + ':' + c); };
window.addEventListener('unhandledrejection', function(ev) { __rec('REJECT ' + ev.reason); });
window.addEventListener('DOMContentLoaded', function() {
  var d = document.createElement('pre'); d.id = '__errbox'; d.style.cssText='position:fixed;top:0;left:0;z-index:99999;color:#f00;background:#000;font-size:12px;max-width:100%;white-space:pre-wrap';
  document.body.appendChild(d);
  setTimeout(function(){ __rec('TICK ' + (window.__ticks||0)); }, 3000);
});
</script>"""

out = src.replace("<head>", "<head>\n" + probe, 1)
# 统计主循环执行次数，判断是否抛异常
out = out.replace("function updateHUD() {", "window.__ticks = (window.__ticks||0) + 1;\nfunction updateHUD() {", 1)
dbg = os.path.join(ROOT, "debug_run.html")
open(dbg, "w", encoding="utf-8").write(out)
print("DEBUG_OK", dbg)
