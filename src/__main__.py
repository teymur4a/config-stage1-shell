"""Запуск приложения."""

import argparse
import tkinter as tk

from .gui import Terminal
from .shell import Shell


def main():
    parser = argparse.ArgumentParser(description="Эмулятор UNIX")
    parser.add_argument("--vfs", default="", help="Путь к JSON")
    parser.add_argument("--script", default="", help="Стартовый скрипт")
    args = parser.parse_args()
    root = tk.Tk()
    window = Terminal(root, Shell(args.vfs, args.script))
    root.after_idle(window.startup)
    root.mainloop()


if __name__ == "__main__":
    main()
