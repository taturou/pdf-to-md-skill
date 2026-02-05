# pdf-to-md スキル開発プロジェクト

PDF（テキスト/画像/図表/グラフ）をAIが理解しやすいMarkdownへ一括変換する `pdf-to-md` スキル (Agent Skill) です。

## 概要

- 変換主経路は `PDF → 画像 → AI精読 → Markdown` です。
- レイアウト忠実度より意味構造と検索性を優先します。
- 画像化前提のため、テキスト層の有無に依存しません。

## ディレクトリ構成

- `.codex/skills/pdf-to-md/SKILL.md`: スキル仕様と運用手順の本体
- `.codex/skills/pdf-to-md/scripts/`: 変換の補助スクリプト群
- `.codex/skills/pdf-to-md/references/`: 出力仕様・プロンプト・ジョブ仕様
- `.codex/skills/pdf-to-md/requirements.txt`: 依存パッケージ
- `out/`: 生成物の出力先（例）

## 依存関係
- `direnv`
- `poppler`（`pdftoppm` が必要）
- `python3`
- `uv`（推奨。無い場合は `pip` で手動導入）

## セットアップ
ディレクトリに `cd` すると、direnv により `$CODEX_HOME` を自動設定します。

## スキルの基本フロー
1. PDFを画像化する
1. 画像からAIを用いてMarkdownを生成する
1. チャンクを結合して最終的に一つのMarkdownにまとめる

## 運用上の注意
- 画像化はストレージと処理時間のコストが高い
- AIの視覚読み取りはページごとの精度ブレが出る
- 見出し/表/図の意味構造を保ち、ヘッダー/フッターの反復は除去する

## リリース手順
1. タグ作成前に `.github/release-notes.md` の `<PLACEHOLDER>` を更新する
1. バージョンタグを作成する  
   `git tag v0.1.0`
1. リモートへタグを push する  
   `git push origin v0.1.0`
1. GitHub Actions `release-pdf-to-md-skill` が実行され、以下が Release に添付される  
   - `pdf-to-md-skill.tar.gz`  
   - `pdf-to-md-skill.zip`  
   - `SHA256SUMS.txt`
