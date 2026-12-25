# Showdown Registry Toolkit — 中文

面向竞技宝可梦 Showdown 玩家的免费开源桌面工具。仅使用公开数据。

用户名名单出厂为**空**：用 `src/collect_usernames.mjs`（公开房间、访客、只读）在 `data/usernames.txt` 建立自己的名单。你也可以在“玩家 / 名单”选项卡中输入或粘贴单个用户名、逗号分隔的多个用户名，或每行一个用户名，并去重添加到 `data/usernames.txt`。**验证所有用户名 → ZIP** 按钮：在 replay.pokemonshowdown.com 逐个验证每个用户名，并将其所有公开录像下载到单个 ZIP，位置可选，**取消即取消下载**，不会创建 ZIP，带进度条、并发限制、去重、403/429 立即停止、不会自动删除，所有内容都会保留，直到你自行删除；手动按钮 **⚠ 清除所有本地录像…** 会显示明确的不可撤销删除警告并要求明确确认（用户名和 ZIP 会保留）。另有：玩家资料、本地录像分析、天梯、Smogon 使用率、Paste 分析、伤害计算、速度档位。界面支持 8 种语言，默认英语。

界面采用 Showdown 风格主题（深蓝渐变、蓝/绿/红区分的按钮、房间式标签页），100% 原创，不含受保护素材：非官方工具。

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
收集选择：默认**一次收集所有公开房间**，或在“玩家 / 名单”选项卡刷新房间列表后只收集**一个指定房间**（`node src/collect_usernames.mjs --list-rooms`，然后 `--room lobby`）；指定房间保持精确，公开对战玩家仅在全部房间模式下采样。

## 服务器与新工具

服务器选择：默认主服务器；可从官方列表选择活跃的已注册侧服务器，或输入自定义/未注册地址（`https://host:port`，仅本地使用）。收集、房间列表和录像验证都遵循你的选择。新工具：Replay Finder（按玩家、对手、格式、宝可梦、招式、胜者、评分筛选）、Scout（从公开录像汇总已揭示队伍与胜率）、Team Vault（本地备份队伍）、Ladder Journal（本地记录天梯）。仅使用公开数据。

服务器列表会自动更新：启动时及每15分钟与官方公开列表核对，本地缓存（`data/server-list-cache.json`，永不发布），新增/消失的服务器会反映在选择器中并保留你的选择。

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## 以 HTML 下载所有录像

自动下载按钮会检查名单中的每个用户名，并将每个公开录像下载为**每场战斗一个 HTML 文件**（单个 ZIP 中的 `replays-html/*.html`，加 `manifest.json` 和 `index.csv`）。重复项按录像 ID 和相同内容（SHA-256）消除。CLI：在 `--verify-all` 后加 `--file-format html`。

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

## 一键安装器、个人仪表盘和实时锦标赛

Windows/Linux/macOS 一键安装器位于 Releases（双击安装，无需管理员，名单为空；需要 Python 3 和 Node.js）。**我的仪表盘**标签页根据公开录像生成战绩、各格式评分、常见对手、表现最佳的宝可梦和反复出现的失误。**实时锦标赛**标签页同时跟踪多场公开战斗，关注玩家进入战斗时提醒，并自动总结每场战斗。
