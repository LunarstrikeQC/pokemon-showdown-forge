# Showdown Registry Toolkit — Português

Ferramenta de desktop gratuita e de código aberto para jogadores competitivos de Pokémon Showdown. Apenas dados públicos.

Lista de usuários **vazia** de fábrica: crie a sua com `src/collect_usernames.mjs` (salas públicas, convidado, somente leitura) em `data/usernames.txt`. Você também pode digitar ou colar um usuário, vários separados por vírgulas ou um por linha na aba Jogadores / Banco e adicioná-los a `data/usernames.txt` sem duplicados. Botão **Verificar TODOS os usuários → ZIP**: verifica cada usuário um por um em replay.pokemonshowdown.com e baixa todos os seus replays públicos em um único ZIP, destino à escolha; **cancelar cancela o download**, nenhum ZIP é criado, barra de progresso, concorrência limitada, deduplicação, parada imediata em 403/429, sem exclusão automática, tudo é mantido até você mesmo excluir; botão manual **⚠ Apagar TODOS os replays locais…** com aviso claro de exclusão irreversível e confirmação explícita (usuários e ZIPs mantidos). Além disso: perfis, análise de replays locais, ladders, uso Smogon, análise de paste, calculadora de dano, níveis de velocidade. Interface em 8 idiomas, inglês padrão.

Interface com tema inspirado no Showdown (degradê azul-marinho, botões azul/verde/vermelho diferenciados, abas tipo salas), 100% próprio, sem assets protegidos: ferramenta não oficial.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Escolha de coleta: **todas as salas públicas de uma vez** por padrão, ou atualize a lista de salas em Jogadores / Banco e colete **uma sala precisa** (`node src/collect_usernames.mjs --list-rooms`, depois `--room lobby`); uma sala precisa continua precisa, jogadores de batalhas públicas só são amostrados no modo todas as salas.

## Servidores e novas ferramentas

Seletor de servidor: principal por padrão, servidores laterais registrados ativos da lista oficial, ou seu endereço personalizado/não registrado (`https://host:porta`), apenas local. Coleta, salas e verificação de replays seguem sua escolha. Novas ferramentas: Replay Finder (filtros por jogador, oponente, formato, Pokémon, golpe, vencedor e rating), Scout (equipes reveladas e winrate de replays públicos), Team Vault (backup local de equipes) e Ladder Journal (fotos locais de ladders). Apenas dados públicos.

A lista de servidores atualiza-se automaticamente: verificação ao iniciar e a cada 15 minutos contra a lista pública oficial, cache local (`data/server-list-cache.json`, nunca publicado), servidores novos/desaparecidos refletidos preservando a sua escolha.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## Baixar TODOS os replays em HTML

O botão de download automático verifica cada usuário da sua lista e baixa cada replay público como **um arquivo HTML por batalha** (`replays-html/*.html` em um único ZIP, com `manifest.json` e `index.csv`). Duplicados são eliminados por ID de replay e conteúdo idêntico (SHA-256). CLI: adicione `--file-format html` a `--verify-all`.

## Battle analyzer

`python3 src/showdown_registry_core.py analyse-combat <replay-id>` — player level estimate, better-built team, strengths, weaknesses, improvements (revealed information only).

## Real-time battle analysis

Live public battle spectator (`battle-...`, read-only) with plain-language turn-by-turn explanation. CLI: `python3 src/showdown_registry_core.py temps-reel <replay-id>`.

## Battle formats: all of them, auto-updated, filterable

The **battle-format selector** lists **every official format** directly from
Showdown (`https://play.pokemonshowdown.com/data/formats.js`). The list is
**checked at every startup and re-checked every 15 minutes**, cached locally
in `data/format-list-cache.json` (never published), with added/removed
formats reflected while your choice is preserved. **Refresh format list**
forces an immediate check. Default is **all formats**; pick one (e.g.
`gen9ou — [Gen 9] OU`) and replay downloads (log or HTML ZIP) plus the
Replay Finder only fetch that format, using Showdown's native
`search.json?format=` filter. CLI: `--format gen9ou`, and
`python3 src/showdown_registry_core.py formats` prints the current list.

## Instaladores de um clique, painel pessoal e torneio ao vivo

Instaladores de um clique para Windows/Linux/macOS nas Releases (clique duplo, sem admin, lista vazia; requer Python 3 + Node.js). A aba **Meu painel** cria seu painel pessoal a partir de replays públicos: recorde, rating por formato, adversários frequentes, melhores Pokémon e erros recorrentes. A aba **Torneio ao vivo** segue várias batalhas públicas ao mesmo tempo, alerta quando um jogador seguido entra em batalha e resume cada batalha automaticamente.
