"""Contrato entre a suíte e uma ferramenta."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

from ..core.remote_manifest import Manifest
from ..core.settings import ToolStore
from ..gamedata.repository import GameData


@dataclass
class ToolContext:
    tool_id: str
    game: GameData
    store: ToolStore  # ajustes só desta ferramenta (tools.<id> no settings.json)
    language: Callable[[], str]
    manifest: Callable[[], Manifest]  # tool_config e funções desligadas
    emit: Callable[[str, Any], None]  # evento para o front: "<tool_id>:<nome>"

    def config(self) -> dict:
        """Ajustes remotos desta ferramenta (``tool_config.<id>`` do manifesto)."""
        return dict(self.manifest().tool_config.get(self.tool_id, {}))

    def is_disabled(self, feature: str = "") -> bool:
        name = f"{self.tool_id}.{feature}" if feature else self.tool_id
        return self.manifest().is_disabled(name)


class Tool(Protocol):
    id: str

    def methods(self) -> dict[str, Callable[..., Any]]:
        """Métodos chamáveis pelo front: ``invoke("<id>", "<método>", args)``."""
        ...
