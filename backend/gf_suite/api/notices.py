"""Avisos do manifesto remoto e funções desligadas."""

from __future__ import annotations

from .. import __version__
from ..core.remote_manifest import MESSAGES_PER_START
from ..services import Services


class NoticesApi:
    def __init__(self, services: Services) -> None:
        self._s = services

    def methods(self) -> dict:
        return {"startup": self.startup, "seen": self.seen}

    def startup(self) -> dict:
        manifest = self._s.manifest()
        seen = set(self._s.settings.get("manifest_seen") or [])
        messages = manifest.messages_for(__version__, beta=self._s.beta_enabled(), seen=seen)[:MESSAGES_PER_START]
        return {
            "loaded": self._s.manifest_loaded.is_set(),
            "needs_update": manifest.needs_update(__version__),
            "min_version": manifest.min_version,
            "disabled": sorted(manifest.disabled_features),
            "messages": [
                {"id": m.id, "level": m.level, "text": m.text(self._s.language()), "url": m.url} for m in messages
            ],
        }

    def seen(self, message_id: str) -> None:
        seen = list(self._s.settings.get("manifest_seen") or [])
        if isinstance(message_id, str) and message_id not in seen:
            seen.append(message_id)
            self._s.settings.set("manifest_seen", seen[-200:])
