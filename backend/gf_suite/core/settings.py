"""Ajustes do usuário num JSON (``settings.json`` na pasta de dados).

Chaves da suíte ficam na raiz; cada ferramenta guarda o que quiser em
``tools.<id>`` pelo ``ToolStore`` (um dono por chave, como os módulos da API).
Gravação atômica: escreve num temporário e troca, para um fechamento no meio
não deixar o arquivo pela metade.
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any

from . import paths

DEFAULTS: dict[str, Any] = {
    "language": "pt-BR",
    "theme": "dark",
    "beta_channel": None,  # None: segue a versão instalada (beta instalada → canal beta)
    "auto_update_check": True,
    "last_update_check": 0.0,
    "skipped_update_version": "",
    "manifest_seen": [],
    "contributors_rev": None,
    "contributors_cache": None,
    "tools": {},
}


class Settings:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or paths.data_dir() / "settings.json"
        self._lock = threading.RLock()
        self._data: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raw = {}
        self._data = raw if isinstance(raw, dict) else {}

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            if key in self._data:
                return self._data[key]
            return DEFAULTS.get(key, default) if default is None else default

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._data[key] = value
            self._save()

    def update(self, values: dict[str, Any]) -> None:
        with self._lock:
            self._data.update(values)
            self._save()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {**DEFAULTS, **self._data}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, self.path)

    def tool(self, tool_id: str) -> ToolStore:
        return ToolStore(self, tool_id)


class ToolStore:
    """Área de uma ferramenta dentro dos ajustes: ``tools.<id>.<chave>``."""

    def __init__(self, settings: Settings, tool_id: str) -> None:
        self._settings = settings
        self._id = tool_id

    def _all(self) -> dict[str, Any]:
        tools = self._settings.get("tools") or {}
        value = tools.get(self._id)
        return dict(value) if isinstance(value, dict) else {}

    def get(self, key: str, default: Any = None) -> Any:
        return self._all().get(key, default)

    def set(self, key: str, value: Any) -> None:
        with self._settings._lock:
            tools = dict(self._settings.get("tools") or {})
            mine = self._all()
            mine[key] = value
            tools[self._id] = mine
            self._settings.set("tools", tools)
