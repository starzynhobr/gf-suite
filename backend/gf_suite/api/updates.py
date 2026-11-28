"""Verificação e instalação de atualizações vistas pelo front.

Instalar roda numa thread: o front recebe ``updates:progress`` (baixado, total) e
``updates:installing``; o instalador fecha a suíte e a reabre ao terminar.
"""

from __future__ import annotations

import threading
import time

from .. import __version__
from ..core import release_notes, updater
from ..services import Services


class UpdatesApi:
    def __init__(self, services: Services) -> None:
        self._s = services
        self._offered: updater.UpdateInfo | None = None

    def methods(self) -> dict:
        return {"check": self.check, "install": self.install, "skip": self.skip}

    def check(self, manual: bool = False) -> dict:
        settings = self._s.settings
        if not manual:
            now = time.time()
            if self._s.offline or not settings.get("auto_update_check"):
                return {"status": "not_due"}
            if not updater.due_for_check(float(settings.get("last_update_check") or 0), now):
                return {"status": "not_due"}
            settings.set("last_update_check", now)
        include_betas = self._s.beta_enabled()
        try:
            info = updater.check_for_update(include_prereleases=include_betas)
        except updater.UpdateError as exc:
            return {"status": "error", "error": str(exc), "beta": include_betas}
        if info is None:
            return {"status": "latest", "beta": include_betas, "current": __version__}
        if not updater.should_offer(info.version, settings.get("skipped_update_version") or "", manual):
            return {"status": "skipped", "version": info.version}
        self._offered = info
        return {
            "status": "offer",
            "beta": include_betas,
            "version": info.version,
            "current": __version__,
            "page_url": info.page_url,
            "fallback_text": info.notes,
            "verified": info.sha256 is not None,
            "can_install": updater.is_installed_build(),
            **release_notes.payload(info.structured_notes, self._s.language(), __version__),
        }

    def skip(self, version: str) -> None:
        self._s.settings.set("skipped_update_version", str(version))

    def install(self, version: str) -> bool:
        info = self._offered
        if info is None or info.version != version:
            raise updater.UpdateError(f"A versão {version} não foi oferecida nesta sessão.")

        def run() -> None:
            try:
                installer = updater.download_installer(
                    info, progress=lambda done, total: self._s.emit("updates:progress", [done, total])
                )
                self._s.emit("updates:installing", version)
                updater.launch_installer(installer)
                if self._s.window is not None:
                    self._s.window.destroy()
            except updater.UpdateError as exc:
                self._s.emit("updates:error", str(exc))

        threading.Thread(target=run, name="gf-suite-update", daemon=True).start()
        return True
