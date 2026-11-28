# Arquitetura

```
backend/gf_suite/            Python (pywebview + WebView2)
  app.py                     entrada: janela, --dev/--offline/--game
  bridge.py                  ponte única: invoke(namespace, método, args) → {ok, data | error}
  services.py                ajustes, dados do jogo, manifesto (em 2º plano), eventos
  meta.py                    nome, repositório, links (tudo que cita o GitHub lê daqui)
  core/                      sem relação com o jogo: versões, updater, manifesto, contribuidores, notas, ajustes
  api/                       namespaces da casca: app, about, notices, updates, game
  datapack/                  pacote de dados: exporter (cliente → SQLite + folhas de ícones), loader, store (escolha/baixa/confere)
  gamedata/                  formato do cliente (só o exporter lê) + GameData (fachada sobre o pacote)
  tools/<id>/                uma pasta por ferramenta (hoje: craft)
frontend/src/                React 19 + TypeScript + Tailwind v4
  core/                      bridge.ts, api.ts (call + zod), schemas.ts (contratos → tipos), appStore (zustand)
  components/ui/             shadcn/ui (Radix) nos tokens da suíte: button, select, input/NumberField, overlay, primitives
  theme/tokens.css           TODAS as cores (temas = blocos [data-theme])
  i18n/locales/<idioma>/     common.json (casca) + <ferramenta>.json
  shell/                     barra superior, pílula STZ, ajustes, atualizações, avisos, GameGate
  ui/                        peças do domínio: ItemIcon (recorte da folha), ItemTile, ItemTooltip, layout
  game/itemCache.ts          detalhes e posições de ícones em lote + folhas de ícones, compartilhados por todas as ferramentas
  tools/registry.ts          lista de ferramentas da barra (carregadas sob demanda)
  tools/<id>/                página e lógica da ferramenta
```

## Regras

- **Uma ferramenta = uma pasta** no back (`tools/<id>`) e no front (`src/tools/<id>`), com o mesmo `id`. Ela só conversa com o resto pelo `ToolContext` (back) e por `core/`, `game/` e `ui/` (front). Assim dá para desligar uma ferramenta pelo manifesto sem afetar as outras.
- **Sem cor literal** em componente: só classes ligadas aos tokens (`bg-surface`, `text-muted`, `text-q7`…). Tema novo = um bloco em `tokens.css` + o nome em `THEMES` (`api/app.py` e `theme/theme.ts`) + `settings.themes.<nome>` nas traduções.
- **Sem texto fixo** na interface: `t('chave')`. `npm run i18n:check` falha se algum idioma não tiver as mesmas chaves. Nomes que vêm do jogo (itens, classes) não passam pelo i18n porque já chegam no idioma do cliente.
- **Dados do jogo só pelo `GameData`** (`gamedata/repository.py`), que lê o pacote de dados. Só o `datapack/exporter.py` conhece o formato do cliente: se o cliente mudar, corrige-se ali e gera-se um pacote novo.
- **Contratos validados nas duas pontas**: pydantic no Python (manifesto, contribuidores, pack.json, estado e filtros do craft) e zod no front (toda resposta passa por `call(schema, …)`). Entrada ruim vira padrão, nunca derruba a tela.
- A ponte devolve sempre `{ok, data}` ou `{ok: false, error: {code, message}}`. O front transforma isso em `BridgeError`.
- **Controles = shadcn/ui** (`components/ui`). Não use `<select>` ou `<input type=number>` nativos: use `Select` e `NumberField`. O cursor de mão é global (`index.css`).
- **A barra só mostra ferramentas que existem.** Nada de abas "em breve".

## Ferramenta nova (ex.: `damage`)

1. Back: `backend/gf_suite/tools/damage/__init__.py` com `TOOL_ID = "damage"` e `create(context)`, que devolve um objeto com `id` e `methods()`. Os contratos de entrada ficam em `models.py` (pydantic). Acrescente o módulo em `TOOL_MODULES` (`tools/__init__.py`). Escreva os testes em `tests/`.
2. Front: `src/tools/damage/index.tsx` (export default da página) e `api.ts` com `call(schema, 'damage', …)`. Acrescente a entrada em `tools/registry.ts`. Se a ferramenta precisar de dados novos do jogo, inclua-os no exporter e numa tabela nova do pacote.
3. Textos: `tools.damage` em `common.json` e, se precisar, `locales/*/damage.json`, registrado em `i18n/index.ts`.
4. Ajustes remotos: `tool_config.damage` no `app-manifest.json`, lidos com `context.config()`.

## Pacote de dados

`backend/gf_suite/assets/datapack/` (embutido) ou `%APPDATA%\STZ\gf-suite\datapacks\<versão>` (baixado):

| Arquivo | Conteúdo |
| --- | --- |
| `gamedata.sqlite` | `items`, `recipes` (ingredientes em JSON), `classes`, `icons` (nome → folha, coluna, linha) e os textos por idioma: `item_texts` e `class_texts` (`lang`, `id`, …) |
| `icons-NN.webp` | folhas de 32×32 ícones 32 px, sem perda. Os do craft ficam primeiro |
| `pack.json` | versão `AAAA.MM.DD[.n]`, idiomas, contagens e SHA-256 de cada arquivo |

Os textos seguem o idioma da interface (`GameData.set_language`), com volta para pt-BR e depois en-US. `add-language` acrescenta um idioma e sobe a versão (`.1`, `.2`…), para o pacote novo ser baixado. Na janela do app, as folhas de ícones vão para o front como `file://` (o navegador lê do disco, sem passar pela ponte). Só em dev (página por http) elas vão como data URL.

Vale o pacote íntegro de versão mais nova. O pacote baixado é extraído à parte, conferido por inteiro e só então ativado (os dois últimos ficam guardados).

## Formato do cliente (usado pelo exporter)

| Arquivo | Uso |
| --- | --- |
| `data/db/C_Item.ini` (+ `C_ItemMall.ini`) | `\|` separa os campos; Big5. Col. 1 ícone, 10 tipo/parte, 16 nível, 23 máscara de classes (hex), 24 qualidade, 31–35 FOR/VIT/INT/VON/AGI, 42/44 Def. Física/Mágica, 80 durabilidade |
| `data/Translate/T_Item.ini` (+ `T_ItemMall.ini`) | nome e descrição (cp1252; a descrição pode ocupar várias linhas) |
| `data/db/C_ElfCombine.ini` | receitas do sprite: col. 10 = produto, (12,14) (15,17) (18,20) = ingrediente e quantidade, 9 = tempo |
| `data/db/C_Classes.ini` + `T_Class.ini` | o bit N da máscara é a classe N; o nome vem do `T_Class` (linha = nível, coluna = linhagem) |
| `UI/itemicon/<ícone>.dds` | ícone 32×32 com a moldura de raridade, convertido para PNG e guardado em cache |

Conferido com o tooltip do jogo (item 17576). Ainda falta confirmar as colunas de ataque das armas, por isso elas ficam de fora.
