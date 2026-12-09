"""SNS投稿・キャッチコピー生成ページ。"""

import streamlit as st

from lib import ui

ui.page_header(
    "SNS・キャッチコピー",
    "📣",
    "投稿文やタイトル、キャッチコピーの案を複数生成します。",
)

kind = st.selectbox(
    "作りたいもの",
    [
        "X（旧Twitter）投稿文",
        "Instagram キャプション",
        "Facebook / LinkedIn 投稿文",
        "ブログ・記事のタイトル案",
        "キャッチコピー / 広告コピー",
        "YouTube タイトル・概要",
    ],
)

topic = st.text_area(
    "題材・伝えたい内容",
    height=120,
    placeholder="例：新発売のオーガニックコーヒー豆。香り高く、フェアトレード認証。",
)

col1, col2 = st.columns(2)
with col1:
    tone = st.selectbox(
        "トーン",
        ["親しみやすい", "プロフェッショナル", "元気・ポジティブ", "高級感・上品", "ユーモア", "煽り控えめで誠実"],
    )
    count = st.slider("生成する案の数", min_value=1, max_value=10, value=5)
with col2:
    use_hashtags = st.checkbox("ハッシュタグを付ける", value=True)
    use_emoji = st.checkbox("絵文字を使う", value=True)
    cta = st.checkbox("行動喚起（CTA）を入れる", value=False)

extra = st.text_area("その他の指示（任意）", placeholder="例：文字数は各80字以内")

if st.button("案を生成", type="primary", use_container_width=True):
    if not topic.strip():
        st.warning("題材・伝えたい内容を入力してください。")
    else:
        reqs = [
            f"種類：{kind}",
            f"トーン：{tone}",
            f"案の数：{count}個（番号付きで列挙）",
        ]
        reqs.append("ハッシュタグを付けること。" if use_hashtags else "ハッシュタグは付けないこと。")
        reqs.append("絵文字を適度に使うこと。" if use_emoji else "絵文字は使わないこと。")
        if cta:
            reqs.append("自然な行動喚起（CTA）を含めること。")
        if extra.strip():
            reqs.append(f"追加の指示：{extra}")

        prompt = (
            "次の題材について、SNS/コピーの案を作成してください。\n\n"
            "【条件】\n" + "\n".join(f"- {r}" for r in reqs) + "\n\n"
            f"【題材】\n{topic}\n\n"
            "それぞれの案を読みやすく番号付きで出力してください。"
        )
        ui.run_generation(
            prompt,
            system_instruction=(
                "あなたは経験豊富なSNSマーケター兼コピーライターです。"
                "思わず反応したくなる、魅力的で誠実なコピーを作ります。"
                "誇大・虚偽の表現は避けます。"
            ),
            result_label="📣 生成された案",
        )
