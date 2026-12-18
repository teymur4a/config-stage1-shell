"""Проверки загрузки дерева и двоичных данных."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.vfs import VFS


class VFSTests(unittest.TestCase):
    def test_examples(self):
        self.assertFalse(VFS("examples/min.json").root.children)
        files = VFS("examples/files.json").root.children
        self.assertEqual(files["bytes.bin"].data, bytes([0, 255, 16]))
        self.assertFalse(files["empty.txt"].is_dir())
        node = VFS("examples/deep.json").root
        for name in ("home", "student", "docs", "notes.txt"):
            node = node.children[name]
        self.assertEqual(node.data, b"Hello\n")

    def test_invalid(self):
        cases = ('{"a":1}', '{"a":{},"a":{}}', '[]', '{', '{"..":{}}')
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.json"
            for data in cases:
                path.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    VFS(path)
        with self.assertRaises(ValueError):
            VFS("examples/bad.json")
