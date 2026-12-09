# ✍️ AIライティングツール

Python × Streamlit × Gemini API で作る、個人用のライティング支援ツール集です。
データベース・認証なしで、ローカルですぐに使えます。

## 搭載ツール

| ツール | 説明 |
| --- | --- |
| 📝 ブログ記事作成 | テーマ・キーワードから構成付きの記事を執筆 |
| ✉️ メール返信 | 受信メールと用件から返信文を作成 |
| 📄 文章要約 | 長文を箇条書き・一文・段落などで要約 |
| 🔍 校正・リライト | 誤字脱字の修正、自然な文章への推敲 |
| 🎭 トーン変換 | 敬語/カジュアルなど文体・口調を変換 |
| 🌐 翻訳 | ニュアンスを保った多言語翻訳 |
| 📣 SNS・キャッチコピー | 投稿文・タイトル・コピーの案出し |

## セットアップ

### 1. APIキーを取得
[Google AI Studio](https://aistudio.google.com/apikey) で Gemini API キーを取得します。

### 2. 依存パッケージをインストール
```powershell
pip install -r requirements.txt
```

### 3. APIキーを設定（どちらか一方でOK）
- **`.env` ファイル（推奨）**: `.env.example` を `.env` にコピーし、キーを記入
  ```
  GEMINI_API_KEY=あなたのAPIキー
  ```
- **サイドバー入力**: アプリ起動後、左のサイドバーにキーを貼り付け
  （この値は `.env` より優先され、セッション内のみ保持。ファイルには保存されません）

### 4. 起動
```powershell
streamlit run app.py
```
ブラウザで開きます（通常 http://localhost:8501 ）。

## 設定（サイドバー）
- **モデル**: `gemini-3.5-flash-lite`（既定）など。「カスタム」で任意のモデルIDも指定可。
- **創造性（temperature）**: 低いほど堅実、高いほど多様な文章に。

## ディレクトリ構成
```
PythonAiApp/
├── app.py                # エントリーポイント（ナビゲーション）
├── requirements.txt
├── .env.example          # → .env にコピーして使う
├── lib/
│   ├── gemini_client.py  # Gemini API 通信・キー解決
│   └── ui.py             # 共通サイドバー・結果表示
└── views/                # 各ツールのページ
    ├── home.py
    ├── blog.py
    ├── email.py
    ├── summarize.py
    ├── proofread.py
    ├── tone.py
    ├── translate.py
    └── sns.py
```

## 補足
- `.env` は `.gitignore` 済みです。APIキーを誤ってコミットしないようご注意ください。
- 一覧にない別のモデルを使いたい場合は、サイドバーの「モデル」で
  「カスタム」を選び、モデルIDを入力してください。
- `gemini-2.x` 系は新規ユーザー向けに提供終了し、呼び出すと 404 になります。
  既定は現行の 3.x 系です。モデルが提供終了したら `lib/ui.py` の `MODEL_OPTIONS` を更新してください。
