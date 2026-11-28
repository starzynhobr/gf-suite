"""Onde ficam os pacotes e qual usar.

- embutido: ``assets/datapack`` (vai no instalador);
- baixados: ``<dados>/datapacks/<versão>`` (pelo manifesto remoto).

Vale o de versão mais nova que passar na conferência (schema conhecido + SHA-256 de cada
arquivo). Um pacote baixado só é ativado depois de extraído e conferido por inteiro.
"""

from __future__ import annotations

import hashlib
import logging
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from pydantic import BaseModel, field_validator

from ..core import paths
from ..core.versions import parse_version
from ..meta import REPOSITORY, USER_AGENT
from . import INFO_NAME
from .loader import read_info
from .models import PackInfo

log = logging.getLogger("gf_suite.datapack")

BUNDLED = paths.ASSETS_DIR / "datapack"
DOWNLOAD_PREFIX = f"https://github.com/{REPOSITORY}/releases/download/"
MAX_ZIP = 200 * 1024 * 1024
KEEP = 2  # pacotes baixados guardados (o atual e o anterior)


class RemotePack(BaseModel):
    """``datapack`` no app-manifest.json: o pacote mais novo publicado."""

    version: str
    url: str
    sha256: str
    size: int = 0

    @field_validator("url")
    @classmethod
    def _url(cls, value: str) -> str:
        if not value.startswith(DOWNLOAD_PREFIX):
            raise ValueError("pacote só pode vir das releases do repositório")
        return value

    @field_validator("sha256")
    @classmethod
    def _sha(cls, value: str) -> str:
        value = value.lower()
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("sha256 inválido")
        return value


def downloads_dir() -> Path:
    return paths.data_dir() / "datapacks"


def verify(pack_dir: Path) -> PackInfo | None:
    """Informações do pacote se ele estiver íntegro; senão None."""
    try:
        info = read_info(pack_dir)
    except Exception:  # noqa: BLE001 - pack.json ausente ou inválido
        return None
    for name, digest in info.files.items():
        path = pack_dir / name
        try:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            return None
        if actual != digest:
            log.warning("pacote %s: %s não confere", pack_dir, name)
            return None
    return info


def candidates() -> list[Path]:
    found = [BUNDLED] if (BUNDLED / INFO_NAME).is_file() else []
    folder = downloads_dir()
    if folder.is_dir():
        found += [p for p in folder.iterdir() if (p / INFO_NAME).is_file()]
    return found


def best() -> tuple[Path, PackInfo] | None:
    """O pacote íntegro de versão mais nova."""
    valid = [(path, info) for path in candidates() if (info := verify(path))]
    if not valid:
        return None
    return max(valid, key=lambda pair: parse_version(pair[1].version))


def needs_download(remote: RemotePack | None, current: PackInfo | None) -> bool:
    if remote is None:
        return False
    return current is None or parse_version(remote.version) > parse_version(current.version)


def install_zip(zip_path: Path, version: str) -> Path:
    """Extrai, confere e ativa um pacote baixado. Levanta ValueError se não servir."""
    target = downloads_dir() / version
    downloads_dir().mkdir(parents=True, exist_ok=True)
    # Extrai ao lado (mesmo disco) para a troca final ser um rename.
    staging = Path(tempfile.mkdtemp(prefix=".staging-", dir=downloads_dir().parent))
    try:
        with zipfile.ZipFile(zip_path) as archive:
            for member in archive.infolist():
                # Só arquivos na raiz do zip, sem caminhos (nada de ../ ou subpastas).
                if member.is_dir() or "/" in member.filename or "\\" in member.filename:
                    continue
                with archive.open(member) as source, open(staging / member.filename, "wb") as out:
                    shutil.copyfileobj(source, out)
        info = verify(staging)
        if info is None or info.version != version:
            raise ValueError("pacote baixado não confere")
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(staging), target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    _prune()
    return target


def _prune() -> None:
    folder = downloads_dir()
    packs = sorted((p for p in folder.iterdir() if p.is_dir()), key=lambda p: parse_version(p.name), reverse=True)
    for old in packs[KEEP:]:
        shutil.rmtree(old, ignore_errors=True)


def download(remote: RemotePack, progress=None) -> Path:
    """Baixa o zip do pacote (conferindo o SHA-256) e instala."""
    request = urllib.request.Request(remote.url, headers={"User-Agent": USER_AGENT})
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(prefix="gf-suite-dl-") as temp:
        zip_path = Path(temp) / "pack.zip"
        with urllib.request.urlopen(request, timeout=30) as response, open(zip_path, "wb") as out:  # noqa: S310
            total = int(response.headers.get("Content-Length") or remote.size or 0)
            done = 0
            while chunk := response.read(256 * 1024):
                done += len(chunk)
                if done > MAX_ZIP:
                    raise ValueError("pacote grande demais")
                out.write(chunk)
                digest.update(chunk)
                if progress:
                    progress(done, total)
        if digest.hexdigest() != remote.sha256:
            raise ValueError("SHA-256 do pacote não confere")
        return install_zip(zip_path, remote.version)


def make_zip(pack_dir: Path, out_path: Path) -> str:
    """Compacta um pacote para publicar; devolve o SHA-256 do zip."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(Path(pack_dir).iterdir()):
            if path.is_file():
                archive.write(path, path.name)
    return hashlib.sha256(out_path.read_bytes()).hexdigest()
