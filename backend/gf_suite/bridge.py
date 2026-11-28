"""Ponte front ↔ Python (pywebview ``js_api``).

Um único ponto de entrada: ``invoke(namespace, método, args)``. O namespace é uma área da
suíte (``app``, ``game``, ``updates``…) ou o id de uma ferramenta (``craft``). A resposta é
sempre ``{"ok": true, "data": …}`` ou ``{"ok": false, "error": {"code", "message"}}``, para o
front tratar erros sem depender de como o pywebview converte exceções.

Python → front: ``emit(evento, dados)`` chama ``window.__gfs.emit`` no JavaScript.
"""

from __future__ import annotations

import json
import logging
import traceback
from typing import Any

from .api import CORE_NAMESPACES
from .gamedata.repository import GameDataError
from .services import Services
from .tools import ToolContext, create_all

log = logging.getLogger("gf_suite.bridge")


class Bridge:
    """Os atributos públicos viram ``window.pywebview.api.*``: só ``invoke`` deve ser público."""

    def __init__(self, services: Services) -> None:
        self._services = services
        self._window: Any = None
        self._namespaces: dict[str, dict] = {name: cls(services).methods() for name, cls in CORE_NAMESPACES.items()}
        self._tools = create_all(self._context_for)
        for tool_id, tool in self._tools.items():
            self._namespaces[tool_id] = tool.methods()
        services.bind_emitter(self._emit)

    def _context_for(self, tool_id: str) -> ToolContext:
        s = self._services
        return ToolContext(
            tool_id=tool_id,
            game=s.game,
            store=s.settings.tool(tool_id),
            language=s.language,
            manifest=s.manifest,
            emit=lambda event, payload: self._emit(f"{tool_id}:{event}", payload),
        )

    def _attach(self, window: Any) -> None:
        self._window = window
        self._services.window = window

    def _emit(self, event: str, payload: Any = None) -> None:
        if self._window is not None:
            self._window.evaluate_js(f"window.__gfs && window.__gfs.emit({json.dumps(event)}, {json.dumps(payload)})")

    def invoke(self, namespace: str, method: str, args: Any = None) -> dict:
        handler = self._namespaces.get(namespace, {}).get(method)
        if handler is None:
            return {"ok": False, "error": {"code": "unknown_method", "message": f"{namespace}.{method}"}}
        if namespace in self._tools and self._services.manifest().is_disabled(namespace):
            return {"ok": False, "error": {"code": "disabled", "message": namespace}}
        try:
            if args is None:
                data = handler()
            elif isinstance(args, list):
                data = handler(*args)
            else:
                data = handler(args)
            return {"ok": True, "data": data}
        except GameDataError as exc:
            return {"ok": False, "error": {"code": str(exc), "message": str(exc)}}
        except Exception as exc:  # noqa: BLE001 - qualquer erro vira resposta, a janela segue viva
            log.error("invoke %s.%s falhou\n%s", namespace, method, traceback.format_exc())
            return {"ok": False, "error": {"code": type(exc).__name__, "message": str(exc)}}
