"""Serve o build da interface num navegador comum, com a ponte Python por HTTP.

Para testar a interface com Playwright/Chrome sem a janela do pywebview:

    .venv\\Scripts\\python.exe scripts\\browser_bridge.py   →  http://127.0.0.1:5199

Injeta um ``window.pywebview.api.invoke`` que faz POST em /__invoke e chama o mesmo
``Bridge.invoke`` do app. Só escuta em 127.0.0.1. Ferramenta de desenvolvimento: não vai no instalador.
"""

from __future__ import annotations

import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from gf_suite.bridge import Bridge  # noqa: E402
from gf_suite.core import paths  # noqa: E402
from gf_suite.services import Services  # noqa: E402

SHIM = b"""<script>
window.pywebview = { api: { invoke: (ns, method, args) =>
  fetch('/__invoke', { method: 'POST', body: JSON.stringify([ns, method, args]) }).then((r) => r.json()) } };
setTimeout(() => window.dispatchEvent(new Event('pywebviewready')), 0);
</script>"""

bridge = Bridge(Services(offline=True, dev=True))  # dev: folhas de ícones como data URL (página http)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(paths.WEB_DIST), **kwargs)

    def log_message(self, *args):  # silencioso
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html") or self.path.startswith("/#"):
            html = (paths.WEB_DIST / "index.html").read_bytes().replace(b"<head>", b"<head>" + SHIM, 1)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/__invoke":
            self.send_error(404)
            return
        namespace, method, args = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        body = json.dumps(bridge.invoke(namespace, method, args)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5199
    print(f"http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
