"""Notas de versão estruturadas e traduzidas (``release-notes.json``).

O mesmo arquivo vai embutido no aplicativo (novidades da versão instalada) e é anexado a
cada release do GitHub (novidades da versão oferecida na atualização).

    {
      "version": "0.1.0",
      "date": "2026-12-01",
      "notes": {"pt-BR": {"new": [["Título.", "Texto."]], "improved": [...], "fixed": [...]}},
      "history": [{"version": "0.1.0-beta.2", "date": ..., "notes": {...}}]
    }
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from . import paths
from .links import normalize_language
from .versions import is_prerelease, parse_version

SECTIONS = ("new", "improved", "fixed")
FALLBACK = ("en-US", "pt-BR")
BUNDLED_PATH = paths.ASSETS_DIR / "release-notes.json"
HISTORY_LIMIT = 10
MAX_TEXT = 600

Entry = tuple[str, str]


@dataclass(frozen=True)
class ReleaseNotes:
    version: str
    date: str
    notes: dict[str, dict[str, list[Entry]]]
    history: tuple[ReleaseNotes, ...] = field(default=())

    def since(self, current: str, limit: int = 5) -> list[ReleaseNotes]:
        """Esta versão e as do histórico mais novas que ``current``, da mais nova à mais antiga."""
        newer = [r for r in (self, *self.history) if parse_version(r.version) > parse_version(current)]
        # Estável → estável: as notas da estável já resumem as betas.
        if not is_prerelease(current) and not is_prerelease(self.version):
            newer = [r for r in newer if not is_prerelease(r.version)]
        newer.sort(key=lambda r: parse_version(r.version), reverse=True)
        return newer[:limit] or [self]

    def for_language(self, language: str) -> dict[str, list[Entry]]:
        for candidate in (normalize_language(language), *FALLBACK):
            sections = self.notes.get(candidate)
            if sections and any(sections.get(name) for name in SECTIONS):
                return sections
        return {}


def _entries(value: object) -> list[Entry]:
    result = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, list) and item and all(isinstance(part, str) for part in item):
            title = item[0].strip()[:MAX_TEXT]
            body = item[1].strip()[:MAX_TEXT] if len(item) > 1 else ""
            if title:
                result.append((title, body))
    return result


def _release(data: object, depth: int = 0) -> ReleaseNotes | None:
    if not isinstance(data, dict) or not isinstance(data.get("version"), str):
        return None
    notes: dict[str, dict[str, list[Entry]]] = {}
    raw = data.get("notes")
    for code, sections in (raw.items() if isinstance(raw, dict) else []):
        if isinstance(sections, dict):
            notes[normalize_language(str(code))] = {name: _entries(sections.get(name)) for name in SECTIONS}
    history = ()
    if depth == 0 and isinstance(data.get("history"), list):
        history = tuple(r for item in data["history"][:HISTORY_LIMIT] if (r := _release(item, 1)))
    return ReleaseNotes(data["version"].strip(), str(data.get("date") or ""), notes, history)


def parse(payload: bytes) -> ReleaseNotes | None:
    try:
        return _release(json.loads(payload.decode("utf-8-sig")))
    except (UnicodeDecodeError, ValueError):
        return None


def bundled() -> ReleaseNotes | None:
    try:
        return parse(BUNDLED_PATH.read_bytes())
    except OSError:
        return None


def payload(notes: ReleaseNotes | None, language: str, current: str | None) -> dict:
    """Notas agrupadas por versão: só a oferecida, ou também as que a pessoa pulou."""
    releases = [] if notes is None else (notes.since(current) if current else [notes])
    rows = []
    for release in releases:
        sections = release.for_language(language)
        if sections:
            rows.append({
                "version": release.version,
                "date": release.date,
                "sections": {name: [list(e) for e in sections.get(name, [])] for name in SECTIONS},
            })
    return {"grouped": len(rows) > 1, "releases": rows}
