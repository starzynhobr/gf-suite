# STZ GF Suite

Ferramentas para Grand Fantasia Violet. Não precisa do jogo instalado: os dados (itens, receitas, classes e ícones) vêm num **pacote de dados** embutido, que se atualiza sozinho quando o jogo muda.

**Crafter Collection**: escolha equipamentos (filtrando por qualidade, parte, classe e nível), veja a receita inteira até os materiais base e saiba quanto falta de cada um. Informe o que você já tem, inclusive itens intermediários, e essa parte da árvore sai da conta.

## Desenvolvimento

Requer Python 3.11+, Node 24+ e o Edge WebView2 (já vem no Windows 10/11).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,build]"
cd frontend; npm install; cd ..
.\.venv\Scripts\python.exe -m gf_suite.datapack export --game "C:\Violet Games\Grand Fantasia Violet"
```

O último comando gera o pacote de dados em `backend/gf_suite/assets/datapack`, com os textos no idioma configurado no launcher. O pacote não vai para o git e só precisa ser gerado de novo quando o jogo atualizar.

### Idiomas dos itens

Nomes, descrições e classes vêm do cliente, e o launcher troca `data/Translate` inteiro ao mudar de idioma. Para cada idioma (pt, en, es, fr):

1. No launcher, troque o idioma e clique em atualizar.
2. Rode `.\.venv\Scripts\python.exe -m gf_suite.datapack add-language --game "C:\Violet Games\Grand Fantasia Violet"`.

O idioma é lido do `Launcher.ini`, e só os textos são acrescentados: ícones e receitas não são refeitos. A suíte mostra os itens no idioma da interface e, quando falta algum texto, cai para o português e depois para o inglês.

| Comando | O que faz |
| --- | --- |
| `.\run-dev.ps1` | Vite com hot reload e a janela da suíte apontando para ele |
| `cd frontend; npm run build` e depois `.\.venv\Scripts\python.exe -m gf_suite` | Roda o build, como o usuário final vê |
| `.\.venv\Scripts\python.exe -m pytest` | Testes do backend |
| `cd frontend; npm test; npm run i18n:check; npm run lint` | Testes, traduções e lint do front |
| `.\build.ps1` | Gera `dist\installer\GF-Suite-Setup-<versão>.exe` |

Opções: `--dev`, `--offline` (sem manifesto, sem atualizações e sem pacote novo) e `--pack <pasta>` (usar um pacote específico).

## Publicar versão

1. Atualize `__version__` em `backend/gf_suite/__init__.py` (`0.2.0-beta.1` para beta, `0.2.0` para estável) e as notas em `backend/gf_suite/assets/release-notes.json`.
2. Rode `.\build.ps1`.
3. Crie a release `v<versão>` no GitHub (marque como *pre-release* se for beta) e anexe o `GF-Suite-Setup-<versão>.exe` e o `release-notes.json`.

Quem está no canal beta recebe pre-releases e quem está no estável só recebe versões finais. A suíte baixa o instalador, confere o SHA-256 e reabre já atualizada.

## Atualizar os dados do jogo (sem lançar versão)

1. Gere o pacote: `.\.venv\Scripts\python.exe -m gf_suite.datapack export --game "<pasta do jogo>"`.
2. Compacte: `.\.venv\Scripts\python.exe -m gf_suite.datapack zip`. O comando mostra o `gh release create data-<versão> …` e o trecho `datapack` para colar no `app-manifest.json`.
3. Publique a release e dê push no manifesto.

Ao abrir, a suíte baixa o pacote, confere o SHA-256 e passa a usá-lo na hora, sem reiniciar.

## Mudar sem lançar versão

- `app-manifest.json`: avisos, versão mínima, pacote de dados novo (`datapack`), desligar uma ferramenta ou função (`"craft"`, `"craft.export"`) e ajustes remotos por ferramenta (`tool_config`).
- `contributors.json` + `contributors_rev` no manifesto: a lista de "quem ajudou a construir".

Basta dar push na `main`.

A arquitetura e o passo a passo para criar uma ferramenta nova estão em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
