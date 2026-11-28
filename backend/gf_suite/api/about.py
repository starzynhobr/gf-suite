"""Cartão da pílula STZ: links oficiais e quem ajudou a construir."""

from __future__ import annotations

from .. import __version__
from ..core import contributors
from ..meta import APP_NAME, AUTHOR, DISCORD_URL, GITHUB_URL, SITE_URL
from ..services import Services


class AboutApi:
    def __init__(self, services: Services) -> None:
        self._s = services

    def methods(self) -> dict:
        return {"info": self.info}

    def info(self) -> dict:
        people = contributors.localized(contributors.load(self._s.settings), self._s.language())
        return {
            "name": APP_NAME,
            "version": __version__,
            "author": AUTHOR,
            "site": SITE_URL,
            "github": GITHUB_URL,
            "discord": DISCORD_URL,
            "contributors": people,
        }
