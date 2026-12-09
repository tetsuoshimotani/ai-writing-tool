"""AIライティングツール — アプリのエントリーポイント。

起動方法:
    streamlit run app.py
"""

import streamlit as st

from lib import ui

st.set_page_config(
    page_title="AIライティングツール",
    page_icon="✍️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# すべてのページ共通のサイドバー（APIキー・モデル・温度）
ui.render_sidebar()

# ページ定義（st.navigation）。views/ 配下のスクリプトを指定する。
pages = [
    st.Page("views/home.py", title="ホーム", icon="🏠", default=True),
    st.Page("views/blog.py", title="ブログ記事作成", icon="📝"),
    st.Page("views/email.py", title="メール返信", icon="✉️"),
    st.Page("views/summarize.py", title="文章要約", icon="📄"),
    st.Page("views/proofread.py", title="校正・リライト", icon="🔍"),
    st.Page("views/tone.py", title="トーン変換", icon="🎭"),
    st.Page("views/translate.py", title="翻訳", icon="🌐"),
    st.Page("views/sns.py", title="SNS・キャッチコピー", icon="📣"),
]

pg = st.navigation(pages)
pg.run()
