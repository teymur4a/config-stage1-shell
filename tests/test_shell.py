"""Проверки диалога и команд."""

import getpass
import socket
import unittest

from src.gui import title
from src.shell import Shell


class ShellTests(unittest.TestCase):
    def setUp(self):
        self.shell = Shell()
        self.run_line = self.shell.execute

    def test_title(self):
        self.assertIn(getpass.getuser(), title())
        self.assertIn(socket.gethostname(), title())

    def test_errors(self):
        for line in ("unknown", "cd a b", "ls a b", "exit x"):
            with self.assertRaises(ValueError):
                self.run_line(line)
        self.assertFalse(self.shell.closed)

    def test_exit(self):
        self.assertEqual(self.run_line("   "), "")
        self.run_line("exit")
        self.assertTrue(self.shell.closed)

    def test_navigation(self):
        run = Shell("examples/deep.json").execute
        self.assertEqual(run("ls"), "home  readme.txt  tmp")
        run("cd   /home//student/docs/")
        self.assertEqual(run("pwd"), "/home/student/docs")
        self.assertEqual(run("ls ./notes.txt"), "notes.txt")
        self.assertEqual(run("ls draft"), "")
        self.assertEqual(run("ls .."), "docs  photo.bin")
        self.assertEqual(run("tree"), ".\n├── draft\n└── notes.txt")
        self.assertIn("│       ├── docs", run("tree /"))
        run("cd ../../../../")
        self.assertEqual(run("pwd"), "/")
        run("cd home")
        run("cd")
        self.assertEqual(run("pwd"), "/")

    def test_command_errors(self):
        run = Shell("examples/deep.json").execute
        for line in ("ls x", "cd readme.txt", "tree readme.txt/",
                     "date x", "pwd a", "tree a b", "cd x/.."):
            with self.assertRaises(ValueError):
                run(line)
        self.assertEqual(run("pwd"), "/")
        self.assertRegex(run("date"), r"^\d{4}-\d\d-\d\d .* [+-]\d{4}$")
