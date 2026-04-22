# -*- coding: utf-8 -*-
import os
import glob

INDEX_FILE_NAME = "jp_out_index.txt"

def _read_index(index_path: str) -> int:
    if not os.path.exists(index_path):
        return -1
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            s = f.read().strip()
        return int(s)
    except Exception:
        return -1

def _write_index(index_path: str, value: int) -> None:
    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(str(value))

def prepare_jp_out(work_dir: str, rotation: int = 10, cleanup: bool = True) -> str:
    """
    jp_outX.srt の出力先パスを返す（Xは0..rotation-1）。
    カウンタは work_dir/jp_out_index.txt に永続化し、
    手動でファイルを削除しても番号は進み続ける。

    cleanup=True の場合、今回のファイル以外の jp_out*.srt を削除してゴミを溜めない。
    """
    index_path = os.path.join(work_dir, INDEX_FILE_NAME)

    last = _read_index(index_path)           # -1なら初回
    next_idx = (last + 1) % rotation

    out_path = os.path.join(work_dir, f"jp_out{next_idx}.srt")

    # 先に index を更新（途中失敗でも次回番号が戻らないようにするなら先更新が安全）
    _write_index(index_path, next_idx)

    if cleanup:
        for f in glob.glob(os.path.join(work_dir, "jp_out*.srt")):
            # 今回の出力先は消さない
            if os.path.abspath(f) == os.path.abspath(out_path):
                continue
            try:
                os.remove(f)
            except Exception:
                pass

    return out_path
