# CLAUDE.md

Reversi UART Protocol (RUP) — UART 上のリバーシ通信プロトコル仕様書のリポジトリ。

## このリポジトリの構造

- 本体は `README.md` (英語) / `README.ja.md` (日本語) のバイリンガル仕様書
- `CHANGELOG.md` — バージョンごとの変更履歴
- `diagrams/` — PlantUML ソースと生成 PNG
  - `<name>.en.puml` → `<name>.en.png`（英語版）
  - `<name>.ja.puml` → `<name>.ja.png`（日本語版）
- `conformance/` — 適合試験の試験ベクタ（`vectors-v02.json`）と、その形式の説明
  （`README.md` / `README.ja.md`。**両方を直す**）
- `docs/` — 検討資料（`検討事項.md` / `設計レビュー.md` / `NBoard-*.md` / `GTP比較.md`）とイメージ画像（`docs/images/`）
  - 2026-12-09 からの調査メモは `docs/NN-タイトル.md`（通し番号、idea-memo スキルの 6 節構成）。
    新しいメモは最大の番号 +1 にする。番号のない古い資料は、配布済みの資料からリンクされているので改名しない
- `doc/` — 2026-12-02 に `docs/` へ改名した古いフォルダ。配布済みの PDF などの古い URL のために、
  「移動しました」の案内のページと画像の写しだけを残している。**編集しない**

## 編集時の注意

- 仕様変更は **README.md / README.ja.md の両方** に反映する（言語間の意味
  乖離を防ぐ）
- §7.x の番号付き表を編集するときは、§5.1 等から `§7.2 #N` 参照される
  番号も追従更新
- 状態遷移表 (§12) と状態遷移図 (§11 PlantUML) は意味が一致するように両方更新
- PlantUML 編集後は `cd diagrams && plantuml *.puml` で PNG 再生成

## スライド (`slides/`)

- デザインの CSS は `slides/rup-theme.css` で編集する。`slides/build.sh` が
  `sync-style.py` で各 `.md` の front-matter に写してから PDF を作る
- **資料の版**（表紙の「この資料: vx.y.z」）: x.y は RUP の版に揃える。
  資料を直したら **z を +1** する（例: v0.2.1 → v0.2.2）。
  RUP の版が上がったら x.y を合わせ、z は 1 から数え直す

## イメージ画像 (`docs/images/`)

- `social-preview.png`（英）と `social-preview.ja.png`（日）は、
  `gen_social_preview.py` で SVG と PNG を作る（PNG は Chrome の headless で書き出す）
- 画像の中に RUP の版が 2 か所ある（タグ「Draft v0.2」と端末の「> +VE02」）。
  **RUP の版が上がったら作り直す**: `python3 docs/images/gen_social_preview.py --version 0.3`
- 資料の版（z）を上げるだけなら作り直さなくてよい

## やってはいけないこと

- `git push` を勝手に実行しない（ユーザが明示的に指示したときのみ）
- 仕様の意味を変える編集を黙って行わない（提案 → 確認 → 適用の手順）
