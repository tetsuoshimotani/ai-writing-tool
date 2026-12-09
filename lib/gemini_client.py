"""Gemini API との通信をまとめたモジュール。

APIキーは次の優先順位で解決する:
  1. サイドバーで入力された値 (st.session_state["api_key_override"])
  2. 環境変数 / .env ファイルの GEMINI_API_KEY

どちらも見つからない場合は MissingAPIKeyError を送出する。
"""

from __future__ import annotations

import os
from typing import Iterator

import streamlit as st
from dotenv import load_dotenv

# .env を一度だけ読み込む（既存の環境変数は上書きしない）
load_dotenv(override=False)


class MissingAPIKeyError(RuntimeError):
    """APIキーが見つからないときに送出する例外。"""


def resolve_api_key() -> str | None:
    """利用可能な Gemini API キーを返す。無ければ None。"""
    override = st.session_state.get("api_key_override", "").strip()
    if override:
        return override
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    return env_key or None


def api_key_available() -> bool:
    return resolve_api_key() is not None


def env_key_present() -> bool:
    """.env / 環境変数に GEMINI_API_KEY があるか。"""
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def _get_client():
    """google-genai のクライアントを生成する。遅延importで起動を軽くする。"""
    key = resolve_api_key()
    if not key:
        raise MissingAPIKeyError(
            "Gemini API キーが設定されていません。"
            "サイドバーに入力するか、.env ファイルに GEMINI_API_KEY を設定してください。"
        )
    from google import genai  # 遅延import

    return genai.Client(api_key=key)


def stream_generate(
    prompt: str,
    *,
    model: str,
    system_instruction: str | None = None,
    temperature: float = 0.7,
) -> Iterator[str]:
    """テキストをストリーミング生成し、チャンク文字列を順に yield する。

    st.write_stream にそのまま渡せる形。
    """
    from google.genai import types  # 遅延import

    client = _get_client()
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction or None,
    )
    stream = client.models.generate_content_stream(
        model=model,
        contents=prompt,
        config=config,
    )
    for chunk in stream:
        text = getattr(chunk, "text", None)
        if text:
            yield text


def generate(
    prompt: str,
    *,
    model: str,
    system_instruction: str | None = None,
    temperature: float = 0.7,
) -> str:
    """一括でテキストを生成して文字列として返す（ストリーミング不要な用途向け）。"""
    from google.genai import types

    client = _get_client()
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction or None,
    )
    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )
    return resp.text or ""
