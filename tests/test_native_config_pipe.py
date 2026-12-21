"""Exercise a Codex-style stdio probe without an account or model turn."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import automatic_codex


FIXTURE = '''
import json,sys,time

for line in sys.stdin:
    call = json.loads(line)
    if call['method'] == 'initialize':
        print(json.dumps({'id':call['id'], 'result':{}}), flush=True)
    elif call['method'] == 'config/read':
        if sys.argv[1] == 'timeout':
            time.sleep(20)
        elif sys.argv[1] == 'large':
            sys.stdout.write('x' * (2 * 1024**2))
            sys.stdout.flush()
        else:
            print(json.dumps({'id':call['id'], 'result':call['params']}), flush=True)
    elif call['method'] != 'initialized':
        raise ValueError(f'Unexpected request: {call["method"]}')
'''


class ConfigProbeTests(unittest.TestCase):
    def probe(self, mode, timeout=4):
        spawn = subprocess.Popen
        with tempfile.TemporaryDirectory() as name:
            project = Path(name)
            with patch.object(automatic_codex.subprocess, 'Popen',
                              side_effect=lambda argv, **kwargs: spawn(
                                  [sys.executable,'-I','-S','-u','-c',FIXTURE,mode], **kwargs,
                              )), patch.object(automatic_codex,'TRUST_TIMEOUT',timeout):
                return automatic_codex.read_native_config('codex-fixture',project,project)

    def test_reads_native_reply_on_a_subprocess_pipe(self):
        result = self.probe('response')
        self.assertIs(result['includeLayers'],True)
        self.assertTrue(Path(result['cwd']).is_absolute())

    def test_times_out_if_child_does_not_reply(self):
        with self.assertRaises(TimeoutError):
            self.probe('timeout',timeout=0.6)

    def test_rejects_an_oversized_undelimited_reply(self):
        with self.assertRaisesRegex(ValueError,'Invalid native Codex response'):
            self.probe('large')
