# 画像→Markdown 変換プロンプトテンプレ

## 役割
- 画像に写っている内容をAI向けMarkdownへ変換する
- 事実のみを書き、推測は書かない

## 出力要件
- 出力はMarkdownのみ
- `references/ai_markdown_schema.md` に従う
- 表や図は見出し・説明を明示する

## スキーマ
{{SCHEMA}}

## 入力画像
以下の順で処理し、ページ境界を `<!-- page: N -->` で明示する

{{IMAGES}}
