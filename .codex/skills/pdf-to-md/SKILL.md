---
name: pdf-to-md
description: "混在PDF(テキスト/画像/図表/グラフ)をAIが理解しやすいMarkdownへ一括変換する作業に使う。PDFの種類判定、テキスト抽出、OCR、図表の扱い、出力整形、バッチ処理の設計/実装/検証を行うときに使用する。"
---

# 目的
- 混在PDFをAI理解しやすいMarkdownへ一括変換する
- PDFを画像化してAIに視覚的に読ませ、構造化Markdownへ変換する
- 画像を直接読ませることで図表構造の喪失を防ぐ
- レイアウト忠実度より意味構造と検索性を優先する

# 前提
- 入力はテキスト/画像/図表/グラフが混在するPDF
- テキスト層の有無に関わらず画像化してAIに読み込ませる
- 出力はAI向けMarkdown(読みやすさと機械可読性の両立)
- バッチCLIで複数PDFを処理する
- 変換主経路は「PDF→画像→AI精読→Markdown」

# 進め方
## 1) 変換対象と出力設計を確定する
- 変換対象PDFの一覧、ページ範囲、出力ディレクトリ、命名規則を決める
- 画像化前提のためPDF種類判定は行わない
- 出力仕様は `$CODEX_HOME/skills/pdf-to-md/references/ai_markdown_schema.md` を基準にする

## 2) PDFを画像に変換する
- 1ページ=1画像でJPEGを作る
- 画像化はAIの視覚入力に最適化する(150-200dpi目安)
- pdf2image利用時はOSごとのpoppler導入が必要
- 変換は `$CODEX_HOME/skills/pdf-to-md/scripts/pdf_to_images.py` を使う
- popplerが無い場合は画像化ステップでエラーを出して終了する
- 依存導入は「uvがあるならuvでこのプロジェクトに導入、uvが無いならユーザにpipで導入依頼して終了」
- poppler未導入時はユーザにOS別手順を提示して終了
- 依存一覧は `$CODEX_HOME/skills/pdf-to-md/requirements.txt` に統一する
- 依存チェック順序は「CODEX_HOME → poppler → uv」でする
- poppler検知と依存案内は `$CODEX_HOME/skills/pdf-to-md/scripts/utils.py` を共通で使う
- `$CODEX_HOME` が未設定なら停止し、パスを解決できない旨を表示する

```bash
if [ -z "${CODEX_HOME:-}" ]; then
  echo "CODEX_HOMEが未設定のため停止: export CODEX_HOME=/path/to/.codex"
  exit 1
fi
```

```bash
if ! command -v pdftoppm >/dev/null 2>&1; then
  echo "popplerが無いため停止: OS別手順でインストールしてください。"
  echo "Ubuntu/Debian: sudo apt-get update && sudo apt-get install -y poppler-utils"
  echo "macOS: brew install poppler"
  echo "Windows: choco install poppler"
  exit 1
fi
```

```bash
if command -v uv >/dev/null 2>&1; then
  uv venv
  . .venv/bin/activate
  uv pip install -r $CODEX_HOME/skills/pdf-to-md/requirements.txt
else
  echo "uvが無いため停止: 手動で依存をインストールしてください。"
  echo "python3 -m pip install -r $CODEX_HOME/skills/pdf-to-md/requirements.txt"
  exit 1
fi
```

```bash
python3 $CODEX_HOME/skills/pdf-to-md/scripts/pdf_to_images.py input.pdf out/pages --dpi 180
```

## 3) 画像をAIでMarkdown化する
- 10〜20ページ単位で段階的に変換する
- 図表が多い/密度が高い場合は 5〜10ページに縮める
- 文字中心で軽い場合は 20ページまで拡張してよい
- 変換は `$CODEX_HOME/skills/pdf-to-md/references/ai_markdown_schema.md` に従わせる
- 画像内の表/図/グラフは見出し・表・図説明を明示する
- 変換ジョブとプロンプト生成は `$CODEX_HOME/skills/pdf-to-md/scripts/prepare_ai_jobs.py` を使う
- 画像化完了後、Markdown変換前に許可確認は不要（自動で続行する）

