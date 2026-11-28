"""Pastas do aplicativo: dados do usuário, cache e recursos embutidos."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from ..meta import APP_ID

PACKAGE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = PACKAGE_DIR / "assets"
WEB_DIST = PACKAGE_DIR / "web_dist"


def _base(env: str, fallback: Path) -> Path:
    value = os.environ.get(env)
    return Path(value) if value else fallback


def data_dir() -> Path:
    """%APPDATA%\\STZ\\gf-suite: ajustes e planos salvos (vão junto num backup)."""
    override = os.environ.get("GF_SUITE_DATA")
    if override:
        return Path(override)
    root = _base("APPDATA", Path.home() / "AppData" / "Roaming") if sys.platform == "win32" else Path.home() / ".config"
    return root / "STZ" / APP_ID


def cache_dir() -> Path:
    """%LOCALAPPDATA%\\STZ\\gf-suite\\cache: pode ser apagado a qualquer hora."""
    override = os.environ.get("GF_SUITE_CACHE")
    if override:
        return Path(override)
    root = _base("LOCALAPPDATA", Path.home() / "AppData" / "Local") if sys.platform == "win32" else Path.home() / ".cache"
    return root / "STZ" / APP_ID / "cache"
