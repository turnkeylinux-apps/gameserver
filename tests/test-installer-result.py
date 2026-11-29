#!/usr/bin/python3
"""Check the game install marker reflects a successful service start."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'overlay/usr/local/bin/gameserver-init'

class InstallerResultTest(unittest.TestCase):
    def run_install(self, fail_start):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ('bin', 'games/games/etl', 'etc/gameserver', 'log'):
                (root / directory).mkdir(parents=True, exist_ok=True)
            (root / 'games/games/etl/game_properties.sh').write_text('GAME=etl\n')
            (root / 'games/auto_install.sh').write_text('#!/bin/bash\nexit 0\n')
            (root / 'sudoers').write_text('#gameuser ALL=(ALL) NOPASSWD: /usr/bin/apt-get\n')
            for name, body in {'systemctl': 'if [ "$1" = start ] && [ "$FAIL_START" = yes ]; then exit 1; fi\nexit 0', 'visudo': 'exit 0'}.items():
                stub = root / 'bin' / name
                stub.write_text('#!/bin/sh\n' + body + '\n'); stub.chmod(0o755)
            script = SCRIPT.read_text().replace('/var/log/gameserver/install.log', str(root / 'log/install.log')).replace('/root/gameservers', str(root / 'games')).replace('/etc/sudoers.d/gameserver-install', str(root / 'sudoers')).replace('/etc/gameserver', str(root / 'etc/gameserver'))
            task = root / 'run'; task.write_text(script)
            env = os.environ.copy(); env.update(PATH=str(root / 'bin') + ':' + env['PATH'], GAME='etl', FAIL_START='yes' if fail_start else 'no')
            result = subprocess.run(['bash', str(task)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            return result.returncode, (root / 'etc/gameserver/installation.done').exists()
    def test_marker_after_success(self): self.assertEqual(self.run_install(False), (0, True))
    def test_start_failure_leaves_retryable_state(self): self.assertEqual(self.run_install(True), (1, False))

if __name__ == '__main__': unittest.main()
