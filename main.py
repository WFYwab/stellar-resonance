# -*- coding: utf-8 -*-
"""星枢共振 - 桌面启动器
使用内置 HTTP 服务器 + 系统默认浏览器打开游戏，确保最大兼容性。
"""
import os
import sys
import threading
import time
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler


def get_base_dir():
    """获取资源目录（兼容打包后和开发环境）"""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args, **kwargs):
        pass  # 静默日志


def main():
    base_dir = get_base_dir()
    os.chdir(base_dir)

    # 启动本地 HTTP 服务器（随机端口）
    httpd = HTTPServer(('127.0.0.1', 0), QuietHandler)
    port = httpd.server_address[1]
    url = f'http://127.0.0.1:{port}/index3d.html'

    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    # 打开浏览器
    time.sleep(0.3)
    webbrowser.open(url)

    # 保持进程运行
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        httpd.shutdown()


if __name__ == '__main__':
    main()
