"""
utils.py
────────
Các hàm tiện ích dùng chung trong toàn bộ chương trình:
  - lighten_color(): làm sáng màu hex khi hover
  - pretty_expr()  : chuyển biểu thức nội bộ → ký hiệu toán học đẹp
"""

import numpy as np


def lighten_color(hex_color: str, amount: int = 25) -> str:
    """
    Làm sáng màu hex thêm `amount` đơn vị mỗi kênh RGB.
    Trả về màu gốc nếu chuỗi không hợp lệ.
    """
    try:
        r = min(255, int(hex_color[1:3], 16) + amount)
        g = min(255, int(hex_color[3:5], 16) + amount)
        b = min(255, int(hex_color[5:7], 16) + amount)
        return f"#{r:02x}{g:02x}{b:02x}"
    except (ValueError, IndexError):
        return hex_color


def pretty_expr(expr: str) -> str:
    """
    Chuyển biểu thức nội bộ sang ký hiệu toán học hiển thị:
      **  →  ^
      *   →  ×
      /   →  ÷
      pi value → π
      e value  → e
    Trả về "0" nếu chuỗi rỗng.
    """
    if not expr:
        return "0"
    return (
        expr
        .replace("**", "^")
        .replace("*",  "×")
        .replace("/",  "÷")
        .replace(str(np.pi), "π")
        .replace(str(np.e),  "e")
    )
