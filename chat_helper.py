# chat_helper.py
# -*- coding: utf-8 -*-

import os
from openai import OpenAI

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(BASE_DIR, "work")
KO_RAW_SRT = os.path.join(WORK_DIR, "ko_raw.srt")

API_KEY_PATH = os.path.join(BASE_DIR, "api_key.txt")

def load_api_key():
    with open(API_KEY_PATH, "r", encoding="utf-8") as f:
        return f.read().strip()

client = OpenAI(api_key=load_api_key())


def load_latest_jp_srt() -> str:
    files = [
        f for f in os.listdir(WORK_DIR)
        if f.startswith("jp_out") and f.endswith(".srt")
    ]
    if not files:
        return ""
    files.sort(key=lambda x: os.path.getmtime(os.path.join(WORK_DIR, x)))
    with open(os.path.join(WORK_DIR, files[-1]), "r", encoding="utf-8") as f:
        return f.read()


def subtitle_consult(question: str) -> str:
    if not question.strip():
        return "❌ 質問を入力してください。"

    ko_text = ""
    if os.path.exists(KO_RAW_SRT):
        with open(KO_RAW_SRT, "r", encoding="utf-8") as f:
            ko_text = f.read()

    jp_text = load_latest_jp_srt()

    messages = [
        {
            "role": "system",
            "content": (
                "あなたは朝鮮映画字幕制作の専門家です。\n"
                "翻訳は行わず、意味・用法・文脈・日本語表現について説明してください。\n"
                "字幕の最終修正は人間が行います。"
            )
        },
        {"role": "system", "content": f"【ハングル字幕】\n{ko_text}"},
        {"role": "system", "content": f"【日本語字幕】\n{jp_text}"},
        {"role": "user", "content": f"【質問】\n{question}"}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,高井戸、東京都杉並区agd
        temperature=0.3
    )

    return response.choices[0].message.content.strip()
