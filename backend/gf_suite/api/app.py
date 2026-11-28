"""Informações do app, ajustes gerais e abertura de links."""

from __future__ import annotations

import webbrowser

from .. import __version__
from ..core import release_notes, updater
from ..core.links import allowed_link
from ..meta import APP_NAME, AUTHOR, DISCORD_URL, GITHUB_URL, SITE_URL
from ..services import Services

LANGUAGES = ("pt-BR", "en-US", "es-ES", "fr-FR")
THEMES = ("dark", "light", "violet", "pink", "crimson")


class AppApi:
    def __init__(self, services: Services) -> None:
        self._s = services

    def methods(self) -> dict:
        return {
            "info": self.info,
            "set_settings": self.set_settings,
            "open_url": self.open_url,
            "whats_new": self.whats_new,
            "release_notes": self.release_notes,
        }

    def info(self) -> dict:
        settings = self._s.settings
        return {
            "name": APP_NAME,
            "author": AUTHOR,
            "version": __version__,
            "channel": self._s.channel(),
            "dev": self._s.dev,
            "installed": updater.is_installed_build(),
            "links": {"site": SITE_URL, "github": GITHUB_URL, "discord": DISCORD_URL},
            "settings": {
                "language": self._s.language(),
                "theme": settings.get("theme") if settings.get("theme") in THEMES else "dark",
                "beta_channel": self._s.beta_enabled(),
                "auto_update_check": bool(settings.get("auto_update_check")),
            },
            "languages": list(LANGUAGES),
            "themes": list(THEMES),
        }

    def set_settings(self, patch: dict | None = None) -> dict:
        patch = patch or {}
        clean = {}
        if patch.get("language") in LANGUAGES:
            clean["language"] = patch["language"]
        if patch.get("theme") in THEMES:
            clean["theme"] = patch["theme"]
        if isinstance(patch.get("beta_channel"), bool):
            clean["beta_channel"] = patch["beta_channel"]
        if isinstance(patch.get("auto_update_check"), bool):
            clean["auto_update_check"] = patch["auto_update_check"]
        if clean:
            self._s.settings.update(clean)
        if "language" in clean:
            self._s.game.set_language(clean["language"])  # itens e classes no novo idioma
        return self.info()["settings"]

    def open_url(self, url: str) -> bool:
        safe = allowed_link(url) or (url if url.startswith("https://github.com/") else None)
        if safe is None:
            return False
        webbrowser.open(safe)
        return True

    def whats_new(self) -> dict | None:
        """Novidades da versão instalada, uma vez depois de atualizar."""
        last = self._s.settings.get("last_seen_version")
        if last == __version__:
            return None
        self._s.settings.set("last_seen_version", __version__)
        if not last:
            return None  # primeira instalação: nada de "novidades"
        notes = release_notes.bundled()
        return release_notes.payload(notes, self._s.language(), last)

    def release_notes(self) -> dict:
        return release_notes.payload(release_notes.bundled(), self._s.language(), None)
