"""Проверка настоящего окна на компьютере с графическим дисплеем."""

import tkinter as tk
import unittest

from src.gui import Terminal, title
from src.shell import Shell


class WindowTest(unittest.TestCase):
    def test_window(self):
        root = tk.Tk()
        window = Terminal(root, Shell("examples/deep.json"))
        root.update()
        self.assertEqual(root.title(), title())
        for line in ("cd /home", "pwd", "unknown"):
            window.entry.insert(0, line)
            window.submit()
        output = window.log.get("1.0", "end")
        self.assertIn("\n/home\n", output)
        self.assertIn("неизвестная команда", output)
        self.assertEqual(window.entry.get(), "")
        window.entry.insert(0, "exit")
        window.submit()
        self.assertTrue(window.shell.closed)
