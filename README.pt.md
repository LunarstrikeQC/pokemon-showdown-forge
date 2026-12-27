# Pokemon Showdown Forge — Português

> **Ferramenta não oficial** (anteriormente Showdown Registry Toolkit). Sem afiliação com Pokémon, Nintendo, Game Freak, Smogon ou Pokémon Showdown. Pokémon e Pokémon Showdown são marcas dos respectivos proprietários; nenhum logótipo ou recurso protegido incluído.

Ferramenta desktop gratuita e open-source para jogadores competitivos de Pokémon Showdown: jogadores, meta e replays numa só janela, com **dados públicos** por padrão.

**Idiomas:** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Interface em 8 idiomas (inglês por padrão), seletor no topo, tema inspirado no Showdown 100 % caseiro, nenhum asset protegido: ferramenta independente não oficial.

## O que faz

- **Banco de usuários vazio de fábrica**: nenhum usuário no repositório, `data/usernames.txt.example` está vazio e você constrói a sua lista. Fica na sua máquina, ignorada pelo Git, nunca enviada.
- **Coletor de usuários**: convidado somente leitura, sem mensagens de chat, enumera as salas públicas (principal + secundárias), amostra batalhas públicas, remove duplicados e atualiza `data/usernames.txt`. Escolha: **todas as salas públicas de uma vez** (padrão) ou **uma sala precisa** após atualizar a lista; uma sala precisa continua precisa.
- **Entrada manual**: um usuário, vários separados por vírgulas ou um por linha, adicionados sem duplicados pelo ID normalizado do Showdown.
- **Verificar TODOS os usuários → um ZIP**: cada usuário verificado um por um em replay.pokemonshowdown.com, todos os replays públicos num único ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destino à escolha; **cancelar cancela o download**, nenhum ZIP criado. Barra de progresso, deduplicação por ID.
- **Baixar TODOS os replays em HTML**: um HTML por batalha (`replays-html/*.html` + manifest + index), duplicados eliminados por ID e conteúdo idêntico (SHA-256).
- **Perfis, Scout, buscador de replays**: formatos jogados, adversários frequentes, rating médio, espécies/leads/golpes/itens revelados; filtro por jogador, adversário, formato, Pokémon, golpe, vencedor e rating.
- **Análise local, ladders, uso Smogon**: espécies, golpes, leads, vencedores; topo das ladders públicas (Elo, GXE, vitórias/derrotas); uso mensal com cache local; diário local de ladder.
- **Equipe / Paste e Cofre de equipes**: análise de export/paste e backup local das equipes.
- **Calculadora de dano e níveis de velocidade**: motor oficial `@smogon/calc` como dependência npm, não incluído no repo.
- **Analisador de batalha**: ID/URL de replay, log, HTML ou paste; nível estimado, equipe melhor construída (pontuação transparente), forças, fraquezas e melhorias concretas, só com informações reveladas.
- **Análise em tempo real**: segue uma batalha pública ao vivo (espectador somente leitura, sem conta), resumo claro a cada turno, quem lidera, probabilidade estimada, K.O.s, PS, hazards, boosts e momentos-chave; qualquer replay pode ser reproduzido turno a turno.
- **Meu painel**: recorde, winrate, rating por formato, adversários frequentes, melhores Pokémon, erros recorrentes e coaching. Conexão opcional à sua conta Showdown no aplicativo: senha nunca guardada, sessão só em memória, coleta Elo por formato, equipes da conta e replays públicos **e privados**.
- **Torneio ao vivo**: várias batalhas públicas ao mesmo tempo, alerta quando um jogador seguido entra em batalha, resumo automático no fim de cada batalha.
- **Ferramentas independentes**: baixar ferramentas livres (damage-calc, poke-env, ferramentas pkmn, pokepaste…) dos seus repositórios, nunca executadas automaticamente, ou abrir a página oficial; licenças exibidas.

## Regras integradas (fair play)

- Dados públicos por padrão; replays privados só da sua própria conta conectada por você. Sem atalhos.
- Limitado e educado: concorrência limitada, teto de requisições, deduplicação, reuso de logs locais e **parada imediata em HTTP 403/429**.
- Sem exclusão automática: replays e ZIPs ficam até você apagar. Botão manual **⚠ Apagar TODOS os replays locais…** com aviso irreversível muito claro e confirmação explícita (usuários e ZIPs preservados).

## Servidores e formatos, atualizados automaticamente

