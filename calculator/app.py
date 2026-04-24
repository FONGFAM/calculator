"""
app.py
──────
Lớp Calculator chính — kết hợp UIBuilder (ui.py) và
CalculatorLogic (logic.py) thành một ứng dụng hoàn chỉnh.

Khởi tạo cửa sổ, khởi tạo state, rồi giao việc dựng UI
cho UIBuilder và đăng ký phím tắt qua CalculatorLogic.
"""

import tkinter as tk

from .config import BG_COLOR, BASE_W, BASE_H
from .ui     import UIBuilder
from .logic  import CalculatorLogic


class Calculator(CalculatorLogic, tk.Tk):
    """
    Cửa sổ máy tính chính.

    Kế thừa đa:
      - tk.Tk          : cửa sổ Tkinter
      - CalculatorLogic: toàn bộ logic nhập liệu, tính toán, lịch sử
    UIBuilder được dùng như một helper (không kế thừa)
    để tách biệt rõ phần giao diện.
    """

    def __init__(self):
        tk.Tk.__init__(self)
        self.title("🧮 Máy Tính Nâng Cao")
        self.configure(bg=BG_COLOR)
        self.resizable(True, True)
        self.minsize(280, 440)

        # ── State ──────────────────────────────
        self.expression:   str   = ""
        self.history:      list  = []
        self.hist_visible: bool  = False

        # Các widget được UIBuilder gắn vào (khai báo để IDE nhận diện)
        self.main_var:   tk.StringVar
        self.sub_var:    tk.StringVar
        self.hist_frame: tk.Frame
        self.hist_text:  tk.Text

        # ── Dựng UI ────────────────────────────
        self._ui = UIBuilder(self)
        self._ui.build()

        # ── Phím tắt + resize ──────────────────
        self.bind_keys()
        self.bind("<Configure>", self._ui.on_resize)

        # Nạp lịch sử đã lưu từ phiên trước
        self.load_saved_history()

        self.geometry(f"{BASE_W}x{BASE_H}")
