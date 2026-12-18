"""Разбор команд и управление сеансом."""


from .vfs import VFS


class Shell:
    """Обрабатывает только встроенные команды эмулятора."""

    def __init__(self, vfs="", script=""):
        self.fs = VFS(vfs)
        self.vfs = vfs
        self.script = script
        self.closed = False
        self.commands = {
            "ls": (0, 1, self.listing),
            "cd": (0, 1, self.change),
            "exit": (0, 0, self.quit),
            "conf-dump": (0, 0, self.config),
        }

    @property
    def prompt(self):
        return "$ "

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

    def listing(self, path=""):
        return f"ls {path}".rstrip()

    def change(self, path=""):
        return f"cd {path}".rstrip()

    def quit(self):
        self.closed = True
        return ""

    def config(self):
        """Выводит параметры текущего сеанса."""
        return f"vfs={self.vfs}\nscript={self.script}"
