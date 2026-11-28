"""Onde está o jogo: pasta escolhida pelo usuário ou detectada nos lugares comuns."""

from __future__ import annotations

import string
import sys
from pathlib import Path

from .tables import DB_DIR

CANDIDATES = (
    r"Violet Games\Grand Fantasia Violet",
    r"Program Files (x86)\Violet Games\Grand Fantasia Violet",
    r"Program Files\Violet Games\Grand Fantasia Violet",
    r"Games\Grand Fantasia Violet",
)


def is_game_dir(path: Path | str | None) -> bool:
    if not path:
        return False
    root = Path(path)
    return (root / DB_DIR / "C_Item.ini").is_file()


def detect() -> Path | None:
    """Primeira instalação encontrada nas pastas comuns de cada unidade."""
    if sys.platform != "win32":
        return None
    for letter in string.ascii_uppercase[2:]:
        drive = Path(f"{letter}:\\")
        for candidate in CANDIDATES:
            path = drive / candidate
            if is_game_dir(path):
                return path
    return None


def resolve(saved: str | None) -> Path | None:
    if saved and is_game_dir(saved):
        return Path(saved)
    return detect()
