"""メール返信作成ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "メール返信",
    "✉️",
    "受け取ったメールと、伝えたい用件を入力すると、返信文を作成します。",
)

received = st.text_area(
    "受信したメール本文",
    height=200,
    placeholder="返信したいメールの本文を貼り付けてください。",
)

intent = st.text_area(
    "返信で伝えたいこと（要点）",
    height=100,
    placeholder="例：日程は来週火曜の14時で承諾。資料は当日持参すると伝えたい。",
)

col1, col2 = st.columns(2)
with col1:
    tone = st.selectbox(
        "トーン",
        ["丁寧なビジネス敬語", "ややカジュアルなビジネス", "親しい相手向け（フランク）", "社内向け（簡潔）"],
    )
    relationship = st.text_input("相手との関係（任意）", placeholder="例：取引先の担当者")
with col2:
    length = st.select_slider("長さ", options=["簡潔", "標準", "丁寧（やや長め）"], value="標準")
    my_name = st.text_input("差出人名（任意・署名用）", placeholder="例：山田")

with st.expander("詳細オプション"):
    include_subject = st.checkbox("件名の案も付ける", value=True)
    extra = st.text_area("その他の指示（任意）", placeholder="例：お詫びのニュアンスを少し強めに")

if st.button("返信文を生成", type="primary", use_container_width=True):
    if not received.strip() and not intent.strip():
        st.warning("受信メールか、返信で伝えたいことのどちらかは入力してください。")
    else:
        reqs = [f"トーン：{tone}", f"長さ：{length}"]
        if relationship.strip():
            reqs.append(f"相手との関係：{relationship}")
        if my_name.strip():
            reqs.append(f"差出人名（署名に使用）：{my_name}")
        if include_subject:
            reqs.append("先頭に「件名：」として件名の案も付けること。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt_parts = ["以下の内容をもとに、日本語でメールの返信文を作成してください。\n"]
        if received.strip():
            prompt_parts.append(f"【受信したメール】\n{received}\n")
        if intent.strip():
            prompt_parts.append(f"【返信で伝えたいこと】\n{intent}\n")
        prompt_parts.append("【条件】\n" + "\n".join(f"- {r}" for r in reqs))
        prompt_parts.append(
            "\n宛名・本文・結びまで含め、そのまま送れる体裁で返信文のみを出力してください。"
        )

        ui.run_generation(
            "\n".join(prompt_parts),
            system_instruction=(
                "あなたは日本のビジネスメールに精通したアシスタントです。"
                "相手に失礼のない、自然で読みやすいメールを書きます。"
            ),
            result_label="✉️ 生成された返信文",
        )
