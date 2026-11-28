"""Comparação de versões com canais beta e estável.

0.6.0-beta.1 < 0.6.0-beta.2 < 0.6.0-rc.1 < 0.6.0 < 0.6.1. Os números são completados
até quatro partes (0.6 == 0.6.0) e seguidos pelo estágio: uma pre-release vem antes da
versão final com os mesmos números.
"""

from __future__ import annotations

import re

from .. import __version__

_VERSION_RE = re.compile(r"(\d+(?:\.\d+){0,3})(?:[-.]?(alpha|beta|rc)\.?(\d*))?", re.IGNORECASE)
_STAGES = {"alpha": 0, "beta": 1, "rc": 2}
_FINAL = 3

VersionKey = tuple[int, ...]


def parse_version(text: str) -> VersionKey:
    match = _VERSION_RE.search(text or "")
    if match is None:
        return (0, 0, 0, 0, _FINAL, 0)
    numbers = [int(part) for part in match.group(1).split(".")]
    numbers += [0] * (4 - len(numbers))
    stage = match.group(2)
    if stage is None:
        return (*numbers, _FINAL, 0)
    return (*numbers, _STAGES[stage.lower()], int(match.group(3) or 0))


def is_prerelease(version: str) -> bool:
    return parse_version(version)[4] != _FINAL


def is_newer(candidate: str, current: str = __version__) -> bool:
    return parse_version(candidate) > parse_version(current)


def channel_of(version: str = __version__) -> str:
    """'beta' para pre-releases, 'stable' para versões finais."""
    return "beta" if is_prerelease(version) else "stable"
