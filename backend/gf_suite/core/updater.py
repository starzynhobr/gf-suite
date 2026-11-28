"""Atualização automática pelas releases do GitHub (mesmo formato do STZ GF UI).

O instalador (Inno Setup) é baixado, conferido pelo SHA-256 que o GitHub publica para
cada arquivo da release e executado em modo silencioso; ele fecha a suíte se ainda
estiver aberta e a reabre ao terminar.

Canais: estável usa ``releases/latest``; beta considera também as pre-releases.
Quem está numa beta recebe a estável correspondente, que é mais nova que as betas.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from .. import __version__
from ..meta import REPOSITORY, SETUP_PREFIX, USER_AGENT
from . import release_notes
from .versions import is_newer, is_prerelease, parse_version

LATEST_RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
RELEASES_API = f"https://api.github.com/repos/{REPOSITORY}/releases?per_page=30"
# Sem login, a API aceita 60 consultas/hora por IP; o download direto não tem limite.
LATEST_NOTES_DOWNLOAD = f"https://github.com/{REPOSITORY}/releases/latest/download/release-notes.json"
DOWNLOAD_PREFIX = f"https://github.com/{REPOSITORY}/releases/download/"
TIMEOUT_SECONDS = 15
NOTES_ASSET = "release-notes.json"
NOTES_SIZE_LIMIT = 200_000
CHECK_INTERVAL = 24 * 3600


class UpdateError(Exception):
    pass


@dataclass(frozen=True)
class UpdateInfo:
    version: str
    notes: str
    page_url: str
    asset_name: str
    asset_url: str
    sha256: str | None
    notes_url: str | None = None
    structured_notes: release_notes.ReleaseNotes | None = None


def due_for_check(last: float, now: float) -> bool:
    return not now - last < CHECK_INTERVAL


def beta_default(version: str = __version__) -> bool:
    """Uma beta instalada (ex.: baixada à mão) já fica no canal beta."""
    return is_prerelease(version)


def should_offer(version: str, skipped: str, manual: bool) -> bool:
    """A versão pulada pelo usuário só reaparece na verificação manual."""
    return manual or skipped != version


def is_installed_build() -> bool:
    """Só o executável instalado se atualiza; rodando pelo código, apenas avisa."""
    return bool(getattr(sys, "frozen", False))


def _request(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"})
    return urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS)


def release_from_json(data: dict) -> UpdateInfo | None:
    version = str(data.get("tag_name", "")).lstrip("vV")
    if not version:
        return None
    assets = {asset.get("name", ""): asset for asset in data.get("assets", []) if isinstance(asset, dict)}
    asset = assets.get(f"{SETUP_PREFIX}-{version}.exe") or assets.get(f"{SETUP_PREFIX}.exe")
    if asset is None:
        return None
    digest = str(asset.get("digest") or "")
    return UpdateInfo(
        version=version,
        notes=str(data.get("body") or ""),
        page_url=str(data.get("html_url") or f"https://github.com/{REPOSITORY}/releases/latest"),
        asset_name=str(asset["name"]),
        asset_url=str(asset["browser_download_url"]),
        sha256=digest.split(":", 1)[1].lower() if digest.startswith("sha256:") else None,
        notes_url=(assets.get(NOTES_ASSET) or {}).get("browser_download_url"),
    )


def fetch_structured_notes(info: UpdateInfo) -> release_notes.ReleaseNotes | None:
    url = info.notes_url
    if not url or not url.startswith(DOWNLOAD_PREFIX):
        return None
    try:
        with _request(url) as response:
            payload = response.read(NOTES_SIZE_LIMIT + 1)
    except OSError:
        return None
    return None if len(payload) > NOTES_SIZE_LIMIT else release_notes.parse(payload)


def _newest_release(releases: list) -> dict | None:
    candidates = [
        data for data in releases
        if isinstance(data, dict) and not data.get("draft") and release_from_json(data) is not None
    ]
    return max(candidates, key=lambda data: parse_version(str(data.get("tag_name", ""))), default=None)


def check_for_update(current: str = __version__, include_prereleases: bool = False) -> UpdateInfo | None:
    """Release mais nova que ``current``, ou None. Levanta UpdateError se falhar."""
    try:
        with _request(RELEASES_API if include_prereleases else LATEST_RELEASE_API) as response:
            data = json.load(response)
        if include_prereleases:
            data = _newest_release(data if isinstance(data, list) else [])
            if data is None:
                return None
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None  # repositório ainda sem releases
        if exc.code not in (403, 429):
            raise UpdateError(str(exc)) from exc
        return _check_without_api(current)
    except (OSError, ValueError) as exc:
        raise UpdateError(str(exc)) from exc
    info = release_from_json(data)
    if info is None or not is_newer(info.version, current):
        return None
    return replace(info, structured_notes=fetch_structured_notes(info))


def _check_without_api(current: str) -> UpdateInfo | None:
    """Plano B quando a API recusa: lê a versão do release-notes.json da última release."""
    try:
        with _request(LATEST_NOTES_DOWNLOAD) as response:
            payload = response.read(NOTES_SIZE_LIMIT + 1)
        version = str(json.loads(payload).get("version", "")).lstrip("vV")
    except (OSError, ValueError, AttributeError) as exc:
        raise UpdateError(str(exc)) from exc
    if not re.fullmatch(r"\d+(\.\d+){1,3}", version) or not is_newer(version, current):
        return None
    base = f"{DOWNLOAD_PREFIX}v{version}"
    return UpdateInfo(
        version=version,
        notes="",
        page_url=f"https://github.com/{REPOSITORY}/releases/tag/v{version}",
        asset_name=f"{SETUP_PREFIX}-{version}.exe",
        asset_url=f"{base}/{SETUP_PREFIX}-{version}.exe",
        sha256=None,  # sem a API não há o digest; o download segue só por HTTPS do GitHub
        notes_url=f"{base}/{NOTES_ASSET}",
        structured_notes=release_notes.parse(payload),
    )


def download_installer(
    info: UpdateInfo, destination_dir: Path | None = None, progress: Callable[[int, int], None] | None = None
) -> Path:
    if not info.asset_url.startswith(DOWNLOAD_PREFIX):
        raise UpdateError(f"Endereço de download inesperado: {info.asset_url}")
    folder = destination_dir or Path(tempfile.mkdtemp(prefix="gf-suite-update-"))
    target = folder / info.asset_name
    digest = hashlib.sha256()
    try:
        with _request(info.asset_url) as response, open(target, "wb") as output:
            total = int(response.headers.get("Content-Length") or 0)
            done = 0
            while chunk := response.read(256 * 1024):
                output.write(chunk)
                digest.update(chunk)
                done += len(chunk)
                if progress is not None:
                    progress(done, total)
    except OSError as exc:
        raise UpdateError(str(exc)) from exc
    if info.sha256 is not None and digest.hexdigest() != info.sha256:
        target.unlink(missing_ok=True)
        raise UpdateError("O arquivo baixado não confere com o SHA-256 publicado na release.")
    return target


def launch_installer(installer: Path) -> None:
    """Instala sem perguntas; o Inno fecha a suíte se preciso e a reabre no fim."""
    subprocess.Popen(
        [str(installer), "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS"],
        close_fds=True,
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
