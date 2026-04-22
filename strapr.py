# -*- coding: utf-8 -*-
"""
音声を Whisper で文字起こしし、
ko_raw.srt を生成する。

追加機能（★重要）:
・生成した SRT を即座にクリップボードへコピー
・ChatGPT をブラウザで開く（Ctrl+V するだけの状態を作る）
"""

import os
import sys
import math
import argparse
import webbrowser
from typing import List

# ★クリップボード操作
import pyperclip

from openai import OpenAI

# ─────────────────────────────────────────
# APIキー読み込み

def load_api_key(path: str = "api_key.txt") -> str:
    if not os.path.exists(path):
        print("❌ api_key.txt が見つかりません")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

API_KEY = load_api_key()
client = OpenAI(api_key=API_KEY)

# ─────────────────────────────────────────
# ユーティリティ

def s_to_srt(ts: float) -> str:
    ts = max(0.0, float(ts))
    hh = int(ts // 3600)
    mm = int((ts % 3600) // 60)
    ss = int(ts % 60)
    ms = int(round((ts - math.floor(ts)) * 1000))
    if ms == 1000:
        ss += 1
        ms = 0
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"

# ★修正ポイント①
# segments は「オブジェクトのリスト」なので
# seg.start / seg.end / seg.text を使う
def write_srt(path: str, segments: List) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            f.write(
                f"{i}\n"
                f"{s_to_srt(seg.start)} --> {s_to_srt(seg.end)}\n"
                f"{seg.text.strip()}\n\n"
            )

# ★クリップボードへコピー
def copy_to_clipboard(text: str):
    try:
        pyperclip.copy(text)
        print("📋 ko_raw.srt をクリップボードにコピーしました")
    except Exception as e:
        print("⚠ クリップボードコピー失敗:", e)

# ─────────────────────────────────────────
# Whisper 文字起こし

# ★修正ポイント②
# 戻り値は dict ではなくオブジェクト → result.segments
def transcribe(audio_path: str, language: str):
    with open(audio_path, "rb") as f:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            language=language,
            temperature=0,
        )

    return result.segments

# ─────────────────────────────────────────
# メイン処理

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("-l", "--lang", default="ko")
    args = parser.parse_args()

    audio_path = args.input
    lang = args.lang

    print("🎙 Whisper 文字起こし中...")
    segments = transcribe(audio_path, lang)

    os.makedirs("work", exist_ok=True)
    out_path = os.path.join("work", "ko_raw.srt")

    print(f"💾 SRT 書き出し: {out_path}")
    write_srt(out_path, segments)

    # ────────────────────────────
    # SRTを書き出した直後に
    # 1) 内容を読み込み
    # 2) クリップボードにコピー
    # 3) ChatGPTを開く
    # ────────────────────────────

    with open(out_path, "r", encoding="utf-8") as f:
        srt_text = f.read()

    copy_to_clipboard(srt_text)

   # print("🌐 ChatGPT を開きます（Ctrl+V → Enter だけでOK）")
   # webbrowser.open("https://chat.openai.com/")

    print("✅ 完了")

# ─────────────────────────────────────────
# エラーハンドリング付き起動

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\n❌ Whisper 内部エラー（詳細）:")
        import traceback
        traceback.print_exc()
        input("\nEnterキーで終了")
