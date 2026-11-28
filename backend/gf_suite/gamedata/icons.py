"""Ícones dos itens no cliente: ``UI/itemicon/<ícone>.dds`` (32×32, já com a moldura de raridade).

Só o exportador do pacote lê daqui (``datapack/exporter.py``); a suíte usa as folhas do pacote.
"""

from __future__ import annotations

from pathlib import Path

ICON_DIR = Path("UI") / "itemicon"
