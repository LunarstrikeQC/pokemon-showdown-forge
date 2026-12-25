# Showdown Registry Toolkit — 日本語

競技ポケモンShowdownプレイヤー向けの無料オープンソース・デスクトップツール。公開データのみ使用。

ユーザー名リストは**空**で出荷されます。`src/collect_usernames.mjs`（公開ルーム、ゲスト、読み取り専用）で `data/usernames.txt` に自分のリストを作成してください。プレイヤー／バンクタブで、ユーザー名を1件、カンマ区切りで複数、または1行に1件入力・貼り付けし、重複なしで `data/usernames.txt` に追加することもできます。**全ユーザー名を確認 → ZIP** ボタン：replay.pokemonshowdown.com で各ユーザーを1人ずつ確認し、公開リプレイをすべて1つのZIPにダウンロードします。保存先は選択可能、**キャンセルするとダウンロードもキャンセル**され、ZIPは作成されません。進捗バー、同時実行制限、重複排除、403/429で即時停止、自動削除なし、すべて自分で削除するまで保持。手動ボタン **⚠ ローカルリプレイをすべて削除…** は取り消せない削除の明確な警告と明示的な確認を表示（ユーザー名とZIPは保持）。その他：プレイヤープロフィール、ローカルリプレイ分析、ラダー、Smogon使用率、ペースト分析、ダメージ計算、素早さランク。インターフェースは8言語、既定は英語。

Showdown風テーマのインターフェース（紺のグラデーション、青・緑・赤に色分けされたボタン、ルーム風タブ）。完全オリジナルで保護素材は不使用。非公式ツールです。

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
収集の選択：既定では**すべての公開ルームを一度に**収集。またはプレイヤー／バンクタブでルーム一覧を更新し、**特定のルームだけ**を収集できます（`node src/collect_usernames.mjs --list-rooms`、次に `--room lobby`）。特定ルームはそのまま正確で、公開バトルのプレイヤーは全ルームモードでのみ抽出されます。

## サーバーと新ツール

サーバー選択：既定はメイン。公式リストの登録済みアクティブ・サイドサーバー、またはカスタム／未登録アドレス（`https://host:port`、ローカルのみ）を選べます。収集・ルーム一覧・リプレイ確認は選択に従います。新ツール：Replay Finder（プレイヤー／相手／フォーマット／ポケモン／技／勝者／レーティングで絞り込み）、Scout（公開リプレイから判明したチームと勝率）、Team Vault（チームのローカル保存）、Ladder Journal（ラダーのローカル記録）。公開データのみ。

サーバー一覧は自動更新されます：起動時と15分ごとに公式公開リストと照合し、ローカルキャッシュ（`data/server-list-cache.json`、非公開）に保存、新規・消滅したサーバーを反映しつつ選択を保持します。

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## 全リプレイをHTMLでダウンロード

自動ダウンロードボタンはリストの全ユーザーを確認し、公開リプレイを**バトルごとに1つのHTMLファイル**としてダウンロードします（単一ZIP内の `replays-html/*.html`、`manifest.json`、`index.csv`）。重複はリプレイIDと同一内容（SHA-256）で排除されます。CLI: `--verify-all` に `--file-format html` を追加してください。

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

## ワンクリックインストーラー、個人ダッシュボード、ライブトーナメント

Windows/Linux/macOS用ワンクリックインストーラーはReleasesにあります（ダブルクリック、管理者不要、リストは空。Python 3とNode.jsが必要）。**マイダッシュボード**タブは公開リプレイから戦績、フォーマット別レーティング、頻出対戦相手、活躍ポケモン、繰り返すミスを作成します。**ライブトーナメント**タブは複数の公開バトルを同時追跡し、フォロー中のプレイヤーが対戦に入ると通知し、各バトルを自動要約します。
