"""Calculadora de craft: escolhe equipamentos, mostra a receita completa e soma os materiais."""

from __future__ import annotations

from .api import CraftTool

TOOL_ID = "craft"


def create(context) -> CraftTool:
    return CraftTool(context)
