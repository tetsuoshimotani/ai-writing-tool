"""校正・リライトページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "校正・リライト",
    "🔍",
    "誤字脱字の修正や、より自然で読みやすい文章への推敲を行います。",
)

source = st.text_area(
    "校正・リライトしたい文章",
    height=240,
    placeholder="チェックしたい文章を貼り付けてください。",
)

mode = st.radio(
    "モード",
    [
        "校正（誤字脱字・文法の修正のみ）",
        "リライト（自然で読みやすく書き直す）",
        "推敲（より洗練された表現に磨く）",
    ],
    index=1,
)

col1, col2 = st.columns(2)
with col1:
    keep_tone = st.checkbox("元の文体・ニュアンスは維持する", value=True)
with col2:
    show_diff = st.checkbox("修正点の説明も付ける", value=True)

extra = st.text_area("その他の指示（任意）", placeholder="例：一文を短くして読みやすく")

if st.button("実行する", type="primary", use_container_width=True):
    if not source.strip():
        st.warning("文章を入力してください。")
    else:
        reqs = [f"モード：{mode}"]
        if keep_tone:
            reqs.append("元の文体・ニュアンス・一人称は変えないこと。")
        if show_diff:
            reqs.append(
                "まず修正後の文章を提示し、その後に「主な修正点」として"
                "変更理由を箇条書きで簡潔に説明すること。"
            )
        else:
            reqs.append("修正後の文章のみを出力すること。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "次の文章を校正・改善してください。\n\n"
            "【条件】\n" + "\n".join(f"- {r}" for r in reqs) + "\n\n"
            f"【対象の文章】\n{source}"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたは日本語のプロの校正者・編集者です。"
                "意味を変えずに、誤りを正し、自然で読みやすい文章に整えます。"
            ),
            result_label="🔍 校正・リライト結果",
        )
