"""Serviços compartilhados da suíte, montados uma vez ao abrir.

``Services`` é o que a ponte e as ferramentas enxergam: ajustes, dados do jogo (pacote de
dados), manifesto remoto (carregado em segundo plano) e o canal de eventos para o front.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from . import __version__
from .core import contributors, remote_manifest, updater
from .core.settings import Settings
from .core.versions import channel_of
from .datapack import store as packs
from .gamedata.repository import GameData

Emitter = Callable[[str, Any], None]
log = logging.getLogger("gf_suite.services")


class Services:
    def __init__(self, settings: Settings | None = None, dev: bool = False, offline: bool = False, pack: Path | None = None) -> None:
        self.settings = settings or Settings()
        self.dev = dev
        self.offline = offline
        chosen = pack if pack is not None else (found[0] if (found := packs.best()) else None)
        self.game = GameData(chosen, self.language())
        self.window: Any = None
        self._emit: Emitter = lambda event, payload: None
        self._manifest = remote_manifest.EMPTY
        self.manifest_loaded = threading.Event()

    # ---- eventos ----------------------------------------------------------------------
    def bind_emitter(self, emit: Emitter) -> None:
        self._emit = emit

    def emit(self, event: str, payload: Any = None) -> None:
        self._emit(event, payload)

    # ---- preferências comuns ------------------------------------------------------------
    def language(self) -> str:
        return str(self.settings.get("language") or "pt-BR")

    def beta_enabled(self) -> bool:
        choice = self.settings.get("beta_channel")
        return updater.beta_default() if choice is None else bool(choice)

    def channel(self) -> str:
        return channel_of(__version__)

    # ---- manifesto e pacote de dados ------------------------------------------------------
    def manifest(self) -> remote_manifest.Manifest:
        return self._manifest

    def start_background(self) -> None:
        """Manifesto, contribuidores e pacote de dados novo, sem travar a abertura."""
        if self.offline:
            self.manifest_loaded.set()
            return
        threading.Thread(target=self._load_remote, name="gf-suite-remote", daemon=True).start()

    def _load_remote(self) -> None:
        manifest = remote_manifest.fetch()
        if manifest is not None:
            self._manifest = manifest
        self.manifest_loaded.set()
        self.emit("manifest:ready", None)
        if manifest is None:
            return
        if contributors.refresh(self.settings, manifest.contributors_rev):
            self.emit("about:contributors", None)
        self._update_datapack(manifest)

    def _update_datapack(self, manifest: remote_manifest.Manifest) -> None:
        remote = manifest.datapack
        if not packs.needs_download(remote, self.game.info()):
            return
        try:
            self.emit("data:downloading", remote.version)
            folder = packs.download(remote, progress=lambda done, total: self.emit("data:progress", [done, total]))
        except Exception as exc:  # noqa: BLE001 - sem rede ou pacote ruim: segue com o atual
            log.warning("pacote de dados %s não instalado: %s", remote.version, exc)
            self.emit("data:error", str(exc))
            return
        self.game.set_pack(folder)
        self.emit("data:updated", self.game.status())
