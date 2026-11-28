"""Quem ajudou a construir: lista atualizável pelo repositório sem lançar versão.

O ``app-manifest.json`` traz ``contributors_rev``. Quando ele muda, a suíte baixa uma vez
o ``contributors.json`` da raiz do repositório, valida e guarda nos ajustes; nas aberturas
seguintes usa a cópia guardada. Sem internet ou arquivo inválido: vale a última lista boa
(ou a embutida no programa).

    [{"name": "Harlem", "color": "#7C3AED", "tags": ["ideas", "qa"],
      "items": [{"version": "0.1.0", "tool": "craft", "text": {"pt-BR": "…", "en-US": "…"}}]}]

``"anonymous": true`` esconde o nome (aparece "Anônimo"), mantendo as contribuições.
Validação tolerante (pydantic): campo ruim vira o padrão, pessoa sem nome é descartada.
"""

from __future__ import annotations

import json
import re
import urllib.request
from typing import Any

from pydantic import BaseModel, ValidationError, field_validator, model_validator

from ..meta import RAW_BASE, USER_AGENT
from . import paths
from .links import normalize_language, pick_text
from .versions import parse_version

CONTRIBUTORS_URL = f"{RAW_BASE}/contributors.json"
BUNDLED_PATH = paths.ASSETS_DIR / "contributors.json"
SIZE_LIMIT = 128_000
TIMEOUT_SECONDS = 8
MAX_PEOPLE = 80
MAX_ITEMS = 80
MAX_NAME = 40
MAX_TEXT = 200
TAGS = ("ideas", "qa", "data", "design", "code", "translation")
NEUTRAL_COLOR = "#52525B"
_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
_VERSION = re.compile(r"^\d+(\.\d+){0,3}(-[0-9A-Za-z.]+)?$")
_TOOL = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")


def _text(value: Any) -> str | None:
    return value.strip()[:MAX_TEXT] if isinstance(value, str) and value.strip() else None


class Contribution(BaseModel):
    text: dict[str, str]
    version: str | None = None
    tool: str | None = None

    @field_validator("text", mode="before")
    @classmethod
    def _texts(cls, value: Any) -> dict[str, str]:
        if isinstance(value, str):
            value = {"pt-BR": value}
        texts = {normalize_language(str(k))[:8]: t for k, v in value.items() if (t := _text(v))} if isinstance(value, dict) else {}
        if not texts:
            raise ValueError("contribuição sem texto")
        return texts

    @field_validator("version", mode="before")
    @classmethod
    def _version(cls, value: Any) -> str | None:
        return value.strip() if isinstance(value, str) and _VERSION.match(value.strip()) else None

    @field_validator("tool", mode="before")
    @classmethod
    def _tool(cls, value: Any) -> str | None:
        return value if isinstance(value, str) and _TOOL.match(value) else None


class Person(BaseModel):
    name: str = ""
    anonymous: bool = False
    color: str = NEUTRAL_COLOR
    tags: list[str] = []
    items: list[Contribution] = []

    @model_validator(mode="before")
    @classmethod
    def _clean(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            raise ValueError("pessoa inválida")
        anonymous = data.get("anonymous") is True
        name = data.get("name").strip()[:MAX_NAME] if isinstance(data.get("name"), str) else ""
        if not name and not anonymous:
            raise ValueError("pessoa sem nome")
        color = data.get("color")
        items = []
        for raw in data.get("items", [])[:MAX_ITEMS] if isinstance(data.get("items"), list) else []:
            try:
                items.append(Contribution.model_validate(raw))
            except ValidationError:
                continue
        tags = data.get("tags") if isinstance(data.get("tags"), list) else []
        return {
            "name": "" if anonymous else name,
            "anonymous": anonymous,
            "color": color if not anonymous and isinstance(color, str) and _COLOR.match(color) else NEUTRAL_COLOR,
            "tags": [t for t in tags if t in TAGS][: len(TAGS)],
            "items": items,
        }


def validate(data: object) -> list[dict] | None:
    """Lista limpa (dicts prontos para JSON), ou None se não for uma lista de pessoas."""
    if not isinstance(data, list):
        return None
    people = []
    for raw in data[:MAX_PEOPLE]:
        try:
            people.append(Person.model_validate(raw).model_dump(exclude_none=True))
        except ValidationError:
            continue
    return people if people or not data else None


def bundled() -> list[dict]:
    try:
        return validate(json.loads(BUNDLED_PATH.read_text(encoding="utf-8"))) or []
    except (OSError, ValueError):
        return []


def load(settings) -> list[dict]:
    cached = settings.get("contributors_cache")
    people = validate(cached) if cached is not None else None
    return people if people is not None else bundled()


def fetch(url: str = CONTRIBUTORS_URL) -> list[dict] | None:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - URL fixa em https
            payload = response.read(SIZE_LIMIT + 1)
    except (OSError, ValueError):
        return None
    if len(payload) > SIZE_LIMIT:
        return None
    try:
        return validate(json.loads(payload.decode("utf-8-sig")))
    except (UnicodeDecodeError, ValueError):
        return None


def refresh(settings, rev: int | None, fetcher=fetch) -> bool:
    """Baixa a lista se o número do manifesto mudou; True se uma lista nova foi guardada."""
    if rev is None or settings.get("contributors_rev") == rev:
        return False
    people = fetcher()
    if people is None:
        return False
    settings.update({"contributors_cache": people, "contributors_rev": rev})
    return True


def localized(people: list[dict], language: str) -> list[dict]:
    """Lista pronta para a interface: textos no idioma escolhido e primeira versão."""
    result = []
    for person in people:
        items = [
            {"text": pick_text(item["text"], language), "version": item.get("version"), "tool": item.get("tool")}
            for item in person.get("items", [])
        ]
        versions = [item["version"] for item in items if item["version"]]
        result.append({
            "name": person["name"],
            "anonymous": person.get("anonymous", False),
            "color": person["color"],
            "tags": person["tags"],
            "items": items,
            "since": min(versions, key=parse_version) if versions else None,
        })
    return result
