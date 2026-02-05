# jobs.jsonl 仕様

## 目的
- AI変換ジョブの入力仕様を固定し、画像とプロンプトの解決規則を明文化する

## フォーマット
- 1行1ジョブのJSON Lines
- 文字コード: UTF-8
- 改行: LF

## 必須キー
- `chunk_id` 文字列
  - 例: `chunk_001`
- `prompt` 文字列
  - `jobs_dir` からの相対パスのプロンプトファイル名
  - 例: `chunk_001.prompt.md`
- `images` 文字列配列
  - 画像ファイルの相対パスまたは絶対パス
  - 例: `["page_001.jpeg","page_002.jpeg"]`
- `images_dir` 文字列
  - 画像の基準ディレクトリ（絶対パス推奨）
  - 例: `/abs/path/out/pages`

## パス解決規則
- `prompt` は `jobs_dir / prompt` で解決する
- `images` 要素が絶対パスの場合はそのまま使用する
- `images` 要素が相対パスの場合は `images_dir / images[i]` で解決する
- `images_dir` が欠落している行は無効とみなす

## 例
```json
{"chunk_id":"chunk_001","images":["page_001.jpeg","page_002.jpeg"],"images_dir":"/abs/out/pages","prompt":"chunk_001.prompt.md"}
```
