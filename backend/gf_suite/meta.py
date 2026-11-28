"""Identidade do aplicativo: nomes, repositório e links oficiais num lugar só.

Tudo que cita o repositório (atualização, manifesto, contribuidores) lê daqui, então
renomear o app ou mudar de repositório é uma alteração de um arquivo.
"""

from __future__ import annotations

from . import __version__

APP_NAME = "STZ GF Suite"
APP_ID = "gf-suite"  # pasta de dados, user-agent
AUTHOR = "StarzynhoBR & Harlem"
REPOSITORY = "starzynhobr/gf-suite"
EXE_NAME = "GF-Suite.exe"
SETUP_PREFIX = "GF-Suite-Setup"  # GF-Suite-Setup-<versão>.exe nas releases

SITE_URL = "https://stzlabs.com"
GITHUB_URL = f"https://github.com/{REPOSITORY}"
DISCORD_URL = "https://discord.com/invite/cTsJhtMzSe"

RAW_BASE = f"https://raw.githubusercontent.com/{REPOSITORY}/main"
USER_AGENT = f"{APP_ID}/{__version__}"
