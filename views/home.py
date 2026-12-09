"""ホーム（トップ）ページ。"""

import streamlit as st

from lib import gemini_client

st.title("✍️ AI ライティングツール")
st.caption("Python × Streamlit × Gemini で作る、個人用のライティング支援ツール集")

if not gemini_client.api_key_available():
    st.warning(
        "まだ Gemini API キーが設定されていません。"
        "左のサイドバーからキーを入力するか、`.env` ファイルに設定してください。",
        icon="🔑",
    )
else:
    st.success("準備完了です。左のメニューから使いたいツールを選んでください。", icon="🟢")

st.divider()

st.subheader("使えるツール")

tools = [
    ("📝", "ブログ記事作成", "テーマやキーワードから、構成付きのブログ記事を執筆します。"),
    ("✉️", "メール返信", "受信メールに対する返信文を、用件とトーンに合わせて作成します。"),
    ("📄", "文章要約", "長い文章を要点・箇条書き・一文などの形式で要約します。"),
    ("🔍", "校正・リライト", "誤字脱字の修正や、より自然で読みやすい文章への推敲を行います。"),
    ("🎭", "トーン変換", "敬語/カジュアル、ビジネス/フレンドリーなど文体を変換します。"),
    ("🌐", "翻訳", "日本語⇔英語などを、ニュアンスを保ったまま翻訳します。"),
    ("📣", "SNS・キャッチコピー", "投稿文やタイトル、キャッチコピーの案を複数生成します。"),
]

cols = st.columns(2)
for i, (icon, name, desc) in enumerate(tools):
    with cols[i % 2]:
        with st.container(border=True):
            st.markdown(f"### {icon} {name}")
            st.write(desc)

st.divider()

with st.expander("💡 使い方のヒント"):
    st.markdown(
        """
- 左サイドバーで **モデル** と **創造性（temperature）** を切り替えられます。
  - 正確さ重視なら temperature を低め、アイデア出しなら高めがおすすめです。
- API キーはサイドバー入力が `.env` より優先されます。
  サイドバーに入力した値はファイルには保存されず、このセッション内だけ保持されます。
- 生成結果は「コピー用」展開パネルやダウンロードボタンから取り出せます。
        """
    )
