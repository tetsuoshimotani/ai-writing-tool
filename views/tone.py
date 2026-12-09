"""トーン変換ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "トーン変換",
    "🎭",
    "文章の意味はそのままに、文体・口調を変換します。",
)

source = st.text_area(
    "変換したい文章",
    height=200,
    placeholder="文体を変えたい文章を貼り付けてください。",
)

col1, col2 = st.columns(2)
with col1:
    target = st.selectbox(
        "変換後のトーン",
        [
            "丁寧な敬語（ビジネス）",
            "カジュアル・フレンドリー",
            "フォーマル・硬め",
            "やさしい・親しみやすい",
            "簡潔・端的",
            "熱意のある・説得的",
            "だ・である調",
            "です・ます調",
        ],
    )
with col2:
    keep_length = st.checkbox("長さはできるだけ変えない", value=True)
    multiple = st.checkbox("候補を3パターン出す", value=False)

extra = st.text_area("その他の指示（任意）", placeholder="例：絵文字を少し入れて")

if st.button("変換する", type="primary", use_container_width=True):
    if not source.strip():
        st.warning("文章を入力してください。")
    else:
        reqs = [f"変換後のトーン：{target}", "文章の意味・情報は変えないこと。"]
        if keep_length:
            reqs.append("文章の長さは元と大きく変えないこと。")
        if multiple:
            reqs.append("表現の異なる候補を3つ、番号付きで提示すること。")
        else:
            reqs.append("変換後の文章のみを出力すること。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "次の文章を、指定したトーンに変換してください。\n\n"
            "【条件】\n" + "\n".join(f"- {r}" for r in reqs) + "\n\n"
            f"【対象の文章】\n{source}"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたは文章表現の達人です。内容を保ったまま、"
                "指定された文体・口調に自然に書き換えます。"
            ),
            result_label="🎭 変換結果",
        )
