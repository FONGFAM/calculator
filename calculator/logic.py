"""
logic.py
────────
Logic máy tính: nhập liệu, tính toán (numpy), lịch sử, phím tắt.

CalculatorLogic là mixin dành cho lớp Calculator (app.py).
Tất cả method ở đây đều dùng `self` là một tk.Tk window
đã có các attribute:  expression, history, hist_visible,
                       main_var, sub_var, hist_frame, hist_text.
"""

import numpy as np
from tkinter import filedialog, messagebox

from .config  import SAFE_NS
from .utils   import pretty_expr
from .history import (
    load_history, append_entry,
    clear_history_file, entries_to_strings,
    export_txt, export_csv,
)


class CalculatorLogic:
    """
    Mixin chứa toàn bộ logic xử lý:
      - Nhập liệu (press_raw, insert_func, clear, backspace, negate)
      - Tính toán (_calculate) dùng numpy qua eval an toàn
      - Lịch sử (toggle_history, _update_history, export, clear)
      - Phím tắt bàn phím (bind_keys)
    """

    def load_saved_history(self) -> None:
        """Đọc lịch sử đã lưu từ history.json khi khởi động."""
        saved = load_history()
        self.history = entries_to_strings(saved)
        if self.history:
            self._update_history()

    # ──────────────────────────────────────────
    #  NHẬP LIỆU
    # ──────────────────────────────────────────
    def press_raw(self, token: str) -> None:
        """
        Thêm token vào biểu thức nội bộ.
        Xử lý các trường hợp đặc biệt:
          - Biểu thức rỗng + không phải toán tử → thay thế "0"
          - Hai toán tử liên tiếp (trừ dấu âm) → thay toán tử cuối
        """
        ops = set("+-*/%")
        if not self.expression and token not in ".+-*/%**(":
            self.expression = token
        elif (
            token in ops
            and self.expression
            and self.expression[-1] in ops
            and token != "-"
        ):
            # Thay toán tử cuối thay vì chồng chất
            self.expression = self.expression[:-1] + token
        else:
            self.expression += token
        self._update_display()

    def insert_func(self, func_token: str) -> None:
        """Chèn hàm toán học vào biểu thức (ví dụ 'sin(')."""
        self.expression += func_token
        self._update_display()

    def clear(self) -> None:
        """Xóa toàn bộ biểu thức và màn hình."""
        self.expression = ""
        self.sub_var.set("")
        self.main_var.set("0")

    def backspace(self) -> None:
        """Xóa ký tự cuối cùng của biểu thức."""
        if not self.expression:
            return
        self.expression = self.expression[:-1]
        self._update_display()

    def negate(self) -> None:
        """Đổi dấu biểu thức hiện tại."""
        if not self.expression:
            return
        if self.expression.startswith("-"):
            self.expression = self.expression[1:]
        else:
            self.expression = "-" + self.expression
        self._update_display()

    def _update_display(self) -> None:
        """Cập nhật dòng chính trên màn hình."""
        self.main_var.set(
            pretty_expr(self.expression) if self.expression else "0"
        )

    # ──────────────────────────────────────────
    #  TÍNH TOÁN
    # ──────────────────────────────────────────
    def calculate(self) -> None:
        """
        Tính biểu thức hiện tại dùng numpy qua eval an toàn.
        Xử lý đầy đủ: ngoặc thiếu, NaN, Inf, chia 0, cú pháp sai.
        """
        expr = self.expression.strip()
        if not expr:
            return

        # Tự động đóng ngoặc còn thiếu
        open_n  = expr.count("(")
        close_n = expr.count(")")
        if open_n > close_n:
            expr += ")" * (open_n - close_n)
            self.expression = expr

        display_before = pretty_expr(expr)

        try:
            raw = eval(expr, SAFE_NS)  # type: ignore[arg-type]

            # Chuẩn hóa kết quả numpy → float Python
            result: float
            if np.isscalar(raw):
                result = float(np.real(raw))
            else:
                result = float(raw)

            # Kiểm tra NaN / Inf
            if np.isnan(result):
                raise ValueError("Kết quả không xác định (NaN)")
            if np.isinf(result):
                raise OverflowError("Kết quả vô cực")

            # Định dạng đẹp: bỏ phần thập phân nếu là số nguyên
            if result == int(result) and abs(result) < 1e15:
                result_str = str(int(result))
            else:
                result_str = f"{result:.10g}"

            # Lưu lịch sử: vào file JSON và cập nhật màn hình
            entry = append_entry(display_before, result_str)
            self.history.append(
                f"{display_before} = {result_str}  [{entry['time']}]"
            )
            self._update_history()

            self.sub_var.set(display_before + " =")
            self.expression = result_str
            self.main_var.set(result_str)

        except ZeroDivisionError:
            self._show_error("⚠ Chia cho 0!")
        except ValueError as err:
            self._show_error(f"⚠ {err}" if str(err) else "⚠ Giá trị không hợp lệ")
        except OverflowError:
            self._show_error("⚠ Tràn số!")
        except SyntaxError:
            self._show_error("⚠ Sai cú pháp biểu thức")
        except Exception as err:
            self._show_error(f"⚠ Lỗi: {type(err).__name__}")

    def _show_error(self, msg: str) -> None:
        """Hiển thị thông báo lỗi và reset biểu thức."""
        self.sub_var.set(pretty_expr(self.expression) if self.expression else "")
        self.main_var.set(msg)
        self.expression = ""

    # ──────────────────────────────────────────
    #  LỊCH SỬ
    # ──────────────────────────────────────────
    def toggle_history(self) -> None:
        """Hiện/ẩn panel lịch sử."""
        if self.hist_visible:
            self.hist_frame.grid_forget()
            self.hist_visible = False
        else:
            self.hist_frame.grid(row=3, column=0, sticky="ew",
                                 padx=10, pady=(0, 4))
            self.hist_text.config(height=4)
            self.hist_visible = True

    def export_history(self, fmt: str = "txt") -> None:
        """
        Xuất lịch sử ra file TXT hoặc CSV.
        fmt: 'txt' hoặc 'csv'
        """
        if not self.history:
            messagebox.showinfo("Lịch sử", "Chưa có lịch sử để xuất.")
            return

        filetypes = (
            [("Text file", "*.txt"), ("All files", "*.*")]
            if fmt == "txt"
            else [("CSV file", "*.csv"), ("All files", "*.*")]
        )
        default_ext = f".{fmt}"
        path = filedialog.asksaveasfilename(
            defaultextension=default_ext,
            filetypes=filetypes,
            title="Lưu lịch sử",
        )
        if not path:
            return  # người dùng hủy

        saved = load_history()
        try:
            if fmt == "csv":
                out = export_csv(saved, path)
            else:
                out = export_txt(saved, path)
            messagebox.showinfo("Xuất thành công", f"Đã lưu:\n{out}")
        except OSError as err:
            messagebox.showerror("Lỗi", f"Không thể lưu file:\n{err}")

    def clear_all_history(self) -> None:
        """Xóa lịch sử trong bộ nhớ lẫn file JSON."""
        self.history.clear()
        clear_history_file()
        self._update_history()

    def _update_history(self) -> None:
        """Ghi lại 20 mục lịch sử mới nhất vào Text widget."""
        self.hist_text.config(state="normal")
        self.hist_text.delete("1.0", "end")
        for entry in reversed(self.history[-20:]):
            self.hist_text.insert("end", entry + "\n")
        self.hist_text.config(state="disabled")

    # ──────────────────────────────────────────
    #  PHÍM TẮT BÀN PHÍM
    # ──────────────────────────────────────────
    def bind_keys(self) -> None:
        """Gắn phím tắt vào cửa sổ chính."""
        for key in "0123456789.+-*/()%":
            self.bind(key, lambda e, k=key: self.press_raw(k))
        self.bind("<Return>",    lambda e: self.calculate())
        self.bind("<KP_Enter>",  lambda e: self.calculate())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>",    lambda e: self.clear())
        self.bind("^",           lambda e: self.press_raw("**"))
