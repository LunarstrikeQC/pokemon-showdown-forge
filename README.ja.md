# Pokemon Showdown Forge — 日本語

> **非公式ファンツール**（旧称 Showdown Registry Toolkit）。Pokémon、Nintendo、Game Freak、Smogon、Pokémon Showdownとは無関係です。PokémonとPokémon Showdownは各所有者の商標であり、保護されたロゴや素材は含まれていません。

競技Pokémon Showdownプレイヤー向けの無料オープンソース・デスクトップツール。プレイヤー、メタ、リプレイを1つのウィンドウで、既定では**公開データのみ**を使います。

**言語：** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

8言語のインターフェース（既定は英語）、上部に言語セレクター、Showdown風テーマは100％自作で保護素材なし。非公式の独立ツールです。

## 機能

- **ユーザー名バンクは空で出荷**：リポジトリにユーザー名はなく、`data/usernames.txt.example`は空です。自分のリストを作ってください。リストは自分のマシンに残り、Gitで無視され、アップロードされません。
- **ユーザー名コレクター**：ゲスト読み取り専用、チャット送信なし、すべての公開ルーム（メイン＋サブルーム）を列挙し、公開バトルをサンプリング、重複排除して`data/usernames.txt`を更新。**すべての公開ルームを一度に**（既定）か、一覧更新後に**特定の1ルーム**を選べます。特定ルームは正確に保たれます。
- **手動入力**：1件、カンマ区切り、または1行に1件。Showdownの正規化IDで重複排除して追加。
- **全ユーザー名を確認 → 1つのZIP**：replay.pokemonshowdown.comで1件ずつ確認し、公開リプレイすべてを1つのZIP（`replays/*.log`、`manifest.json`、`index.csv`）へ。保存先は選択可能で、**キャンセルするとダウンロードもキャンセル**されZIPは作られません。進捗バー、リプレイIDで重複排除。
- **全リプレイをHTMLでダウンロード**：バトルごとに1つのHTML（`replays-html/*.html`＋manifest＋index）。IDと同一内容（SHA-256）で重複排除。
- **プロフィール、スカウト、リプレイ検索**：プレイ形式、頻出対戦相手、平均レーティング、判明した種族／リード／技／持ち物。プレイヤー、対戦相手、形式、ポケモン、技、勝者、レーティングで絞り込み。
- **ローカル分析、ラダー、Smogon使用率**：種族、技、リード、勝者。公開ラダーの上位（Elo、GXE、勝敗）。月次使用率はローカルキャッシュ付き。ローカル・ラダー日誌。
- **チーム／ペーストとチーム保管庫**：エクスポート／ペースト分析とチームのローカル保存。
- **ダメージ計算と素早さランク**：公式`@smogon/calc`エンジンをnpm依存として使用、リポジトリには含みません。
- **バトルアナライザー**：リプレイID／URL、ログ、HTML、ペースト。推定レベル、構築の良いチーム（透明なスコア）、強み、弱み、具体的な改善点。判明情報のみ。
- **リアルタイム分析**：公開ライブバトルを観戦（読み取り専用、アカウント不要）、毎ターン分かりやすい要約、誰がリードか、推定勝率、K.O.、HP、hazards、ブースト、重要場面。リプレイはターンごとに再生可能。
- **マイダッシュボード**：戦績、勝率、形式別レーティング、頻出対戦相手、活躍ポケモン、繰り返すミス、コーチング。アプリ内でShowdownアカウントへ任意接続：パスワードは保存されず、セッションはメモリのみ。形式別Elo、アカウントのチーム、公開**と非公開**リプレイを収集。
- **ライブトーナメント**：複数の公開バトルを同時追跡。フォロー中のプレイヤーが対戦に入ると通知、各バトル終了時に自動要約。
- **独立ツール**：フリーなツール（damage-calc、poke-env、pkmnツール、pokepasteなど）を各リポジトリからダウンロード（自動実行なし）、または公式ページを開く。ライセンス表示。

## 組み込みルール（フェアプレイ）

- 既定では公開データのみ。非公開リプレイは自分で接続した自分のアカウントのものだけ。回避手段なし。
- 制限付きで礼儀正しく：並行数制限、リクエスト上限、重複排除、ローカルログ再利用、**HTTP 403/429で即停止**。
- 自動削除なし：リプレイとZIPは自分で消すまで残ります。手動ボタン**⚠ ローカルリプレイをすべて削除…**は取り消し不可の警告と明示確認付き（ユーザー名とZIPは保持）。

## サーバーとフォーマットは自動更新

サーバー選択：既定は**メイン**、登録済みサイドサーバー、またはカスタム／未登録アドレス（`https://host:port`、ローカルのみ、公開なし）。公式の稼働サーバー一覧は**起動時と15分ごとに確認**、ローカルキャッシュは公開されず、選択は保持、即時更新ボタン付き。**すべての公式バトルフォーマット**も同様：起動時と15分ごとに確認、ダウンロードと検索にフィルター適用（既定は全フォーマット）。

## インストール

**ネイティブインストーラー：** Windows `Pokemon-Showdown-Forge-Setup.exe`、macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip`（.appをアプリケーションへドラッグ）、Linux `pokemon-showdown-forge_1.0.0_amd64.deb`、スマホはPWA（Chrome > アプリをインストール / Safari > ホーム画面に追加）。すべて内蔵、追加ダウンロード不要。

**ポータブル版（推奨）：インストール不要。** GitHub Releasesからお使いのOS用ポータブルZIPをダウンロードし、展開してランチャーをダブルクリックしてください。Tkinter付きPython、Node.js、ダメージ計算の依存関係は**同梱**されています。リストは空で始まります。

ソースから実行する場合（Tkinter付きPython 3.10+、Node.js 18+）：

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

またはGitHub Releasesのワンクリック・インストーラー（Windows／Linux／macOS、`python3 installers/build_installers.py`でも作成可）：ダブルクリック、管理者権限なしのユーザーインストール、デスクトップ／メニュー起動、空リストで開始。

## コマンドライン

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

`REGISTRE_BASE`でローカルデータの場所を選べます（既定`./data`）。

## リポジトリ構成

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

## ライセンスと提携

このリポジトリのコードはMIT。サードパーティ製ツールは含みません。`THIRD_PARTY.md`参照（多くはMIT、ShowdownクライアントとShowdexはAGPLでリポジトリ外）。`@smogon/calc`はnpm依存です。

PokémonとPokémon Showdownは各所有者の商標です。非公式の独立したサードパーティ製ツールで、Nintendo、Game Freak、Smogon、Pokémon Showdownとは無関係です。

## Android と iOS（PWA）

`mobile/` はインストール可能な電話用Webアプリです。Android Chrome→インストール、iOS Safari→共有→ホーム画面に追加。サーバー／形式は起動時と15分ごとに更新、電話内の名前リストは空から開始、公開リプレイ、分析、公開ダッシュボード、大会ライブを8言語で使えます。詳細は `mobile/README.md`。

## Meta / Bo3 / MultiCalc

主要Showdownツールの優先機能を自作で再実装（コード複写なし）：メタエクスプローラー（傾向・アーキタイプ・リード・対策）、Bo3ジャーナル（セット・リードペア・勝率・メモ・プランナー）、MultiCalc（一括ダメージ）、チーム共有HTMLページ、使用率加重チーム生成、公開大会チーム取り込み、確率／運要素評価。新タブ、8言語。CLI：`meta`、`bo3`、`multicalc`、`generate`、`probabilites`。
