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

    def target(self, path):
        """Возвращает каталог назначения и последнее имя пути."""
        parent, slash, name = path.rpartition("/")
        check_name(name)
        folder = self.resolve(parent + slash or ".")
        return folder, name

    def touch(self, path):
        """Создаёт пустой файл или обновляет время существующего узла."""
        if path.endswith("/") or path.split("/")[-1] in (".", ".."):
            node = self.resolve(path)
        else:
            folder, name = self.target(path)
            node = folder.children.get(name)
            if node is None:
                node = Node(name, folder, b"")
                folder.children[name] = node
                folder.modified = time_ns()
        node.modified = time_ns()
        return ""

    def destination(self, source, path):
        """Существующий каталог принимает узел под исходным именем."""
        if path.endswith("/") or path.split("/")[-1] in (".", ".."):
            return self.resolve(path), source.name
        folder, name = self.target(path)
        existing = folder.children.get(name)
        if existing and existing.is_dir():
            return existing, source.name
        return folder, name

    @staticmethod
    def validate_move(source, folder, name):
        """Проверяет все ограничения до изменения дерева."""
        current = folder
        while current:
            if current is source:
                raise ValueError("нельзя переместить каталог внутрь себя")
            current = current.parent
        existing = folder.children.get(name)
        if existing is source:
            raise ValueError("источник и назначение совпадают")
        if existing and (source.is_dir() or existing.is_dir()):
            raise ValueError("конфликт имён каталога и назначения")

    def move(self, old, new):
        """Переименовывает узел, сохраняя ссылки из вложенных каталогов."""
        source = self.resolve(old)
        if not source.parent or old.rstrip("/").split("/")[-1] in (".", ".."):
            raise ValueError("нельзя перемещать корень, . или ..")
        folder, name = self.destination(source, new)
        self.validate_move(source, folder, name)
        previous = source.parent
        del previous.children[source.name]
        source.name = name
        source.parent = folder
        folder.children[name] = source
        previous.modified = folder.modified = time_ns()
        return ""
