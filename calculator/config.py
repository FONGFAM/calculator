"""
config.py
─────────
Hằng số màu sắc, kích thước gốc, và namespace an toàn
cho eval() sử dụng numpy.
"""

import numpy as np

# ─────────────────────────────────────────────
#  MÀU SẮC GIAO DIỆN
# ─────────────────────────────────────────────
BG_COLOR   = "#ffffff"
DISPLAY_BG = "#f0f0f0"
DISPLAY_FG = "#000000"
SUB_FG     = "#555555"

# Màu nền / chữ theo loại nút
STYLE_MAP: dict[str, tuple[str, str]] = {
    "num":  ("#e0e0e0", "#000000"),
    "op":   ("#d0d0d0", "#000000"),
    "eq":   ("#cba6f7", "#000000"),
    "clr":  ("#f38ba8", "#000000"),
    "back": ("#fab387", "#000000"),
    "func": ("#e8e8ff", "#000000"),
}

# ─────────────────────────────────────────────
#  KÍCH THƯỚC CỬA SỔ GỐC (dùng để tính scale)
# ─────────────────────────────────────────────
BASE_W = 400
BASE_H = 620

# ─────────────────────────────────────────────
#  NAMESPACE AN TOÀN CHO eval()
#  Chỉ cho phép các hàm numpy được liệt kê,
#  KHÔNG cho phép __builtins__ để tránh code injection.
# ─────────────────────────────────────────────
SAFE_NS: dict = {
    "__builtins__": {},
    "np":   np,
    # Lượng giác (nhận độ, tự chuyển sang radian)
    "sin":  lambda x: np.sin(np.deg2rad(x)),
    "cos":  lambda x: np.cos(np.deg2rad(x)),
    "tan":  lambda x: np.tan(np.deg2rad(x)),
    # Hàm toán học khác
    "log":  np.log10,
    "ln":   np.log,
    "sqrt": np.sqrt,
    "abs":  np.abs,
    "pi":   np.pi,
    "e":    np.e,
}
