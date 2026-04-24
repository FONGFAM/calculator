"""
history.py
──────────
Quản lý lưu trữ lịch sử tính toán ra file.

Chức năng:
  - load_history()          : đọc lịch sử từ history.json
  - save_history(entries)   : ghi lịch sử xuống history.json
  - export_txt(entries)     : xuất lịch sử ra file .txt
  - export_csv(entries)     : xuất lịch sử ra file .csv
  - clear_history_file()    : xóa toàn bộ lịch sử đã lưu

File history.json được đặt cùng thư mục với package calculator.
"""

import json
import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Union

# Thư mục gốc của project (Python-prọ/)
_PROJECT_DIR = Path(__file__).resolve().parent.parent

HISTORY_FILE = _PROJECT_DIR / "history.json"


# ─────────────────────────────────────────────
#  ĐỌC / GHI JSON
# ─────────────────────────────────────────────

def load_history() -> list[dict]:
    """
    Đọc lịch sử từ history.json.
    Mỗi entry là dict: {"expr": "...", "result": "...", "time": "..."}
    Trả về list rỗng nếu file chưa tồn tại hoặc bị lỗi.
    """
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_history(entries: list[dict]) -> None:
    """
    Ghi toàn bộ lịch sử xuống history.json.
    entries: list of dict {"expr", "result", "time"}
    """
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(entries, f, ensure_ascii=False, indent=2)
    except OSError as err:
        print(f"[history] Không thể ghi file: {err}")


def append_entry(expr: str, result: str) -> dict:
    """
    Thêm 1 phép tính mới vào history.json và trả về entry vừa thêm.
    """
    entry = {
        "expr":   expr,
        "result": result,
        "time":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    entries = load_history()
    entries.append(entry)
    save_history(entries)
    return entry


def clear_history_file() -> None:
    """Xóa toàn bộ lịch sử đã lưu (ghi file rỗng)."""
    save_history([])


# ─────────────────────────────────────────────
#  XUẤT FILE
# ─────────────────────────────────────────────

def export_txt(entries: list, path: Optional[Union[str, Path]] = None) -> Path:
    """
    Xuất lịch sử ra file .txt.
    Nếu không truyền path, tự tạo tên theo thời gian trong thư mục project.
    Trả về Path của file đã tạo.
    """
    if path is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = _PROJECT_DIR / f"history_{ts}.txt"
    path = Path(path)
    with open(path, "w", encoding="utf-8") as f:
        f.write("LỊCH SỬ TÍNH TOÁN\n")
        f.write("=" * 40 + "\n")
        for i, e in enumerate(entries, 1):
            f.write(f"{i:>3}. [{e.get('time', '')}]  "
                    f"{e.get('expr', '')} = {e.get('result', '')}\n")
    return path


def export_csv(entries: list, path: Optional[Union[str, Path]] = None) -> Path:
    """
    Xuất lịch sử ra file .csv.
    Trả về Path của file đã tạo.
    """
    if path is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = _PROJECT_DIR / f"history_{ts}.csv"
    path = Path(path)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["time", "expr", "result"])
        writer.writeheader()
        writer.writerows(entries)
    return path


# ─────────────────────────────────────────────
#  TIỆN ÍCH: CHUYỂN ĐỔI ĐỊNH DẠNG
# ─────────────────────────────────────────────

def entries_to_strings(entries: list[dict]) -> list[str]:
    """
    Chuyển list[dict] → list[str] để hiển thị trong Text widget.
    Ví dụ: "3 + 5 = 8  [2026-04-24 13:00:00]"
    """
    result = []
    for e in entries:
        expr   = e.get("expr",   "")
        ans    = e.get("result", "")
        ts     = e.get("time",   "")
        result.append(f"{expr} = {ans}  [{ts}]")
    return result
