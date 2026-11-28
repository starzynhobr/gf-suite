# Regras para agentes de código

Leia [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) antes de mexer: lá estão a estrutura, as regras (uma pasta por ferramenta, cores só por tokens, textos só por i18n, dados do jogo só pelo `GameData`) e o passo a passo para criar uma ferramenta.

- Nunca escreva nos arquivos do jogo (`C:\Violet Games\…`): a suíte só lê.
- Antes de entregar, rode `.\.venv\Scripts\python.exe -m pytest`, `.\.venv\Scripts\python.exe -m ruff check backend tests` e, em `frontend/`, `npm run i18n:check`, `npm test`, `npx tsc -b` e `npm run lint`.
- Comentários e textos de interface ficam em português (pt-BR é o texto-fonte). en-US e es-ES acompanham na mesma mudança.
- Faça commit ou push só quando o usuário pedir.