Seletor de servidor: **principal** por padrão, servidores laterais registrados ou seu endereço personalizado/não registrado (`https://host:porta`, só local, nunca publicado). A lista oficial de servidores ativos é **verificada na abertura e a cada 15 minutos**, cache local nunca publicado, escolha preservada, botão de atualização imediata. Mesmo princípio para **todos os formatos oficiais de batalha**: lista verificada na abertura e a cada 15 minutos, filtro para downloads e buscador (padrão: todos os formatos).

## Instalação

**Instaladores nativos:** Windows `Pokemon-Showdown-Forge-Setup.exe`, macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip` (arrasta a .app para Aplicações), Linux `pokemon-showdown-forge_1.0.0_amd64.deb`, telemóvel PWA (Chrome > Instalar app / Safari > Adicionar ao ecrã principal). Tudo integrado, nada mais para descarregar.

**Edição portátil (recomendada): nada para instalar.** Baixe o ZIP portátil do seu sistema nas Releases do GitHub, descompacte e dê duplo clique no lançador. Python com Tkinter, Node.js e a dependência da calculadora estão **integrados**. Sua lista começa vazia.

Do código-fonte (Python 3.10+ com Tkinter, Node.js 18+):

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Ou instalador de um clique Windows/Linux/macOS nas Releases do GitHub (ou `python3 installers/build_installers.py`): duplo clique, instalação de usuário sem admin, lançador na Área de Trabalho/menu, lista vazia no início.

## Linha de comando

```bash
node src/collect_usernames.mjs all
node src/collect_usernames.mjs --list-rooms
node src/collect_usernames.mjs --room lobby
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
python3 src/ps_replay_downloader.py --verify-all --users-file data/usernames.txt --out data/replays --zip-out ~/replays.zip
python3 src/ps_replay_downloader.py --verify-all --file-format html --format gen9ou --users-file data/usernames.txt --zip-out ~/replays-html.zip
python3 src/showdown_registry_core.py profil "Some Username"
python3 src/showdown_registry_core.py ladder gen9ou
python3 src/showdown_registry_core.py usage 2026-11:gen9ou
python3 src/showdown_registry_core.py analyse-combat <replay-id>
python3 src/showdown_registry_core.py temps-reel <replay-id>
python3 src/showdown_registry_core.py dashboard <username>
python3 src/showdown_registry_core.py formats
node src/tournament_live.mjs --followed "Player1,Player2" --max-battles 6
```

`REGISTRE_BASE` escolhe onde vivem os dados locais (padrão `./data`).

## Estrutura do repositório

```
src/showdown_registry_app.py    desktop interface (Tkinter)
src/showdown_registry_core.py   profiles, ladders, usage, analysis, dashboard
src/ps_replay_downloader.py     replay search/download, verify-all → ZIP
src/collect_usernames.mjs       public-room username collector
src/calc-bridge.mjs             bridge to @smogon/calc
src/translations.py             interface strings, 8 languages (EN default)
installers/                     one-click installers (Windows/Linux/macOS)
data/usernames.txt.example      empty list — build your own
THIRD_PARTY.md                  third-party projects and licenses
```

## Licenças e afiliação

MIT para o código deste repositório. Ferramentas de terceiros não estão incluídas; ver `THIRD_PARTY.md` (MIT na maioria, AGPL para cliente Showdown e Showdex, fora do repo). `@smogon/calc` é dependência npm.

Pokémon e Pokémon Showdown são marcas dos respectivos proprietários. Ferramenta independente não oficial, sem afiliação com Nintendo, Game Freak, Smogon ou Pokémon Showdown.

## Android e iOS (PWA)

`mobile/` é um app de celular instalável: Android Chrome → Instalar; iOS Safari → Compartilhar → Tela de Início. Servidores/formatos atualizados ao abrir e a cada 15 minutos, lista vazia no celular, replays públicos, analisador, painel público e torneio ao vivo, em 8 idiomas. Veja `mobile/README.md`.

## Meta / Bo3 / MultiCalc

Reimplementações próprias das funções prioritárias das principais ferramentas Showdown (sem código copiado): meta explorer (tendências, arquétipos, leads, checks), diário Bo3 (sets, pares de leads, winrate, notas, planner), MultiCalc (dano em massa), páginas visuais de equipe HTML, gerador ponderado por uso, importação de equipes de torneios públicos, probabilidades/hax. Nova aba, 8 idiomas. CLI: `meta`, `bo3`, `multicalc`, `generate`, `probabilites`.
