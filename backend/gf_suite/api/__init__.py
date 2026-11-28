"""Namespaces da suíte expostos ao front (``invoke("<namespace>", "<método>", args)``).

Um arquivo por área, cada um com ``methods()``. As ferramentas (``tools/``) seguem o mesmo
contrato, então a ponte trata todos iguais.
"""

from __future__ import annotations

from .about import AboutApi
from .app import AppApi
from .game import GameApi
from .notices import NoticesApi
from .updates import UpdatesApi

CORE_NAMESPACES = {
    "app": AppApi,
    "about": AboutApi,
    "game": GameApi,
    "notices": NoticesApi,
    "updates": UpdatesApi,
}

__all__ = ["CORE_NAMESPACES"]
