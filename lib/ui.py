"""各ページで共通して使う UI 部品。"""

from __future__ import annotations

import streamlit as st

from lib import gemini_client

# サイドバーのモデル選択肢。先頭が既定値。
# 新しいモデルが出た場合は「カスタム」で任意のモデルIDを指定できる。
# 注: gemini-2.x 系は新規ユーザー向けに提供終了（404）となったため、現行の 3.x 系を既定にする。
MODEL_OPTIONS = [
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "カスタム（自分で入力）",
]


def render_sidebar() -> None:
    """全ページ共通のサイドバー（APIキー・モデル・温度）を描画する。

    選択結果は st.session_state に保存され、各ページから参照できる。
    """
    with st.sidebar:
        st.header("⚙️ 設定")

        # --- API キー ---
        env_ready = gemini_client.env_key_present()
        if env_ready:
            st.success(".env からAPIキーを読み込みました", icon="✅")
            st.caption("別のキーを使いたい場合のみ、下に入力してください。")
        else:
            st.info(".env が未設定です。下にAPIキーを入力してください。", icon="🔑")

        st.text_input(
            "Gemini API キー",
            type="password",
            key="api_key_override",
            placeholder="AIza... （任意入力・.env より優先されます）",
            help="https://aistudio.google.com/apikey で取得できます。"
            "入力した値はこのセッション内のみ保持され、ファイルには保存されません。",
        )

        if gemini_client.api_key_available():
            st.caption("🟢 APIキー：利用可能")
        else:
            st.caption("🔴 APIキー：未設定")

        st.divider()

        # --- モデル ---
        # 旧セッションに選択肢外のモデル名が残っていると selectbox が例外を出すため除去。
        if st.session_state.get("model_choice") not in MODEL_OPTIONS:
            st.session_state.pop("model_choice", None)
        choice = st.selectbox(
            "モデル",
            MODEL_OPTIONS,
            index=0,
            key="model_choice",
            help="迷ったら flash 系が高速・低コストでおすすめです。",
        )
        if choice == MODEL_OPTIONS[-1]:
            st.text_input(
                "モデルID（カスタム）",
                key="model_custom",
                placeholder="例: gemini-3.6-flash",
            )

        # --- 温度（創造性） ---
        st.slider(
            "創造性（temperature）",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            key="temperature",
            help="低いほど堅実で正確、高いほど多様で創造的な文章になります。",
        )

        st.divider()
        st.caption("Python × Streamlit × Gemini — 個人用AIライティングツール")


def selected_model() -> str:
    """現在選択中のモデルIDを返す。"""
    choice = st.session_state.get("model_choice", MODEL_OPTIONS[0])
    if choice == MODEL_OPTIONS[-1]:
        custom = st.session_state.get("model_custom", "").strip()
        return custom or MODEL_OPTIONS[0]
    return choice


def temperature() -> float:
    return float(st.session_state.get("temperature", 0.7))


def page_header(title: str, icon: str, description: str) -> None:
    """各ツールページ共通の見出し。"""
    st.title(f"{icon} {title}")
    st.caption(description)
    st.divider()


def run_generation(
    prompt: str,
    *,
    system_instruction: str | None = None,
    result_label: str = "生成結果",
) -> None:
    """プロンプトを実行し、結果をストリーミング表示＋コピー/ダウンロードを提供する。

    APIキー未設定や通信エラーは画面上に分かりやすく表示する。
    """
    if not gemini_client.api_key_available():
        st.error(
            "Gemini API キーが設定されていません。"
            "左のサイドバーに入力するか、.env に設定してください。",
            icon="🔑",
        )
        return

    st.subheader(result_label)
    placeholder = st.empty()
    collected: list[str] = []

    def _stream():
        for piece in gemini_client.stream_generate(
            prompt,
            model=selected_model(),
            system_instruction=system_instruction,
            temperature=temperature(),
        ):
            collected.append(piece)
            yield piece

    try:
        with st.spinner("生成中..."):
            placeholder.write_stream(_stream())
    except gemini_client.MissingAPIKeyError as e:
        st.error(str(e), icon="🔑")
        return
    except Exception as e:  # noqa: BLE001 — ユーザーに原因を見せたい
        st.error(f"生成中にエラーが発生しました：{e}", icon="⚠️")
        st.caption(
            "モデル名が正しいか、APIキーが有効か、"
            "利用制限に達していないかをご確認ください。"
        )
        return

    full_text = "".join(collected).strip()
    if not full_text:
        st.warning("結果が空でした。入力内容やモデルを変えて再試行してください。")
        return

    # コピーしやすいようにプレーンテキストでも提供
    with st.expander("📋 コピー用（プレーンテキスト）"):
        st.code(full_text, language=None)

    st.download_button(
        "⬇️ テキストをダウンロード",
        data=full_text,
        file_name="output.txt",
        mime="text/plain",
    )
