"""Manifesto remoto: avisos e ajustes que mudam sem lançar versão nova.

A suíte lê ao abrir um JSON pequeno do repositório (``app-manifest.json``, branch main).
Editar esse arquivo e dar push basta para, em todas as instalações:

- mostrar avisos (uma vez cada), filtrados por versão, canal e data;
- pedir para atualizar quem está abaixo de uma versão mínima;
- desligar uma ferramenta ou função até sair a correção (``"craft"``, ``"craft.export"``);
- avisar que a lista de contribuidores mudou (``contributors_rev``);
- publicar um pacote de dados novo do jogo (``datapack``), baixado e conferido sozinho;
- ajustar dados de uma ferramenta (``tool_config.<id>``, validado por ela).

Validação tolerante: um aviso inválido é descartado sem derrubar o resto; campos
desconhecidos são ignorados, então versões antigas convivem com manifestos mais novos.

    {
      "schema": 1,
      "min_version": "0.1.0",
      "disabled_features": [],
      "contributors_rev": 1,
      "datapack": {"version": "2026.11.28", "url": "https://github.com/<repo>/releases/download/…", "sha256": "…"},
      "tool_config": {"craft": {}},
      "messages": [{"id": "x", "level": "info", "text": {"pt-BR": "…"}, "url": "https://stzlabs.com/…",
                    "min_version": "0.1.0", "max_version": "0.2.9", "channel": "all", "until": "2026-12-31"}]
    }
"""

from __future__ import annotations

import json
import urllib.request
from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from .. import __version__
from ..datapack.store import RemotePack
from ..meta import RAW_BASE, USER_AGENT
from .links import allowed_link, pick_text
from .versions import parse_version

MANIFEST_URL = f"{RAW_BASE}/app-manifest.json"
SCHEMA = 1
SIZE_LIMIT = 64_000
TIMEOUT_SECONDS = 8
MESSAGES_PER_START = 3


def _clean(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


class Message(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    id: str
    texts: dict[str, str] = Field(alias="text")
    level: Literal["info", "warning"] = "info"
    url: str | None = None
    min_version: str | None = None
    max_version: str | None = None
    channel: Literal["all", "stable", "beta"] = "all"
    until: date | None = None

    @field_validator("texts", mode="before")
    @classmethod
    def _texts(cls, value: Any) -> dict[str, str]:
        if isinstance(value, str):
            value = {"pt-BR": value}
        texts = {str(k): t for k, v in (value or {}).items() if (t := _clean(v))} if isinstance(value, dict) else {}
        if not texts:
            raise ValueError("aviso sem texto")
        return texts

    @field_validator("url", mode="before")
    @classmethod
    def _url(cls, value: Any) -> str | None:
        return allowed_link(_clean(value))  # link fora dos canais oficiais vira None

    @field_validator("level", "channel", mode="before")
    @classmethod
    def _enum_default(cls, value: Any, info) -> Any:
        allowed = {"level": ("info", "warning"), "channel": ("all", "stable", "beta")}[info.field_name]
        return value if value in allowed else allowed[0]

    def text(self, language: str) -> str:
        return pick_text(self.texts, language)


class Manifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    min_version: str | None = None
    messages: tuple[Message, ...] = ()
    disabled_features: frozenset[str] = frozenset()
    contributors_rev: int | None = None
    datapack: RemotePack | None = None
    tool_config: dict[str, dict] = {}

    def needs_update(self, version: str = __version__) -> bool:
        return self.min_version is not None and parse_version(version) < parse_version(self.min_version)

    def is_disabled(self, feature: str) -> bool:
        """``craft.export`` também fica desligada quando a ferramenta ``craft`` inteira está."""
        return feature in self.disabled_features or feature.split(".", 1)[0] in self.disabled_features

    def messages_for(self, version: str = __version__, beta: bool = False, today: date | None = None, seen=frozenset()) -> list[Message]:
        today = today or date.today()
        key = parse_version(version)
        result = []
        for message in self.messages:
            if message.id in seen or (message.until is not None and today > message.until):
                continue
            if (message.channel == "beta" and not beta) or (message.channel == "stable" and beta):
                continue
            if message.min_version and key < parse_version(message.min_version):
                continue
            if message.max_version and key > parse_version(message.max_version):
                continue
            result.append(message)
        return result


EMPTY = Manifest()


def _optional(model: type[BaseModel], data: Any) -> Any:
    try:
        return model.model_validate(data)
    except ValidationError:
        return None


def parse(payload: bytes) -> Manifest | None:
    """Manifesto lido do JSON; None se for inválido ou de um formato mais novo que este."""
    try:
        data = json.loads(payload.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        return None
    messages = data.get("messages") if isinstance(data.get("messages"), list) else []
    disabled = data.get("disabled_features") if isinstance(data.get("disabled_features"), list) else []
    rev = data.get("contributors_rev")
    tool_config = data.get("tool_config") if isinstance(data.get("tool_config"), dict) else {}
    return Manifest(
        min_version=_clean(data.get("min_version")),
        messages=tuple(m for raw in messages if (m := _optional(Message, raw))),
        disabled_features=frozenset(i for i in disabled if isinstance(i, str)),
        contributors_rev=rev if isinstance(rev, int) and not isinstance(rev, bool) and rev >= 0 else None,
        datapack=_optional(RemotePack, data.get("datapack")) if data.get("datapack") else None,
        tool_config={k: v for k, v in tool_config.items() if isinstance(v, dict)},
    )


def fetch(url: str = MANIFEST_URL) -> Manifest | None:
    """Baixa e lê o manifesto; qualquer falha (rede, 404, JSON ruim) devolve None."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - URL fixa em https
            payload = response.read(SIZE_LIMIT + 1)
    except (OSError, ValueError):
        return None
    if len(payload) > SIZE_LIMIT:
        return None
    return parse(payload)
