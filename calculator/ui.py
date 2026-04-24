"""
ui.py
─────
Xây dựng giao diện (display, lịch sử, bàn phím) và
xử lý scale/resize khi người dùng kéo cửa sổ.

UIBuilder nhận một đối tượng `app` (Calculator) và
gắn mọi widget vào cửa sổ đó.
"""

import tkinter as tk
import numpy as np

from .config import (
    BG_COLOR, DISPLAY_BG, DISPLAY_FG, SUB_FG,
    STYLE_MAP, BASE_W, BASE_H,
)
from .utils import lighten_color


class UIBuilder:
    """
    Chịu trách nhiệm:
      - Tạo và layout tất cả widget (màn hình, lịch sử, bàn phím)
      - Đăng ký font tracking để scale theo kích thước cửa sổ
    """

    def __init__(self, app: tk.Tk):
        self.app = app
        self._scale: float = 1.0
        self._font_widgets: list[tuple] = []   # (widget, base_size, bold)

    # ──────────────────────────────────────────
    #  SCALE / FONT
    # ──────────────────────────────────────────
    def _s(self, value: int) -> int:
        """Áp dụng scale factor, tối thiểu là 1."""
        return max(1, int(value * self._scale))

    def on_resize(self, event) -> None:
        """Gọi từ <Configure>. Tính scale mới và cập nhật font."""
        if event.widget is not self.app:
            return
        new_scale = round(min(event.width / BASE_W, event.height / BASE_H), 3)
        if new_scale == self._scale:
            return
        self._scale = new_scale
        self._refresh_fonts()

    def _refresh_fonts(self) -> None:
        for widget, base_size, bold in self._font_widgets:
            try:
                widget.config(font=(
                    "Segoe UI",
                    self._s(base_size),
                    "bold" if bold else "normal",
                ))
            except tk.TclError:
                pass  # widget đã bị destroy

    def _track(self, widget, base_size: int, bold: bool = False):
        """Đăng ký widget vào danh sách scale và áp font ban đầu."""
        self._font_widgets.append((widget, base_size, bold))
        widget.config(font=(
            "Segoe UI",
            self._s(base_size),
            "bold" if bold else "normal",
        ))
        return widget

    # ──────────────────────────────────────────
    #  BUILD TOÀN BỘ UI
    # ──────────────────────────────────────────
    def build(self) -> None:
        """Gọi một lần khi khởi tạo để dựng toàn bộ giao diện."""
        app = self.app
        app.columnconfigure(0, weight=1)
        app.rowconfigure(0, weight=0)   # title
        app.rowconfigure(1, weight=1)   # display
        app.rowconfigure(2, weight=0)   # hist toggle
        app.rowconfigure(3, weight=0)   # hist panel
        app.rowconfigure(4, weight=3)   # bàn phím

        self._build_title()
        self._build_display()
        self._build_history()
        self._build_buttons()

    # ── Tiêu đề ────────────────────────────────
    def _build_title(self) -> None:
        lbl = tk.Label(self.app, text="CALCULATOR",
                       bg=BG_COLOR, fg="#888888", anchor="center")
        lbl.grid(row=0, column=0, sticky="ew", pady=(6, 0))
        self._track(lbl, 8, bold=True)

    # ── Màn hình hiển thị ──────────────────────
    def _build_display(self) -> None:
        app = self.app
        frame = tk.Frame(app, bg=DISPLAY_BG)
        frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(4, 6))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        frame.rowconfigure(1, weight=2)

        # Dòng phụ (biểu thức trước đó)
        app.sub_var = tk.StringVar(value="")
        sub_lbl = tk.Label(frame, textvariable=app.sub_var,
                           bg=DISPLAY_BG, fg=SUB_FG, anchor="e", padx=10)
        sub_lbl.grid(row=0, column=0, sticky="ew")
        self._track(sub_lbl, 13)

        # Dòng chính (kết quả / biểu thức hiện tại)
        app.main_var = tk.StringVar(value="0")
        main_lbl = tk.Label(frame, textvariable=app.main_var,
                            bg=DISPLAY_BG, fg=DISPLAY_FG, anchor="e", padx=10)
        main_lbl.grid(row=1, column=0, sticky="ew")
        self._track(main_lbl, 42, bold=True)

    # ── Lịch sử ────────────────────────────────
    def _build_history(self) -> None:
        app = self.app
        bar = tk.Frame(app, bg=BG_COLOR)
        bar.grid(row=2, column=0, sticky="ew", padx=10)

        btn = tk.Button(bar, text="📋  Lịch sử",
                        bg=BG_COLOR, fg="#555599", bd=0,
                        activebackground=BG_COLOR, cursor="hand2",
                        command=app.toggle_history)
        btn.pack(anchor="w")
        self._track(btn, 9)

        # Panel lịch sử (ẩn ban đầu)
        app.hist_frame = tk.Frame(app, bg="#f5f5f5")

        app.hist_text = tk.Text(
            app.hist_frame, bg="#f5f5f5", fg="#000000",
            bd=0, state="disabled", wrap="word", padx=8, pady=4
        )
        app.hist_text.pack(fill="both", expand=True)
        self._track(app.hist_text, 9)

        # Thanh nút hành động lịch sử
        hist_btn_bar = tk.Frame(app.hist_frame, bg="#e8e8e8")
        hist_btn_bar.pack(fill="x")

        for label, cmd, fg in [
            ("📄 Xuất TXT", lambda: app.export_history("txt"), "#2255aa"),
            ("📊 Xuất CSV", lambda: app.export_history("csv"), "#228844"),
            ("🗑 Xóa",      app.clear_all_history,             "#cc3333"),
        ]:
            b = tk.Button(hist_btn_bar, text=label, fg=fg,
                          bg="#e8e8e8", bd=0, cursor="hand2",
                          activebackground="#d0d0d0",
                          command=cmd)
            b.pack(side="left", padx=6, pady=3)
            self._track(b, 9)

    # ── Bàn phím ───────────────────────────────
    def _build_buttons(self) -> None:
        app = self.app
        pad = tk.Frame(app, bg=BG_COLOR)
        pad.grid(row=4, column=0, sticky="nsew", padx=8, pady=(0, 8))

        # 4 cột đồng nhất cho tất cả hàng — không còn khoảng trống
        for c in range(4):
            pad.columnconfigure(c, weight=1)
        for r in range(7):
            pad.rowconfigure(r, weight=1 if r < 2 else 2)

        # ── Hàng khoa học 1 (4 nút) ──────────────
        # sin | cos | tan | log
        func_row1 = [
            ("sin", lambda: app.insert_func("sin(")),
            ("cos", lambda: app.insert_func("cos(")),
            ("tan", lambda: app.insert_func("tan(")),
            ("log", lambda: app.insert_func("log(")),
        ]

        # ── Hàng khoa học 2 (4 nút) ──────────────
        # (  |  )  |  √  |  ⌫
        func_row2 = [
            ("(",  lambda: app.press_raw("(")),
            (")",  lambda: app.press_raw(")")),
            ("√",  lambda: app.insert_func("sqrt(")),
            ("⌫",  app.backspace),
        ]

        # ── Bàn phím chính — kiểu iPhone ──────────
        # (text, row, col, colspan, style)
        main_keys = [
            # Hàng 1: AC  ±  %  ÷
            ("AC", 0, 0, 1, "clr"), ("±",  0, 1, 1, "op"),
            ("%",  0, 2, 1, "op"),  ("÷",  0, 3, 1, "op"),
            # Hàng 2
            ("7",  1, 0, 1, "num"), ("8",  1, 1, 1, "num"),
            ("9",  1, 2, 1, "num"), ("×",  1, 3, 1, "op"),
            # Hàng 3
            ("4",  2, 0, 1, "num"), ("5",  2, 1, 1, "num"),
            ("6",  2, 2, 1, "num"), ("−",  2, 3, 1, "op"),
            # Hàng 4
            ("1",  3, 0, 1, "num"), ("2",  3, 1, 1, "num"),
            ("3",  3, 2, 1, "num"), ("+",  3, 3, 1, "op"),
            # Hàng 5: 0 chiếm 2 ô như iPhone
            ("0",  4, 0, 2, "num"), (".",  4, 2, 1, "num"), ("=", 4, 3, 1, "eq"),
        ]

        def cmd_for(text: str):
            mapping = {
                "AC": app.clear,
                "±":  app.negate,
                "÷":  lambda: app.press_raw("/"),
                "×":  lambda: app.press_raw("*"),
                "−":  lambda: app.press_raw("-"),
                "%":  lambda: app.press_raw("%"),
                "=":  app.calculate,
            }
            return mapping.get(text, lambda v=text: app.press_raw(v))

        GAP = 2

        # Hàng khoa học 1
        for c, (lbl, fn) in enumerate(func_row1):
            bg, fg = STYLE_MAP["func"]
            self._make_btn(pad, lbl, bg, fg, fn).grid(
                row=0, column=c, sticky="nsew", padx=GAP, pady=GAP)

        # Hàng khoa học 2 (⌫ dùng màu riêng)
        for c, (lbl, fn) in enumerate(func_row2):
            bg, fg = STYLE_MAP["back"] if lbl == "⌫" else STYLE_MAP["func"]
            self._make_btn(pad, lbl, bg, fg, fn).grid(
                row=1, column=c, sticky="nsew", padx=GAP, pady=(GAP, GAP * 3))

        # Bàn phím chính (row offset +2 vì 2 hàng func ở row 0,1)
        for (text, r, col, cs, style) in main_keys:
            bg, fg = STYLE_MAP[style]
            self._make_btn(pad, text, bg, fg, cmd_for(text)).grid(
                row=r + 2, column=col, columnspan=cs,
                sticky="nsew", padx=GAP, pady=GAP)

    def _make_btn(self, parent, text: str, bg: str, fg: str, cmd) -> tk.Button:
        """Tạo nút có hiệu ứng hover và tự scale font."""
        btn = tk.Button(
            parent, text=text, bg=bg, fg=fg,
            activebackground=lighten_color(bg),
            activeforeground=fg,
            bd=0, relief="flat", cursor="hand2",
            command=cmd,
        )
        btn.bind("<Enter>", lambda e, b=btn, c=bg: b.config(bg=lighten_color(c)))
        btn.bind("<Leave>", lambda e, b=btn, c=bg: b.config(bg=c))
        self._track(btn, 16, bold=True)
        return btn
