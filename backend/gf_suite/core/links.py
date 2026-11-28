"""Links que a suíte aceita abrir a partir de dados remotos (manifesto, contribuidores).

Mesmo que alguém altere o manifesto indevidamente, um botão nunca leva para um site
qualquer: só https para os canais oficiais.
"""

from __future__ import annotations

import urllib.parse

from ..meta import REPOSITORY

ALLOWED = (
    ("stzlabs.com", ""),
    ("www.stzlabs.com", ""),
    ("github.com", f"/{REPOSITORY.split('/')[0]}/"),
    ("discord.com", "/invite/"),
    ("discord.gg", "/"),
    ("gfviolet.com.br", "/"),
)


def allowed_link(url: str | None) -> str | None:
    if not url:
        return None
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return None
    if parts.scheme != "https" or parts.username or parts.password or parts.port:
        return None
    host = (parts.hostname or "").lower()
    path = parts.path or "/"
    if any(host == allowed and path.startswith(prefix) for allowed, prefix in ALLOWED):
        return url
    return None


def normalize_language(code: str) -> str:
    """'pt_BR', 'pt-br' → 'pt-BR' (os dados remotos podem vir em qualquer forma)."""
    parts = code.replace("_", "-").split("-")
    return parts[0].lower() + ("-" + parts[1].upper() if len(parts) > 1 else "")


def pick_text(texts: dict[str, str], language: str) -> str:
    """Texto no idioma pedido; senão português, inglês ou o primeiro que houver."""
    normalized = {normalize_language(code): text for code, text in texts.items()}
    for code in (normalize_language(language), "pt-BR", "en-US"):
        if normalized.get(code):
            return normalized[code]
    return next(iter(normalized.values()), "")
