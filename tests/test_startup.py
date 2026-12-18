"""Проверки сценария без графического дисплея."""

import unittest
from unittest.mock import Mock

from src.gui import Terminal
from src.shell import Shell


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.window = Terminal.__new__(Terminal)
        self.window.shell = Shell("examples/min.json", "examples/config.txt")
        self.window.write = Mock()
        self.window.label = Mock()

    def test_config(self):
        self.assertEqual(
            self.window.shell.execute("conf-dump"),
            "vfs=examples/min.json\nscript=examples/config.txt",
        )

    def test_script(self):
        self.window.startup()
        output = [c.args[0] for c in self.window.write.call_args_list]
        self.assertIn("examples/config.txt:6:", "\n".join(output))
        self.assertFalse(any("#" in line for line in output))
        self.assertEqual(output[-1], self.window.shell.config())

    def test_missing(self):
        self.window.shell.script = "missing.txt"
        self.window.startup()
        self.assertEqual(self.window.write.call_args.args[-1], "error")
