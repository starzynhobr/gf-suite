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


# Launcher.ini [Config] Language → idioma da suíte
LAUNCHER_LANGUAGES = {"pt": "pt-BR", "en": "en-US", "es": "es-ES", "fr": "fr-FR"}


def client_language(game_dir: Path | str) -> str | None:
    """Idioma dos textos do cliente (o launcher troca data/Translate inteiro ao mudar)."""
    import configparser

    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read(Path(game_dir) / "Launcher.ini", encoding="utf-8-sig")
    except (OSError, configparser.Error):
        return None
    code = parser.get("Config", "Language", fallback="").strip().lower()
    return LAUNCHER_LANGUAGES.get(code)
