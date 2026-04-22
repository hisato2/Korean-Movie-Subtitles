# -*- coding: utf-8 -*-
"""
ko_raw.srt を ChatGPT で日本語に翻訳し、
jp_outX.srt（ローテーション）として保存する。

機能:
・前回の jp_out*.srt は必ず削除
・追加指示（表記統一など）をログとして保存
・保存された補足ルールは毎回自動反映
・SRT先頭が必ず数字（1）から始まるよう完全安全化
"""

import os
import re
from openai import OpenAI
from utils import prepare_jp_out

# ─────────────────────────────────────────
# パス設定

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(BASE_DIR, "work")
PROMPT_FILE = os.path.join(BASE_DIR, "prompts", "ko_to_ja.txt")
EXTRA_RULES_FILE = os.path.join(BASE_DIR, "prompts", "extra_rules.txt")
KO_RAW_SRT = os.path.join(WORK_DIR, "ko_raw.srt")

# ─────────────────────────────────────────
# APIキー読み込み

def load_api_key(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError("api_key.txt が見つかりません")
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

API_KEY = load_api_key(os.path.join(BASE_DIR, "api_key.txt"))
client = OpenAI(api_key=API_KEY)

# ─────────────────────────────────────────
# 補足ルール管理

def load_extra_rules() -> str:
    """保存されている補足ルールをすべて読み込む"""
    if not os.path.exists(EXTRA_RULES_FILE):
        return ""
    with open(EXTRA_RULES_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()

def append_extra_rule(text: str) -> None:
    """新しい補足ルールをログに追記"""
    if not text.strip():
        return
    os.makedirs(os.path.dirname(EXTRA_RULES_FILE), exist_ok=True)
    with open(EXTRA_RULES_FILE, "a", encoding="utf-8") as f:
        f.write("\n- " + text.strip())

# ─────────────────────────────────────────
# 翻訳本体

def translate_srt(extra_instruction: str = ""):
    """
    ko_raw.srt を翻訳し、jp_outX.srt を生成する。
    extra_instruction があればログに保存し、全文を作り直す。

    戻り値:
        (out_path, translated_text)
    """

    # --- 入力チェック ---
    if not os.path.exists(KO_RAW_SRT):
        raise FileNotFoundError("ko_raw.srt が見つかりません")

    if not os.path.exists(PROMPT_FILE):
        raise FileNotFoundError("翻訳プロンプト（ko_to_ja.txt）が見つかりません")

    # --- 原文SRT ---
    with open(KO_RAW_SRT, "r", encoding="utf-8") as f:
        ko_text = f.read()

    # --- 固定プロンプト ---
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # --- 追加ルール保存 ---
    if extra_instruction and extra_instruction.strip():
        append_extra_rule(extra_instruction)

    stored_rules = load_extra_rules()

    # --- メッセージ構築 ---
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if stored_rules:
        messages.append(
            {
                "role": "system",
                "content": (
                    "以下は翻訳時に常に守る補足ルールです。\n"
                    "必ずすべてを厳守してください。\n\n"
                    f"{stored_rules}"
                )
            }
        )

    messages.append(
        {
            "role": "user",
            "content": (
                "以下は字幕原文（SRT形式）です。\n"
                "番号とタイムコードは変更せず、テキストのみ翻訳してください。\n\n"
                f"{ko_text}"
            )
        }
    )

    # --- ChatGPT 呼び出し ---
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0
    )

    translated_srt = response.choices[0].message.content

    # ── SRT先頭完全安全化 ──────────────────

    # 1) 先頭の空白・改行をすべて削除
    translated_srt = translated_srt.lstrip()

    # 2) 念のため「最初の字幕番号＋タイムコード」から切り出し
    m = re.search(
        r"^\d+\s*\n\d{2}:\d{2}:\d{2},\d{3}",
        translated_srt,
        re.MULTILINE
    )
    if m:
        translated_srt = translated_srt[m.start():]

    # --- 出力先（ローテーション） ---
    out_path = prepare_jp_out(WORK_DIR)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(translated_srt)

    return out_path, translated_srt

# ─────────────────────────────────────────
# 単体テスト用

if __name__ == "__main__":
    path, text = translate_srt(
        extra_instruction="里党秘書は里党書記と表記してください。今後すべて統一してください。"
    )
    print("生成ファイル:", path)
    print(text[:500])
