"""文章要約ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "文章要約",
    "📄",
    "長い文章を貼り付けると、指定した形式で要約します。",
)

source = st.text_area(
    "要約したい文章",
    height=260,
    placeholder="記事・議事録・レポートなどの本文を貼り付けてください。",
)

col1, col2 = st.columns(2)
with col1:
    style = st.selectbox(
        "要約の形式",
        ["要点を箇条書き", "一文で（ワンライン）", "短い段落（3〜5文）", "見出し付きの要約"],
    )
with col2:
    level = st.select_slider(
        "要約の強さ",
        options=["ざっくり", "標準", "詳しめ"],
        value="標準",
    )

with st.expander("詳細オプション"):
    keep_numbers = st.checkbox("数値・固有名詞・日付はできるだけ残す", value=True)
    add_keywords = st.checkbox("末尾にキーワードを抽出して並べる", value=False)
    lang = st.selectbox("出力言語", ["元の文章と同じ", "日本語", "英語"])
    extra = st.text_area("その他の指示（任意）", placeholder="例：専門用語はやさしく言い換えて")

if st.button("要約する", type="primary", use_container_width=True):
    if not source.strip():
        st.warning("要約したい文章を入力してください。")
    else:
        reqs = [f"形式：{style}", f"要約の強さ：{level}"]
        if keep_numbers:
            reqs.append("数値・固有名詞・日付などの重要情報はできるだけ保持すること。")
        if add_keywords:
            reqs.append("要約の最後に「キーワード：」として主要キーワードを列挙すること。")
        if lang != "元の文章と同じ":
            reqs.append(f"出力言語：{lang}")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "次の文章を要約してください。\n\n"
            "【条件】\n" + "\n".join(f"- {r}" for r in reqs) + "\n\n"
            f"【対象の文章】\n{source}\n\n"
            "要約結果のみを出力してください。"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたは要約の専門家です。元の文章の意図を歪めず、"
                "重要な情報を漏らさずに簡潔にまとめます。原文にない情報は加えません。"
            ),
            result_label="📄 要約結果",
        )
