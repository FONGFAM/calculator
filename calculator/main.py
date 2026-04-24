"""
calculator/main.py — Entry point thực sự
─────────────────────────────────────────
Chạy trực tiếp:  python3 -m calculator.main
Hoặc qua root:   python3 main.py
"""

from .app import Calculator

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
