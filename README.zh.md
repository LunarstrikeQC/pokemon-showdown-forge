# Pokemon Showdown Forge — 中文

> **非官方粉丝工具**（原名 Showdown Registry Toolkit）。与 Pokémon、Nintendo、Game Freak、Smogon 或 Pokémon Showdown 无关联。Pokémon 和 Pokémon Showdown 是其各自所有者的商标；不包含任何受保护的标志或素材。

面向竞技 Pokémon Showdown 玩家的免费开源桌面工具：在一个窗口里了解玩家、环境和录像，默认只使用**公开数据**。

**语言：** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

界面支持 8 种语言（默认英语），顶部有语言选择器，Showdown 风格主题 100% 原创、不含受保护素材：非官方独立工具。

## 功能

- **用户名名单出厂为空**：仓库中没有任何用户名，`data/usernames.txt.example` 为空，由你建立自己的名单。名单只留在你的机器上，被 Git 忽略，绝不上传。
- **用户名收集器**：访客只读、不发送聊天消息，枚举所有公开房间（主房间＋子房间），抽样公开战斗，去重并更新 `data/usernames.txt`。可选择**一次收集所有公开房间**（默认），或刷新列表后只收集**一个指定房间**；指定房间保持精确。
- **手动添加**：单个、逗号分隔或每行一个用户名，按 Showdown 规范化 ID 去重添加。
- **验证所有用户名 → 一个 ZIP**：在 replay.pokemonshowdown.com 逐个验证，将其所有公开录像下载到单个 ZIP（`replays/*.log`、`manifest.json`、`index.csv`），位置可选；**取消即取消下载**，不会创建 ZIP。带进度条，按录像 ID 去重。
- **以 HTML 下载所有录像**：每场战斗一个 HTML 文件（`replays-html/*.html`＋manifest＋index），按 ID 和相同内容（SHA-256）去重。
- **资料、侦察、录像查找**：游玩格式、常见对手、平均评分、已揭示的宝可梦／先发／招式／道具；可按玩家、对手、格式、宝可梦、招式、胜者和评分筛选。
- **本地分析、天梯、Smogon 使用率**：宝可梦、招式、先发、胜者；公开天梯前列（Elo、GXE、胜负）；月度使用率带本地缓存；本地天梯日志。
- **队伍／Paste 与队伍保管库**：分析导出／Paste，本地备份队伍。
- **伤害计算与速度档位**：官方 `@smogon/calc` 引擎作为 npm 依赖，不包含在仓库中。
- **战斗分析器**：录像 ID／URL、日志、HTML 或 Paste；估计水平、构建更好的队伍（透明评分）、优势、弱点和具体改进，只用已揭示信息。
- **实时分析**：跟踪公开实时战斗（只读观众，无需账号），每回合通俗摘要：谁领先、估计胜率、K.O.、HP、hazards、强化和关键时刻；任何录像可逐回合回放。
- **我的仪表盘**：战绩、胜率、各格式评分、常见对手、表现最佳的宝可梦、反复失误和教练建议。可选在应用内连接你的 Showdown 账号：密码绝不存储，会话仅在内存中，收集各格式 Elo、账号队伍以及公开**和私人**录像。
- **实时锦标赛**：同时跟踪多场公开战斗，关注玩家进入战斗时提醒，每场结束自动摘要。
- **独立工具**：从各自仓库下载自由工具（damage-calc、poke-env、pkmn 工具、pokepaste 等），绝不自动运行，或打开其官方页面；显示许可证。

## 内置规则（公平游戏）

- 默认只用公开数据；私人录像仅限你自己连接的账号。没有任何绕过手段。
- 有界且礼貌：限制并发、请求上限、去重、复用本地日志，**遇到 HTTP 403/429 立即停止**。
- 不自动删除：录像和 ZIP 会保留到你自行删除。手动按钮 **⚠ 清除所有本地录像…** 带非常明确的不可撤销警告和明确确认（用户名和 ZIP 保留）。

## 服务器与格式自动更新

服务器选择：默认**主服务器**、已注册的侧服务器，或你的自定义／未注册地址（`https://host:port`，仅本地使用，绝不发布）。官方活跃服务器列表在**启动时和每 15 分钟**核对，本地缓存绝不发布，保留你的选择，并有立即刷新按钮。**所有官方战斗格式**同理：启动时和每 15 分钟核对，筛选应用于录像下载和录像查找（默认所有格式）。

## 安装

**原生安装包：** Windows `Pokemon-Showdown-Forge-Setup.exe`、macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip`（将 .app 拖到应用程序）、Linux `pokemon-showdown-forge_1.0.0_amd64.deb`、手机 PWA（Chrome > 安装应用 / Safari > 添加到主屏幕）。全部内置，无需再下载其他东西。

**便携版（推荐）：无需安装任何东西。** 从 GitHub Releases 下载适用于您系统的便携 ZIP，解压后双击启动器。带 Tkinter 的 Python、Node.js 和伤害计算依赖均已**内置**。您的名单从空开始。

从源码运行（带 Tkinter 的 Python 3.10+、Node.js 18+）：

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

或使用 GitHub Releases 的一键安装器（Windows／Linux／macOS，也可运行 `python3 installers/build_installers.py` 构建）：双击、用户级安装无需管理员、创建桌面／菜单启动器、空名单开始。

## 命令行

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

`REGISTRE_BASE` 选择本地数据位置（默认 `./data`）。

## 仓库结构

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

## 许可证与关联

本仓库代码为 MIT。第三方工具不包含在内；见 `THIRD_PARTY.md`（多数为 MIT，Showdown 客户端和 Showdex 为 AGPL，不在仓库内）。`@smogon/calc` 是 npm 依赖。

Pokémon 和 Pokémon Showdown 是其各自所有者的商标。本工具是非官方独立第三方工具，与 Nintendo、Game Freak、Smogon 或 Pokémon Showdown 无关联。

## Android 与 iOS（PWA）

`mobile/` 是可安装的手机网页应用：Android Chrome→安装；iOS Safari→分享→添加到主屏幕。服务器/格式在启动时和每15分钟更新，手机名单从空开始，提供公开回放、分析器、公开仪表板和锦标赛直播，支持8种语言。详见 `mobile/README.md`。

## Meta / Bo3 / MultiCalc

主要 Showdown 工具优先功能的自研再实现（未复制代码）：环境探索（趋势、原型、先发、克制）、Bo3 日志（对局、先发组合、胜率、笔记、计划器）、MultiCalc（批量伤害）、队伍分享 HTML 页面、使用率加权队伍生成、公开赛事队伍导入、概率/运气评估。新标签页，8 种语言。CLI：`meta`、`bo3`、`multicalc`、`generate`、`probabilites`。