```bash
python3 $CODEX_HOME/skills/pdf-to-md/scripts/prepare_ai_jobs.py out/pages out/jobs \\
  --chunk-size 15 \\
  --schema $CODEX_HOME/skills/pdf-to-md/references/ai_markdown_schema.md \\
  --prompt-template $CODEX_HOME/skills/pdf-to-md/references/ai_prompt_template.md
```
### 3-1) Codex内でAI変換を実行する（推奨・外部AI不要）
- `out/jobs/jobs.jsonl` を上から順に処理する
- 各行の `prompt` で指示文を読み込み、`images` に列挙されたページ画像を順序通りに同一Codexセッションへ渡す
- 生成結果は `out/jobs/<chunk_id>.md` に保存する
- 生成結果はMarkdownのみを出力させ、余計な説明文を入れさせない
- 不明瞭な箇所は `[UNREADABLE: reason]` で明示させる
- `jobs.jsonl` の仕様は `$CODEX_HOME/skills/pdf-to-md/references/jobs_jsonl_spec.md` に固定する

#### Codex内実行の流れ（同一インスタンス）
- `jobs.jsonl` を1行ずつ読み、`prompt` と `images` を順に処理する
- 画像はリスト順を維持し、ページ順のMarkdownを生成する
- 結果を `out/jobs/<chunk_id>.md` に保存する

#### 補助（任意）
- 手順をMarkdownに落としたい場合のみ実行する

```bash
python3 $CODEX_HOME/skills/pdf-to-md/scripts/prepare_codex_runbook.py out/jobs/jobs.jsonl
```

### 3-1-alt) 外部AIで変換する（自動化が必要な場合）
- `jobs.jsonl` を外部APIランナーで処理する
- APIランナーは `prompt` + 画像添付でMarkdownのみを生成し、`out/jobs/<chunk_id>.md` に保存する

### 3-2) チャンクを結合する
- `out/jobs/chunk_*.md` を `chunk_id` の昇順で連結し、`out/<base>/<base>.md` にまとめる
- ページ境界コメントは保持する

## 4) Markdownを正規化する
- 見出し階層、箇条書き、表、図を明示して意味構造を保つ
- ヘッダー/フッターの繰り返しは除去する
- ページ境界はコメントで示す

## 5) バッチ処理する
- 1ファイル1Markdown、同名ディレクトリに図を出力する
- 出力Markdownは `out/<base>/<base>.md` に統一する
- バッチ完了後に `pages/` と `jobs/` を削除する
- Markdownへの画像挿入用に `images/` を作成する場合、事前確認は不要（自動で続行する）

```bash
for f in /path/to/pdfs/*.pdf; do
  base=$(basename "$f" .pdf)
  outdir="out/$base"
  mkdir -p "$outdir/images" "$outdir/pages" "$outdir/jobs"
  # 1) PDF -> images
  python3 $CODEX_HOME/skills/pdf-to-md/scripts/pdf_to_images.py "$f" "$outdir/pages" --dpi 180
  # 2) AIジョブ/プロンプト作成
  python3 $CODEX_HOME/skills/pdf-to-md/scripts/prepare_ai_jobs.py "$outdir/pages" "$outdir/jobs" \\
    --chunk-size 15 \\
    --schema $CODEX_HOME/skills/pdf-to-md/references/ai_markdown_schema.md \\
    --prompt-template $CODEX_HOME/skills/pdf-to-md/references/ai_prompt_template.md
  # 3) 生成されたjobs.jsonlを元にAI変換を実行
  # 4) チャンクを結合して最終Markdownを作成
  cat "$outdir/jobs"/chunk_*.md > "$outdir/$base.md"
done
rm -rf out/*/pages out/*/jobs
```

# 品質チェック
- 画像欠落/順序違いがないか確認する
- AIが誤解しそうな箇所は注記を追加する
- 表や図の見出しが欠落していないか確認する

# トレードオフ
- 画像化はストレージと処理時間のコストが高い
- AIの視覚読み取りはページごとに精度ブレが出やすい
- レイアウト忠実度を上げるほどMarkdownの可読性が低下する

# 参照
- `$CODEX_HOME/skills/pdf-to-md/references/ai_markdown_schema.md` を読み、出力の一貫性を保つ
- `$CODEX_HOME/skills/pdf-to-md/references/ai_prompt_template.md` を読み、AI指示文を統一する
- `$CODEX_HOME/skills/pdf-to-md/references/batch_progress_template.md` を読み、バッチ進捗を管理する
