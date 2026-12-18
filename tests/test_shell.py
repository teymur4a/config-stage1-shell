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

    def test_stubs(self):
        self.assertEqual(self.run_line(" ls   dir  "), "ls dir")
        self.assertEqual(self.run_line("cd"), "cd")
