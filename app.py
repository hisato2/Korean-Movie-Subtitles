# app.py
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import gradio as gr

# ─────────────────────────────────────────
# パス設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(BASE_DIR, "work")
os.makedirs(WORK_DIR, exist_ok=True)

STRAPR = os.path.join(BASE_DIR, "strapr.py")
INPUT_WAV = os.path.join(WORK_DIR, "input.wav")
KO_RAW_SRT = os.path.join(WORK_DIR, "ko_raw.srt")


# ─────────────────────────────────────────
def run_whisper_and_translate():
    if not os.path.exists(INPUT_WAV):
        return "❌ input.wav が見つかりません", "", ""

    try:
        subprocess.run(
            [sys.executable, STRAPR, "-i", INPUT_WAV, "-l", "ko"],
            check=True
        )
    except Exception as e:
        return f"❌ Whisper エラー:\n{e}", "", ""

    if not os.path.exists(KO_RAW_SRT):
        return "❌ ko_raw.srt が生成されませんでした", "", ""

    with open(KO_RAW_SRT, "r", encoding="utf-8") as f:
        ko_text = f.read()

    return "✅ ハングル字幕生成完了", ko_text, ""


# ─────────────────────────────────────────
def save_jp_srt(jp_text: str):
    """
    新しいファイル名で保存し、前回の SRT は自動削除する
    （Premiere Pro の再リンク強制用）
    """
    import time

    last_file_path = os.path.join(WORK_DIR, ".last_jp_srt")

    # ── 前回ファイルを削除
    if os.path.exists(last_file_path):
        try:
            with open(last_file_path, "r", encoding="utf-8") as f:
                old_path = f.read().strip()

            if old_path and os.path.exists(old_path):
                os.remove(old_path)
        except Exception as e:
            print(f"⚠️ 旧ファイル削除失敗: {e}")

    # ── 新しいファイル名（タイムスタンプ）
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"jp_out_{timestamp}.srt"
    filepath = os.path.join(WORK_DIR, filename)

    # ── 保存
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(jp_text.strip() + "\n")

    # ── 最新ファイルを記録
    with open(last_file_path, "w", encoding="utf-8") as f:
        f.write(filepath)

    return f"💾 保存しました：{filename}（前回ファイルは削除済）"


# ─────────────────────────────────────────
with gr.Blocks(title="朝鮮映画 字幕制作ツール") as app:
    gr.Markdown("## 🎬 朝鮮映画 字幕制作ツール（ローカル）")

    # コピー用CSS
    gr.HTML("""
    <style>
      #ko-wrap { position: relative; }
      #copy-btn {
        position: absolute;
        top: 8px;
        right: 8px;
        z-index: 50;
        font-size: 12px;
        padding: 4px 8px;
      }
    </style>
    """)

    status = gr.Textbox(label="ステータス", interactive=False)
    whisper_btn = gr.Button("▶ Whisper（音声 → 字幕）")

    with gr.Row():
        with gr.Column():
            with gr.Group(elem_id="ko-wrap"):
                copy_btn = gr.Button("📋 コピー", elem_id="copy-btn")
                ko_box = gr.Textbox(
                    label="ハングル字幕（ko_raw.srt）",
                    lines=20,
                    interactive=True,
                    elem_id="ko_box"
                )

        jp_box = gr.Textbox(
            label="日本語字幕（編集用）",
            lines=20,
            interactive=True
        )

    whisper_btn.click(
        fn=run_whisper_and_translate,
        inputs=[],
        outputs=[status, ko_box, jp_box]
    )

    # ── コピー処理（Gradio 6.x 対応）
    copy_btn.click(
        None,
        None,
        None,
        js="""
        () => {
            const textarea = document.querySelector("#ko_box textarea");
            if (!textarea) {
                alert("コピー対象が見つかりません");
                return;
            }
            navigator.clipboard.writeText(textarea.value)
              .then(() => {
                const btn = document.getElementById("copy-btn");
                const original = btn.innerText;
                btn.innerText = "✅ コピー済";
                setTimeout(() => btn.innerText = original, 1200);
              })
              .catch(() => alert("コピーに失敗しました"));
        }
        """
    )

    # ── 保存ボタン
    save_btn = gr.Button("💾 日本語字幕を保存")
    save_btn.click(
        fn=save_jp_srt,
        inputs=[jp_box],
        outputs=[status]
    )


if __name__ == "__main__":
    app.launch()