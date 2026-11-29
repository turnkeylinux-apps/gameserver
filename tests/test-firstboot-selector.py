#!/usr/bin/python3
"""Exercise first-login and headless GameServer selection decisions."""
import os
import pty
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().parents[1] / 'overlay/usr/lib/inithooks/firstboot.d/40gameserver'

class SelectionTest(unittest.TestCase):
    def run_hook(self, interactive, fence, game='', sec_updates='', tty=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'bin').mkdir()
            (root / 'hooks/bin').mkdir(parents=True)
            log = root / 'events'
            def stub(path, body):
                path.write_text('#!/bin/sh\n' + body + '\n')
                path.chmod(0o755)
            stub(root / 'bin/systemctl', 'if [ "$1" = "-q" ]; then [ "$FENCE" = yes ]; else exit 0; fi')
            stub(root / 'hooks/bin/setpass.py', 'exit 0')
            stub(root / 'hooks/bin/gameserver.py', 'printf "repo=%s branch=%s\\n" "$1" "$2" >> "$EVENTS"')
            stub(root / 'bin/gameserver-init', 'printf "init game=%s\\n" "$GAME" >> "$EVENTS"')
            config = root / 'defaults'
            config.write_text('INITHOOKS_PATH="' + str(root / 'hooks') + '"\nINITHOOKS_CONF="/nonexistent"\n')
            source = HOOK.read_text().replace('. /etc/default/inithooks', '. "' + str(config) + '"').replace('/usr/local/bin/gameserver-init', str(root / 'bin/gameserver-init'))
            hook = root / 'hook'; hook.write_text(source)
            env = os.environ.copy(); env.update(PATH=str(root / 'bin') + ':' + env['PATH'], EVENTS=str(log), FENCE='yes' if fence else 'no', GAME=game, SEC_UPDATES=sec_updates, APP_PASS='', APP_GAMESERVER_REPO='', APP_GAMESERVER_BRANCH='')
            if interactive: env['_TURNKEY_INIT'] = '1'
            else: env.pop('_TURNKEY_INIT', None)
            if tty:
                master, slave = pty.openpty()
                try:
                    result = subprocess.run(['bash', str(hook)], env=env, stdin=slave, capture_output=True, text=True)
                finally:
                    os.close(master)
                    os.close(slave)
            else:
                result = subprocess.run(['bash', str(hook)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return log.read_text()
    def test_first_login_offers_selection_even_with_fence_and_updates(self):
        self.assertIn('init game=', self.run_hook(True, True, sec_updates='FORCE', tty=True))
    def test_setup_only_without_tty_defers_selection(self):
        self.assertNotIn('init game=', self.run_hook(True, True, sec_updates='FORCE'))
    def test_no_tty_without_fence_or_updates_defers_selection(self):
        self.assertNotIn('init game=', self.run_hook(True, False))
    def test_headless_without_game_defers_selection(self):
        events = self.run_hook(False, True)
        self.assertNotIn('init game=', events)
        self.assertIn('repo=--gameserver-repo=https://github.com/jesinmat/linux-gameservers.git', events)
    def test_headless_explicit_game_starts_install(self):
        self.assertIn('init game=etl', self.run_hook(False, True, game='etl'))
    def test_reconfigure_offers_selection_without_fence(self):
        self.assertIn('init game=', self.run_hook(True, False, tty=True))

if __name__ == '__main__': unittest.main()
