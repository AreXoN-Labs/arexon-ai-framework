"""Automatic Codex configuration and trust regressions."""
from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


def tool(name):
    spec = importlib.util.spec_from_file_location(name,ROOT/'tools'/f'{name}.py')
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@unittest.skipUnless(sys.platform in ('darwin','linux'), 'POSIX automatic enrollment adapter')
class AutomaticCodexTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.home = self.root/'installation'
        self.home.mkdir(mode=0o700)
        self.codex = self.root/'codex'
        self.codex.mkdir(mode=0o700)
        self.user_home = self.root/'user'
        self.user_home.mkdir(mode=0o700)
        self.project = self.root/'sample'
        self.project.mkdir()
        self.integration = tool('automatic_codex')
        self.delivery = tool('macos_delivery')
        self.bridge = tool('codex_project')
        self.registry = tool('project_registry')
        env = patch.dict(os.environ, {'CODEX_HOME': str(self.codex), 'SHELL': '/bin/zsh'})
        env.start()
        self.addCleanup(env.stop)
        home = patch.object(Path,'home',return_value=self.user_home)
        home.start()
        self.addCleanup(home.stop)

    def test_exact_native_trust_requires_active_user_decision_and_effective_approval(self):
        scopes = {'projects':{str(self.project):{'trust_level':'trusted'}}}
        user = {'name':{'type':'user'},'config':scopes}
        project = {'name':{'type':'project'},'config':scopes}
        evaluate = lambda layers, effective=scopes:self.integration.exact_trust(
            {'config':effective,'layers':layers},self.project)
        self.assertTrue(evaluate([user,project]))
        self.assertFalse(evaluate([project]))
        self.assertFalse(evaluate([user,dict(project,disabledReason='Untrusted')]))
        self.assertFalse(evaluate([user],{'projects':{}}))

    def test_opt_in_preserves_native_trust_unrelated_hooks_and_is_idempotent(self):
        path = self.codex/'hooks.json'
        retained = {'hooks':{'SessionStart':[{'matcher':'resume','hooks':[
            {'type':'command','command':'/usr/bin/true','statusMessage':'Unrelated'}]}]}}
        path.write_text(json.dumps(retained))
        trust = self.codex/'config.toml'
        trust.write_bytes(b'# prior user configuration\n')
        shell = self.user_home/'.zshrc'
        previous = b'# prior shell configuration with no final newline'
        shell.write_bytes(previous)
        shell.chmod(0o600)
        enable = lambda:self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        enable()
        first = shell.read_bytes()
        self.assertTrue(first.startswith(previous))
        self.assertIn(b'export PATH=',first)
        self.assertTrue(self.integration.integration_enabled(self.home))
        self.assertTrue(os.access(self.home/'codex-bin/codex',os.X_OK))
        enable()
        self.assertEqual(shell.read_bytes(),first)
        self.integration.configure(self.home,self.delivery,None,enabled=False)
        self.integration.configure(self.home,self.delivery,None,enabled=False)
        self.assertEqual(shell.read_bytes(),previous)
        self.assertEqual(trust.read_bytes(),b'# prior user configuration\n')
        self.assertEqual(json.loads(path.read_bytes()),retained)
        self.assertFalse(self.integration.integration_enabled(self.home))
        self.assertEqual(subprocess.run([str(self.home/'codex-bin/codex'),'--version']).returncode,0)

    def test_edited_owned_shell_block_stops_cleanup_but_revokes_enrollment(self):
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        shell = self.user_home/'.zshrc'
        edited = shell.read_bytes().replace(b'export PATH=',b'unset PATH # =')
        shell.write_bytes(edited)
        for _ in range(2):
            with self.assertRaisesRegex(ValueError,'was edited'):
                self.integration.configure(self.home,self.delivery,None,enabled=False)
            self.assertFalse(self.integration.integration_enabled(self.home))
            self.assertEqual(shell.read_bytes(),edited)

    def test_opt_in_and_disable_keep_an_existing_updater_journal(self):
        from arexon.workflows.operations import Change, OwnedChanges
        with OwnedChanges(str(self.home),'installer-update') as owner:
            result = owner.apply(owner.plan('existing-update',[Change('example',None,b'marker')]))
            self.assertEqual(result['status'],'APPLIED')
        marker = self.home/'.arexon-operations/owner.json'
        previous = marker.read_bytes()
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        self.integration.configure(self.home,self.delivery,None,enabled=False)
        self.assertEqual(marker.read_bytes(),previous)
        self.assertTrue(self.integration.settings(self.home)['shell_cleaned'])

    def test_redirected_control_cannot_select_an_executable_or_activate(self):
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        control = self.home/'codex-control'
        destination = self.root/'redirected'
        control.rename(destination)
        control.symlink_to(destination,target_is_directory=True)
        self.assertFalse(self.integration.integration_enabled(self.home))
        with self.assertRaises((OSError,ValueError)):
            self.delivery.automatic_receipt(self.home)

    def test_shell_exchange_preserves_open_original_and_mode(self):
        shell = self.user_home/'.zshrc'
        shell.write_bytes(b'export OTHER_SETTING=enabled\n')
        shell.chmod(0o640)
        with shell.open('ab') as editor:
            self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
            editor.write(b'# a late editor save\n')
        backups = list(self.user_home.glob('.arexon-shell-*/previous-shell-config'))
        self.assertEqual(len(backups),1)
        self.assertTrue(backups[0].read_bytes().endswith(b'# a late editor save\n'))
        self.assertEqual(shell.stat().st_mode & 0o777,0o640)
        self.assertTrue(shell.read_bytes().startswith(b'export OTHER_SETTING=enabled\n'))

    def test_broken_optional_adapter_does_not_consume_original_arguments(self):
        native = self.root/'native-codex'
        native.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
        native.chmod(0o700)
        (self.home/self.integration.ENTRY).write_text('deliberately invalid Python {')
        self.integration.configure(self.home,self.delivery,str(native),enabled=True)
        shim = self.home/'codex-bin/codex'
        arguments = ['-c','some setting with spaces','resume','--last']
        result = subprocess.run([str(shim),*arguments],capture_output=True,check=True)
        self.assertEqual(result.stdout.decode().splitlines(),arguments)

    def test_known_local_arguments_only(self):
        resolve = lambda *args:self.integration.launch_directory(args,self.root)
        self.assertEqual(resolve(),self.root)
        self.assertEqual(resolve('--cd','sample','resume','--last'),self.project)
        self.assertEqual(resolve('--cd=sample','--no-daemon'),self.project)
        for arguments in (
            ('--cd=',), ('--cd','sample','-C','sample'),
            ('resume','00000000-0000-0000-0000-000000000001'),
            ('--profile','alternate'), ('-c','projects.test.trust_level="untrusted"'),
            ('--remote','ws://localhost'), ('exec','a task'), ('a task',),
        ):
            with self.subTest(arguments=arguments):
                self.assertIsNone(resolve(*arguments))

    def test_local_git_exclusions_are_not_added_for_an_indexed_config(self):
        if not shutil.which('git'):
            self.skipTest('Git is unavailable')
        subprocess.run(['git','-C',str(self.project),'init','-q'],check=True)
        ignored = self.project/'.git/info/exclude'
        before = ignored.read_bytes()
        with self.assertRaises(RuntimeError):
            with self.integration.local_exclusions(self.bridge,self.project,self.registry.require_space):
                self.bridge.require_local_exclusions(self.project)
                raise RuntimeError('Restore exclusions after enrollment fails')
        self.assertEqual(ignored.read_bytes(),before)
        scoped = self.project/'.codex'
        scoped.mkdir()
        (scoped/'config.toml').write_text('# unchanged\n')
        subprocess.run(['git','-C',str(self.project),'add','.codex/config.toml'],check=True)
        with self.assertRaisesRegex(ValueError,'indexed'):
            with self.integration.local_exclusions(self.bridge,self.project,self.registry.require_space):
                self.fail('Indexed configuration cannot be hidden')
        self.assertEqual(ignored.read_bytes(),before)

    def test_no_scope_write_on_unknown_trust_and_plain_launch(self):
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        _module = self.delivery.module
        def fixture_module(path):
            if path.name=='daily.py':
                from types import SimpleNamespace
                return SimpleNamespace(admit=lambda unused:None)
            return _module(path)
        mock_delivery = patch.object(self.delivery,'module',side_effect=fixture_module)
        mock_delivery.start()
        self.addCleanup(mock_delivery.stop)
        def attempt(*args):
            return self.integration.enroll_for_launch(self.home,self.root/'app',ROOT,self.delivery,list(args))
        directory = Path.cwd()
        self.addCleanup(os.chdir,directory)
        os.chdir(self.project)
        with patch.object(self.integration,'read_native_config',return_value={'config':{},'layers':[]}) as probe:
            with redirect_stdout(StringIO()) as output:
                with self.assertRaisesRegex(PermissionError,'enrollment was deferred'):
                    attempt()
            self.assertEqual(output.getvalue().strip(),'untrusted')
            probe.assert_called_once()
        with (patch.object(self.integration,'read_native_config',side_effect=AssertionError('unexpected probe')),
              redirect_stdout(StringIO()) as output):
            attempt('-c','projects.test.trust_level="untrusted"')
            with patch.dict(os.environ, {'AREXON_NATIVE_ONLY':'1'}):
                attempt()
        self.assertEqual(output.getvalue().splitlines(),['skipped','disabled'])
        self.assertFalse((self.project/'.codex').exists())
        self.assertFalse((self.home/'projects.json').exists())

    def test_terminal_status_is_whitelisted_and_forwards_native_launch(self):
        native = self.root/'native-codex'
        native.write_text('#!/bin/sh\nprintf "%s\\n" native "$@"\n')
        native.chmod(0o700)
        prepare = self.home/self.integration.ENTRY
        self.integration.configure(self.home,self.delivery,str(native),enabled=True)
        shim = self.home/'codex-bin/codex'
        for status, exit_code, label, explanation in (
                ('active',0,'ACTIVE','Project integration: OK'),
                ('untrusted',2,'INACTIVE','exit and reopen Codex'),
                ('disabled',0,'INACTIVE','Integration is disabled'),
                ('active\nforged status',0,'INACTIVE','could not be verified'),
                ('',2,'INACTIVE','could not be verified'),
        ):
            with self.subTest(status=status):
                prepare.write_text(f'print({status!r})\nraise SystemExit({exit_code})\n')
                result = subprocess.run([str(shim),'--no-daemon'],capture_output=True,check=True)
                self.assertEqual(result.stdout.decode().splitlines(),['native','--no-daemon'])
                self.assertIn(f'AreXoN Framework: {label}\n',result.stderr.decode())
                self.assertIn(explanation,result.stderr.decode())
                self.assertNotIn('forged status',result.stderr.decode())
        result = subprocess.run([str(shim),'--version'],capture_output=True,check=True)
        self.assertEqual(result.stderr,b'')

    def test_accepts_legacy_launcher_without_replacing_it(self):
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        shim = self.home/'codex-bin/codex'
        original = self.integration._launcher(self.home,'/usr/bin/true',legacy=True)
        shim.write_bytes(original)
        self.integration.configure(self.home,self.delivery,'/usr/bin/true',enabled=True)
        self.assertEqual(shim.read_bytes(),original)

    def test_active_requires_the_owned_endpoint_and_native_tool_availability(self):
        import tomllib
        root = self.project
        key = 'project-sample'
        registry = self.registry.Registry(self.home/'projects.json')
        identity = (123,456,789)
        scope = Mock(path=root)
        scope.durable_identity.return_value = identity
        raw = self.bridge._server_block(
            root,self.home,self.home/self.integration.ENTRY,False,
            binding=(identity,root,registry.path,key),
        )
        expected = tomllib.loads(raw.decode())['mcp_servers'][self.bridge.NAME]
        found = dict(enabled=True,command=expected['command'],args=expected['args'])
        request = Mock(side_effect=[{}, None, {'tools':[{'name':'arexon_support'}]}])
        def check(actual, requirements=None):
            native = dict(requirements=requirements,config={'mcp_servers':{self.bridge.NAME:actual}})
            return self.integration._confirm_support(
                self.home,registry,self.bridge,scope,key,native,root,self.codex,
            )
        with (patch.object(self.bridge,'owned_server_block',return_value=raw),
              patch.object(self.integration,'_stdio_rpc') as rpc):
            for alternate, requirements in (
                    (dict(found,disabled_tools=['arexon_support']),None),
                    (dict(found,enabled_tools=['other_tool']),None),
                    (dict(found,omit_tools_from=['direct']),None),
                    (dict(found,command='/unexpected/executable'),None),
                    (dict(found,enabled=False),None),
                    (found,{'allowLocal':False}),
            ):
                with self.subTest(alternate=alternate,requirements=requirements):
                    self.assertFalse(check(alternate,requirements))
            rpc.assert_not_called()
            rpc.return_value.__enter__.return_value = request
            self.assertTrue(check(found))
            called = rpc.call_args
            self.assertEqual(called.args[0],[expected['command'],*expected['args']])
            self.assertTrue(called.kwargs['mcp'])
            self.assertEqual(set(called.args[2]),{'HOME','PATH','CODEX_HOME'})
            self.assertEqual(request.call_args_list[-1].args,('tools/list',{},2))
