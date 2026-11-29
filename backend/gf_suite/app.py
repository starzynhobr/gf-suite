"""Entrada da suíte: ``python -m gf_suite`` (ou o GF-Suite.exe).

    --dev        usa o Vite (http://localhost:5173, hot reload) em vez do build
    --offline    não consulta manifesto nem atualizações
    --pack DIR   usa este pacote de dados (senão o mais novo instalado)
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import __version__
from .core import paths
from .meta import APP_NAME

DEV_URL = "http://localhost:5173"


def _start_url(dev: bool) -> str:
    if dev:
        return DEV_URL
    index = paths.WEB_DIST / "index.html"
    if not index.is_file():
        raise SystemExit(f"Interface não compilada: rode `npm run build` em frontend/ ({index} não existe).")
    return index.as_uri()


def _setup_logging() -> None:
    folder = paths.data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.FileHandler(folder / "gf-suite.log", encoding="utf-8"), logging.StreamHandler()],
    )


def _self_check() -> int:
    """Sem janela: monta a ponte com todas as ferramentas e lê o pacote de dados e a interface."""
    from .bridge import Bridge
    from .services import Services

    try:
        bridge = Bridge(Services(offline=True))
        status = bridge.invoke("game", "status")
        catalog = bridge.invoke("craft", "catalog", [{}])
        ok = status["ok"] and status["data"]["ready"] and catalog["ok"] and catalog["data"]["total"] > 0
        ok = ok and (paths.WEB_DIST / "index.html").is_file()
    except Exception:  # noqa: BLE001
        logging.exception("--check falhou")
        return 1
    logging.info("--check %s", "ok" if ok else "falhou")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gf-suite", description=APP_NAME)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--pack", type=Path)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--check", action="store_true", help="monta a ponte e lê os dados, sem janela (teste do build)")
    args = parser.parse_args(argv)

    _setup_logging()
    if args.check:
        return _self_check()
    import webview

    from .bridge import Bridge
    from .services import Services
    from .window import apply_window_chrome

    services = Services(dev=args.dev, offline=args.offline, pack=args.pack)
    bridge = Bridge(services)
    window = webview.create_window(
        APP_NAME, _start_url(args.dev), js_api=bridge, width=1440, height=900, min_size=(1100, 700),
        background_color="#0b0f16",
    )
    bridge._attach(window)
    window.events.shown += lambda: apply_window_chrome(window)
    services.start_background()
    webview.start(debug=args.dev, gui="edgechromium" if sys.platform == "win32" else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
