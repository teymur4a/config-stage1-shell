"""Окно интерактивного терминала."""

import getpass
import socket
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

BACKGROUND = "#101923"
TEXT = "#e5edf5"
ACCENT = "#67e8bb"
FONT = ("TkFixedFont", 12)


def title():
    """Подставляет имя пользователя и имя компьютера текущей ОС."""
    return f"Эмулятор - [{getpass.getuser()}@{socket.gethostname()}]"


class Terminal:
    """Показывает историю диалога и строку ввода."""

    def __init__(self, root, shell):
        self.root = root
        self.shell = shell
        root.title(title())
        root.configure(bg=BACKGROUND)
        self.log = ScrolledText(
            root, bg=BACKGROUND, fg=TEXT, font=FONT, state="disabled",
            relief="flat", wrap="word", padx=12, pady=10,
        )
        self.log.pack(fill="both", expand=True)
        self.log.tag_configure("input", foreground=ACCENT)
        self.log.tag_configure("error", foreground="#ff9898")
        self.label = tk.Label(
            root, text=shell.prompt, bg=BACKGROUND, fg=ACCENT, font=FONT,
        )
        self.label.pack(side="left", padx=8)
        self.entry = tk.Entry(
            root, font=FONT, bg=BACKGROUND, fg=TEXT, insertbackground=TEXT,
            relief="flat",
        )
        self.entry.pack(fill="x", expand=False, pady=10)
        self.entry.bind("<Return>", self.submit)
        self.entry.focus_set()

    def write(self, text, tag="output"):
        if text:
            self.log.configure(state="normal")
            self.log.insert("end", text + "\n", tag)
            self.log.configure(state="disabled")
            self.log.see("end")

    def submit(self, event=None):
        """Обрабатывает нажатие Enter."""
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.run_line(line)
        if self.shell.closed:
            self.root.destroy()

    def run_line(self, line, source=""):
        self.write(self.shell.prompt + line, "input")
        try:
            self.write(self.shell.execute(line))
        except (ValueError, OSError) as exc:
            self.write(f"Ошибка: {source}{exc}", "error")
        self.label.configure(text=self.shell.prompt)

    def startup(self):
        """Показывает настройки и воспроизводит стартовый сценарий."""
        self.write(self.shell.config())
        names = sorted(self.shell.fs.root.children)
        self.write("VFS /: " + (", ".join(names) or "(пусто)"))
        path = self.shell.script
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig") as file:
                lines = file.read().splitlines()
        except (ValueError, OSError) as exc:
            self.write(f"Ошибка: {path}: {exc}", "error")
            return
        for number, line in enumerate(lines, 1):
            command = line.partition("#")[0].strip()
            if command:
                self.run_line(command, f"{path}:{number}: ")
            if self.shell.closed:
                self.root.destroy()
                break
