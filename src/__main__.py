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
    try:
        shell = Shell(args.vfs, args.script)
    except (ValueError, OSError) as exc:
        parser.error(f"VFS: {exc}")
    root = tk.Tk()
    window = Terminal(root, shell)
    root.after_idle(window.startup)
    root.mainloop()


if __name__ == "__main__":
    main()
