"""Дерево каталогов в памяти и чтение его из JSON."""

import base64
import json
from dataclasses import dataclass, field
from time import time_ns


@dataclass(eq=False)
class Node:
    """У каталога data равно None, у файла хранится массив байтов."""

    name: str
    parent: "Node | None" = None
    data: bytes | None = None
    children: dict[str, "Node"] = field(default_factory=dict)
    modified: int = field(default_factory=time_ns)

    def is_dir(self):
        return self.data is None


def check_name(name):
    """Исключает неоднозначные или недоступные из командной строки имена."""
    if not name or name in (".", "..") or "/" in name or "#" in name:
        raise ValueError(f"недопустимое имя {name!r}")
    if not name.isprintable() or any(c.isspace() for c in name):
        raise ValueError(f"недопустимое имя {name!r}")


def unique(pairs):
    """Обнаруживает дубли до преобразования JSON-объекта в словарь."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"повтор имени {key!r}")
        result[key] = value
    return result


def decode(name, value, parent):
    if isinstance(value, dict):
        folder = Node(name, parent)
        for key, child in value.items():
            check_name(key)
            folder.children[key] = decode(key, child, folder)
        return folder
    if not isinstance(value, str):
        raise ValueError(f"{name}: ожидается каталог или строка Base64")
    try:
        return Node(name, parent, base64.b64decode(value, validate=True))
    except ValueError as exc:
        raise ValueError(f"{name}: неверный Base64") from exc


class VFS:
    """Хранит корень и текущий каталог одного сеанса."""

    def __init__(self, path=""):
        self.root = Node("")
        if path:
            self.root = self.read(path)
        self.cwd = self.root

    @staticmethod
    def read(path):
        """Открывает источник только для чтения."""
        try:
            with open(path, encoding="utf-8-sig") as file:
                source = json.load(file, object_pairs_hook=unique)
            if not isinstance(source, dict):
                raise ValueError("корень должен быть объектом JSON")
            return decode("", source, None)
        except RecursionError as exc:
            raise ValueError("слишком большая глубина VFS") from exc

    def resolve(self, path):
        """Проходит путь по компонентам, не выходя выше корня."""
        node = self.root if path.startswith("/") else self.cwd
        for part in path.split("/"):
            if not node.is_dir():
                raise ValueError(f"{node.name}: не каталог")
            if part in ("", "."):
                continue
            if part == "..":
                node = node.parent or node
            elif part in node.children:
                node = node.children[part]
            else:
                raise ValueError(f"{path}: путь не найден")
        return node

    def change(self, path="/"):
        node = self.resolve(path)
        if not node.is_dir():
            raise ValueError(f"{path}: не каталог")
        self.cwd = node
        return ""

    def pwd(self):
        names = []
        node = self.cwd
        while node.parent:
            names.append(node.name)
            node = node.parent
        return "/" + "/".join(reversed(names))

    def listing(self, path="."):
        node = self.resolve(path)
        if not node.is_dir():
            return node.name
        return "  ".join(sorted(node.children))

    def tree(self, path="."):
        """Итеративный обход с сохранением отступов соседних ветвей."""
        start = self.resolve(path)
        lines = [path]
        stack = [(start, "")]
        while stack:
            node, prefix = stack.pop()
            if node is not start:
                lines.append(prefix + node.name)
                prefix = prefix[:-4] + (
                    "    " if prefix.endswith("└── ") else "│   "
                )
            keys = sorted(node.children, reverse=True)
            for index, key in enumerate(keys):
                branch = "├── " if index else "└── "
                stack.append((node.children[key], prefix + branch))
        return "\n".join(lines)
