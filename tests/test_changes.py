"""Проверки изменения VFS и сохранности источника."""

import unittest
from pathlib import Path
from unittest.mock import patch

from src.shell import Shell


class ChangeTests(unittest.TestCase):
    def setUp(self):
        self.path = Path("examples/deep.json")
        self.before = self.path.read_bytes()
        self.shell = Shell(str(self.path))
        self.run_line = self.shell.execute
        self.fs = self.shell.fs

    def tearDown(self):
        self.assertEqual(self.before, self.path.read_bytes())

    def test_touch(self):
        self.run_line("touch /tmp/new")
        self.assertEqual(self.fs.resolve("tmp/new").data, b"")
        node = self.fs.resolve("readme.txt")
        with patch("src.vfs.time_ns", return_value=123):
            self.run_line("touch readme.txt")
        self.assertEqual(node.modified, 123)
        self.assertEqual(node.data, b"VFS\n")

    def test_move(self):
        run = self.run_line
        run("cd home/student/docs")
        run("mv notes.txt text")
        run("mv text /tmp/")
        run("mv /tmp/text /readme.txt")
        self.assertEqual(self.fs.resolve("/readme.txt").data, b"Hello\n")
        run("mv /home /tmp")
        self.assertEqual(run("pwd"), "/tmp/home/student/docs")
        run("mv ../docs ../archive")
        self.assertEqual(run("pwd"), "/tmp/home/student/archive")

    def test_reject(self):
        original = self.run_line("tree /")
        for line in ("mv / tmp", "mv home home/student", "mv home readme.txt",
                     "mv readme.txt readme.txt", "touch x/y", "touch a/",
                     "mv readme.txt tmp/x/", "touch readme.txt/a", "touch",
                     "mv x", "vfs-load", "vfs-load examples/bad.json",
                     "vfs-load examples/missing.json"):
            with self.assertRaises((ValueError, OSError), msg=line):
                self.run_line(line)
            self.assertEqual(self.run_line("tree /"), original)

    def test_load(self):
        self.run_line("cd tmp")
        self.run_line("touch new")
        self.run_line("vfs-load examples/min.json")
        self.assertEqual(self.run_line("pwd"), "/")
        self.assertEqual(self.run_line("ls"), "")
        self.assertIn("vfs=examples/min.json", self.run_line("conf-dump"))
        self.run_line("touch after")
        self.assertEqual(self.run_line("ls"), "after")
