"""ブログ記事作成ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "ブログ記事作成",
    "📝",
    "テーマやキーワードを入力すると、構成を考えてブログ記事を執筆します。",
)

theme = st.text_input("記事のテーマ・タイトル", placeholder="例：初心者向けのベランダ菜園の始め方")

col1, col2 = st.columns(2)
with col1:
    keywords = st.text_input("含めたいキーワード（任意・カンマ区切り）", placeholder="例：プランター, 水やり, 失敗しないコツ")
    audience = st.text_input("想定読者（任意）", placeholder="例：家庭菜園が初めての20〜30代")
with col2:
    length = st.select_slider(
        "文字数の目安",
        options=["〜800字", "約1,500字", "約3,000字", "約5,000字"],
        value="約1,500字",
    )
    tone = st.selectbox(
        "文体",
        ["丁寧（です・ます調）", "カジュアル（親しみやすい）", "専門的・解説的", "だ・である調"],
    )

with st.expander("詳細オプション"):
    structure = st.checkbox("見出し（H2/H3）で構成する", value=True)
    include_intro = st.checkbox("導入文と結論（まとめ）を入れる", value=True)
    seo = st.checkbox("SEOを意識した自然なキーワード配置にする", value=True)
    extra = st.text_area("その他の指示（任意）", placeholder="例：実体験のようなエピソードを交えて")

if st.button("記事を生成", type="primary", use_container_width=True):
    if not theme.strip():
        st.warning("記事のテーマを入力してください。")
    else:
        reqs = [f"テーマ/タイトル：{theme}", f"文字数の目安：{length}", f"文体：{tone}"]
        if keywords.strip():
            reqs.append(f"含めたいキーワード：{keywords}")
        if audience.strip():
            reqs.append(f"想定読者：{audience}")
        if structure:
            reqs.append("Markdownの見出し（##, ###）を使って構成を整理すること。")
        if include_intro:
            reqs.append("冒頭に読者を惹きつける導入文、末尾にまとめを入れること。")
        if seo:
            reqs.append("キーワードを不自然にならない範囲で自然に盛り込むこと。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "以下の条件でブログ記事を日本語で執筆してください。\n\n"
            + "\n".join(f"- {r}" for r in reqs)
            + "\n\n読みやすく、具体例を交えた記事本文のみを出力してください。"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたはプロのブログライター兼編集者です。"
                "読者にとって価値があり、具体的で信頼できる記事を書きます。"
                "事実が不確かな点は断定を避けます。"
            ),
            result_label="📝 生成された記事",
        )
