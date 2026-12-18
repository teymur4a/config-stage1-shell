"""Разбор команд и управление сеансом."""


from datetime import datetime

from .vfs import VFS


class Shell:
    """Обрабатывает только встроенные команды эмулятора."""

    def __init__(self, vfs="", script=""):
        self.fs = VFS(vfs)
        self.vfs = vfs
        self.script = script
        self.closed = False
        self.commands = {
            "ls": (0, 1, self.fs.listing),
            "cd": (0, 1, self.fs.change),
            "pwd": (0, 0, self.fs.pwd),
            "date": (0, 0, self.date),
            "tree": (0, 1, self.fs.tree),
            "touch": (1, 1, self.fs.touch),
            "mv": (2, 2, self.fs.move),
            "vfs-load": (1, 1, self.load),
            "exit": (0, 0, self.quit),
            "conf-dump": (0, 0, self.config),
        }

    @property
    def prompt(self):
        path = self.fs.pwd()
        limit = 32
        if len(path) > limit:
            path = "…" + path[-limit:]
        return path + " $ "

    def execute(self, line):
        """Разбирает строку и проверяет число аргументов до вызова."""
        words = line.split()
        if not words:
            return ""
        name, *args = words
        if name not in self.commands:
            raise ValueError(f"{name}: неизвестная команда")
        low, high, handler = self.commands[name]
        if not low <= len(args) <= high:
            raise ValueError(f"{name}: неверное число аргументов")
        return handler(*args)

    @staticmethod
    def date():
        return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")

    def quit(self):
        self.closed = True
        return ""

    def config(self):
        """Выводит параметры текущего сеанса."""
        return f"vfs={self.vfs}\nscript={self.script}"

    def load(self, path):
        """Заменяет дерево только после успешной проверки нового JSON."""
        root = VFS.read(path)
        self.fs.root = self.fs.cwd = root
        self.vfs = path
        return f"Загружена VFS: {path}"
