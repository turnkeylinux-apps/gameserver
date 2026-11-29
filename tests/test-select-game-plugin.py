#!/usr/bin/python3
"""Ensure the console reports the installer result accurately."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

PLUGIN = Path(__file__).resolve().parents[1] / 'overlay/usr/lib/confconsole/plugins.d/Game_Server/select_game.py'
spec = importlib.util.spec_from_file_location('select_game', PLUGIN)
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

class Console:
    def __init__(self): self.messages = []
    def msgbox(self, title, text): self.messages.append((title, text))

class ResultTest(unittest.TestCase):
    def test_result_messages(self):
        for status, finished, expected in [(0, False, None), (0, True, 'successfully installed'), (256, False, 'Installation failed')]:
            with self.subTest(status=status, finished=finished):
                console = Console(); plugin.console = console
                with patch.object(plugin.os.path, 'exists', side_effect=[False, finished] if status == 0 else [False]), patch.object(plugin.os, 'system', return_value=status) as command:
                    plugin.run()
                command.assert_called_once_with('/usr/local/bin/gameserver-init')
                text = ' '.join(message for _, message in console.messages)
                if expected: self.assertIn(expected, text)
                else: self.assertNotIn('successfully installed', text)

if __name__ == '__main__': unittest.main()
