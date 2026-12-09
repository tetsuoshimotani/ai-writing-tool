# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 概要

個人用の AI ライティングツール。Python + Streamlit + Gemini API（`google-genai` SDK）で構成。
DB・認証なしのローカル実行アプリ。UI 文言・プロンプトはすべて日本語。

## コマンド

```powershell
pip install -r requirements.txt          # 依存インストール
streamlit run app.py                     # 起動（既定で http://localhost:8501）
streamlit run app.py --server.headless true   # ブラウザを自動で開かずに起動
```

テストフレームワークは未導入。構文チェックは `python -m py_compile <file>` で可能。
`lib/` を import するスクリプトを単体実行する場合はプロジェクトルートを `PYTHONPATH`
に通す（Streamlit 経由では app.py の位置が自動で通るため不要）。

動作確認済みバージョン: Python 3.10 / streamlit 1.65 / google-genai 2.33。
`st.navigation`・`st.Page` は streamlit 1.36 以降が必須。

ポートを変えたいときは `streamlit run app.py --server.port 8502`。
「Port 8501 is already in use」は前回のプロセスが残っている場合が多い:
`Get-Process streamlit,python -ErrorAction SilentlyContinue | Stop-Process` で停止。

## アーキテクチャ

Streamlit の **`st.navigation` / `st.Page`** 方式を採用（`pages/` ディレクトリ方式ではない）。
エントリーは `app.py` のみ。

- **`app.py`** — 唯一のエントリーポイント。`ui.render_sidebar()` を呼んでから
  `st.navigation([...]).run()` で `views/*.py` を切り替える。ページ追加は
  ここに `st.Page("views/xxx.py", ...)` を足す。
- **`lib/gemini_client.py`** — Gemini 通信とキー解決の単一の窓口。
  - APIキー優先順位: `st.session_state["api_key_override"]`（サイドバー入力）→ `.env` の
    `GEMINI_API_KEY`。`google`/`google.genai` は起動を軽くするため**関数内で遅延 import**。
  - 生成は `stream_generate()`（ストリーミング、通常はこちら）と `generate()`（一括）。
- **`lib/ui.py`** — 全ページ共通の UI 部品。
  - `render_sidebar()`: APIキー入力・モデル選択・temperature を `st.session_state` に保存。
  - `run_generation(prompt, system_instruction=..., result_label=...)`: **各ツールの実行の心臓部**。
    キー未設定チェック → `st.write_stream` でストリーミング表示 → コピー用パネルと
    ダウンロードボタン。例外は画面に日本語で表示する。
  - `selected_model()` / `temperature()`: session_state から現在値を取得。
- **`views/*.py`** — 各ツール 1 ページ。上から下に実行されるスクリプト。
  共通パターン: `ui.page_header(...)` → 入力ウィジェット → ボタン押下で
  条件を箇条書きにしたプロンプトを組み立て → `ui.run_generation(...)` を呼ぶ。

## Streamlit の実行モデルと共有状態（重要）

- **スクリプトは操作のたびに上から下まで毎回再実行される**。ウィジェットを押した・入力した
  だけで現在のページ全体が再走する。重い処理をトップレベルに置かない。生成は必ず
  `st.button(...)` の `if` ブロックの中だけで実行する（既存ページがこの形）。
- ページ間で値を引き継ぐ唯一の手段は **`st.session_state`**。サイドバーとツールページは
  session_state を介して疎結合になっている。以下は予約済みキー。新ページで同名を使わない:
  - `api_key_override`（サイドバーのキー入力）/ `model_choice` / `model_custom`
  - `temperature`
  これらは直接読まず、`ui.selected_model()` / `ui.temperature()` 経由で取得する。
- 生成途中の状態は保持されない。再実行されると出力は消えるため、残したい値は
  session_state に自分で保存する必要がある（現状は都度生成の設計）。

## プロンプト構築の規約

各 `views/*.py` は共通の作法でプロンプトを組み立てている。新ページもこれに合わせる:

- 条件は `reqs: list[str]` に 1 項目ずつ文字列で積み、`"\n".join(f"- {r}" for r in reqs)`
  で箇条書き化してプロンプトに埋め込む（UI のチェック/選択を条件文へ機械的に変換する形）。
- 役割・制約は `run_generation(..., system_instruction=...)` に **ペルソナ** として渡す
  （例「あなたはプロのブログライターです」）。本文側の指示と役割を分離する。
- 出力は「本文/結果のみを出力」と明示し、前置きや解説が混ざらないようにする。
- 事実が不確かな領域は「断定を避ける」「原文にない情報を加えない」を system_instruction に
  入れるのが既定方針（要約・翻訳・ブログで実施済み）。

## 新しいツールページを追加するとき

1. `views/<name>.py` を作り、既存ページ（例 `views/summarize.py`）のパターンに倣う:
   `ui.page_header()` で見出し → 入力 UI → プロンプト生成 → `ui.run_generation()`。
2. `app.py` の `pages` リストに `st.Page("views/<name>.py", title=..., icon=...)` を追加。
3. モデル・キー・temperature はサイドバー経由で自動反映されるため、各ページで扱わない。

## モデルの扱い

既定モデルは `lib/ui.py` の `MODEL_OPTIONS`（先頭 = 既定、現在 `gemini-3.5-flash-lite`）。
サイドバーの「カスタム」で任意のモデルIDを指定可能。
SDK はモデルIDを文字列で受け取るだけなので、新モデル対応に**コード変更は不要**
（モデルが提供終了した場合は `MODEL_OPTIONS` を差し替える）。

注: `gemini-2.x` 系は新規ユーザー向けに提供終了し、呼ぶと 404 を返す。既定は 3.x 系。

## よくあるエラーと対処

- `API key not valid` / `PermissionDenied` → キーが誤り・失効。サイドバーか `.env` を確認。
- `404` / `model not found` / `利用できなくなりました` → モデルが不正か提供終了。
  サイドバーで `gemini-3.5-flash-lite` に戻すか、エラーが案内する後継モデルIDをカスタム入力。
- `429` / `RESOURCE_EXHAUSTED` → 無料枠のレート上限。少し待つかモデルを flash 系に。
- 生成結果が空 → `run_generation` が警告表示する。入力やモデルを変えて再試行。
- UI に反映されない → ブラウザを再読み込み（Streamlit の再実行で復帰することが多い）。

## 注意

- APIキーは `.env`（`.gitignore` 済み）またはサイドバー入力。サイドバー値はセッション内のみ保持し
  ファイルに書かない。この分離を壊さないこと。
- Gemini 呼び出しは必ず `lib/gemini_client.py` を経由する。`views/` から `google.genai` を
  直接 import しない（キー解決・エラー処理・遅延 import の一元管理が崩れる）。
- 日本語を含むため、新規ファイルは **UTF-8** で保存する（Windows 既定の cp932 にしない）。
- `google` / `google.genai` は遅延 import している。トップレベルに移すと未インストール時や
  起動時のエラー挙動が変わるため、関数内 import のままにする。
