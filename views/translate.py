"""翻訳ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "翻訳",
    "🌐",
    "ニュアンスを保ったまま翻訳します。言語と文体を指定できます。",
)

source = st.text_area(
    "翻訳したい文章",
    height=200,
    placeholder="翻訳したいテキストを入力してください。",
)

col1, col2 = st.columns(2)
with col1:
    src_lang = st.selectbox(
        "元の言語",
        ["自動判定", "日本語", "英語", "中国語", "韓国語", "フランス語", "スペイン語", "ドイツ語"],
    )
with col2:
    tgt_lang = st.selectbox(
        "翻訳先の言語",
        ["英語", "日本語", "中国語", "韓国語", "フランス語", "スペイン語", "ドイツ語"],
    )

col3, col4 = st.columns(2)
with col3:
    register = st.selectbox(
        "文体・丁寧さ",
        ["自然（標準）", "フォーマル・丁寧", "カジュアル", "ビジネス", "口語的"],
    )
with col4:
    show_notes = st.checkbox("補足（直訳・言い換えの注記）を付ける", value=False)

extra = st.text_area("その他の指示（任意）", placeholder="例：専門用語は原語を括弧で併記")

if st.button("翻訳する", type="primary", use_container_width=True):
    if not source.strip():
        st.warning("翻訳したい文章を入力してください。")
    else:
        reqs = [
            f"元の言語：{src_lang}",
            f"翻訳先の言語：{tgt_lang}",
            f"文体：{register}",
            "原文の意味とニュアンスを保ち、自然な訳文にすること。",
        ]
        if show_notes:
            reqs.append("訳文の後に、意訳した箇所や注意点を簡潔に補足すること。")
        else:
            reqs.append("訳文のみを出力すること。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "次の文章を翻訳してください。\n\n"
            "【条件】\n" + "\n".join(f"- {r}" for r in reqs) + "\n\n"
            f"【対象の文章】\n{source}"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたはプロの翻訳者です。逐語訳ではなく、"
                "対象言語として自然で、原文のニュアンスを損なわない訳を作ります。"
            ),
            result_label="🌐 翻訳結果",
        )
