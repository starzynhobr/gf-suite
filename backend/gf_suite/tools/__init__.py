"""Ferramentas da suíte: cada uma vive no seu pacote e se registra aqui.

Para criar uma ferramenta nova (ex.: calculadora de dano):

1. ``backend/gf_suite/tools/dano/__init__.py`` com ``create(context) -> Tool``;
2. acrescentar o módulo em ``TOOL_MODULES`` abaixo;
3. no front, ``frontend/src/tools/dano/`` com o ``ToolDefinition`` e registrar em
   ``frontend/src/tools/registry.ts``.

A ferramenta só conversa com o resto pela ``ToolContext`` (dados do jogo, ajustes
próprios, manifesto, eventos). O manifesto remoto pode desligá-la pelo id.
"""

from __future__ import annotations

from importlib import import_module

from .base import Tool, ToolContext

TOOL_MODULES = ("gf_suite.tools.craft",)


def create_all(context_for) -> dict[str, Tool]:
    """``context_for(tool_id)`` monta a ``ToolContext`` de cada ferramenta."""
    tools: dict[str, Tool] = {}
    for module_name in TOOL_MODULES:
        module = import_module(module_name)
        tool = module.create(context_for(module.TOOL_ID))
        tools[tool.id] = tool
    return tools


__all__ = ["TOOL_MODULES", "Tool", "ToolContext", "create_all"]
