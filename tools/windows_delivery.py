"""Per-user Windows entry point for the shared owned lifecycle and C09 switch."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
PROFILE = 'daily-local'


def load_tool(name):
    spec = importlib.util.spec_from_file_location('windows_delivery_'+name, ROOT/'tools'/f'{name}.py')
    tool = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = tool
    spec.loader.exec_module(tool)
    return tool


lifecycle = load_tool('lifecycle')
update_candidate = load_tool('update_candidate')
windows_candidate = load_tool('windows_candidate')
sys.modules['windows_candidate'] = windows_candidate


def parse_control(config, root):
    value = json.loads(config)
    if type(value) is not dict or set(value) != {'app'} or type(value['app']) is not str:
        raise ValueError('Invalid Windows application pointer')
    app = windows_candidate.path(value['app'])
    if app != root/'app' and (app.parent != root/'versions' or not re.fullmatch(r'[0-9a-f]{24}', app.name)):
        raise ValueError('Application lies outside the owned store')
    return app


def inventory(root):
    paths = []
    legacy = root/'app'
    if os.path.lexists(legacy):
        paths.append(legacy)
    versions = root/'versions'
    if os.path.lexists(versions):
        windows_candidate.directory_identity(versions)
        paths.extend(sorted(p for p in versions.iterdir() if re.fullmatch(r'[0-9a-f]{24}', p.name)))
    return paths


def initial_selection(root, control, app):
    _, bootstrap = update_candidate._helpers()
    update_candidate._admit(app, lifecycle, bootstrap)
    store = windows_candidate.Session(control, initial=True)
    try:
        if store.observed() != (None, None):
            raise ValueError('An installed version is already selected')
        store.replace(update_candidate._raw({'app':str(app)}), None)
    finally:
        store.close()


def operate(args):
    root = windows_candidate.path(args.state_dir)
    windows_candidate.directory_identity(root)
    control = root/'active.json'
    if args.operation in ('prepare','disable-project','diagnose','mcp'):
        return integration(args,root,control)
    if args.operation == 'inspect':
        return update_candidate.inspect(control)
    if os.path.lexists(root/'inactive.json'):
        raise ValueError('A partial removal needs explicit reconciliation before maintenance')
    if args.operation == 'uninstall':
        if not control.exists():
            if not (root/'app').is_dir():
                raise ValueError('No admitted Windows application is present')
            initial_selection(root, control, root/'app')
        _, bootstrap = update_candidate._helpers()
        chosen = parse_control(windows_candidate.control(control)[0], root)
        update_candidate._admit(chosen, lifecycle, bootstrap)
        manager = windows_candidate.Session(control)
        try:
            if parse_control(manager.observed()[0], root) != chosen:
                raise ValueError('Selected application changed')
            paths = inventory(root)
            for app in paths:
                windows_candidate.directory_identity(app)
                admission = bootstrap.read_control(app/'.arexon-admission.json')
                receipt = bootstrap.read_control(app/'.arexon-receipt.json')
                lifecycle.validate_uninstall_plan(app, receipt, admission)
            manager.verify()
            tombstone = root/'inactive.json'
            control.rename(tombstone)
            retained = []
            try:
                for app in paths:
                    if lifecycle.uninstall(app)['state'] != 'REMOVED':
                        retained.append(str(app))
            except (OSError,ValueError,TypeError,KeyError):
                return {'status':'PARTIAL', 'automatic_replay':False, 'selection':str(tombstone)}
            if retained:
                return {'status':'PARTIAL','retained':retained,'automatic_replay':False}
            tombstone.unlink()
            return {'status':'REMOVED','retained_user_state':True}
        finally:
            manager.close()
    if args.operation == 'rollback':
        config, receipt = windows_candidate.control(control)
        parse_control(config, root)
        if receipt is None:
            raise ValueError('No admitted rollback receipt')
        record = json.loads(receipt)
        parse_control(update_candidate._raw({'app':record['before_app']['app']}),root)
        host = update_candidate.CandidateUpdates(control)
        plan = host.prepare_rollback(windows_candidate.digest(config), 'rollback-'+uuid.uuid4().hex,
                                     record['operation_id'])
        return host.apply(plan, host.authorize(plan))

    manifest = json.loads(windows_candidate.read(args.bundle/'bundle.json', 131072))
    if (manifest.get('target') != 'windows-amd64' or
            not re.fullmatch(r'arexon_ai_framework-[A-Za-z0-9.+]+-py3-none-any\.whl', manifest['wheel']) or
            not re.fullmatch(r'sha256:[a-f0-9]{64}', manifest['sha256'])):
        raise ValueError('Invalid Windows bundle identity')
    wheel = args.bundle/manifest['wheel']
    versions = root/'versions'
    if not os.path.lexists(versions):
        versions.mkdir()
    windows_candidate.directory_identity(versions)
    app = versions/manifest['sha256'][7:31]
    if args.operation == 'install':
        if os.path.lexists(control):
            current_config, _ = windows_candidate.control(control)
            current = parse_control(current_config, root)
            _, bootstrap = update_candidate._helpers()
            if update_candidate._admit(current, lifecycle, bootstrap)['wheel_digest'] == manifest['sha256']:
                return {'status':'INSTALLED','version':manifest['version'],'already_selected':True}
            raise ValueError('Another active installation exists. Use Update.')
        if os.path.lexists(root/'app'):
            raise ValueError('A previous flat installation exists. Use Update.')
        result = lifecycle.preflight(wheel, app, manifest['sha256'], profile=PROFILE)
        if result['sqlite']['state_version_floor'] != 'MET':
            raise ValueError('The selected interpreter does not meet the SQLite floor')
        receipt = lifecycle.install(wheel, app, manifest['sha256'], profile=PROFILE)
        lifecycle.verify_startup(app, receipt['application_version'])
        initial_selection(root, control, app)
        return {'status':'INSTALLED','version':receipt['application_version']}
    if not os.path.lexists(control) and (root/'app').is_dir():
        initial_selection(root, control, root/'app')
    config, _ = windows_candidate.control(control)
    parse_control(config, root)
    host = update_candidate.CandidateUpdates(control)
    plan = host.prepare_update(wheel, app, manifest['sha256'], PROFILE,
                               windows_candidate.digest(config), 'update-'+uuid.uuid4().hex)
    return host.apply(plan, host.authorize(plan))



def integration(args, root, control):
    if os.path.lexists(root/'inactive.json'):
        raise ValueError('The selected application is unavailable')
    configured, _ = windows_candidate.control(control)
    app = parse_control(configured,root)
    _, bootstrap = update_candidate._helpers()
    update_candidate._admit(app,lifecycle,bootstrap,profile=PROFILE)
    automatic = load_tool('automatic_codex')
    bridge = load_tool('codex_project')
    registry = load_tool('project_registry')
    daily = load_tool('daily')
    onboarding = load_tool('windows_onboarding')
    modules = automatic, bridge, registry, daily
    if args.operation=='mcp':
        return onboarding.serve(root,Path(__file__).absolute(),modules,app,
                                Path(args.project),args.key,args.identity)
    launch = args.launch[1:] if args.launch[:1]==['--'] else args.launch
    cwd = automatic.launch_directory(launch,Path.cwd())
    if cwd is None:
        return {'status':'skipped'}
    if args.operation=='diagnose':
        proof = onboarding.diagnose(root,Path(__file__).absolute(),modules,args.native,cwd)
        receipt = bootstrap.strict_json((app/'.arexon-receipt.json').read_bytes())
        return {'status':'observed','version':receipt['application_version'],**proof}
    return {'status':onboarding.prepare(root,Path(__file__).absolute(),modules,
                                        args.native,cwd,disable=args.operation=='disable-project')}

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--bundle', type=Path)
    actions = parser.add_subparsers(dest='operation',required=True)
    for action in ('inspect','install','update','rollback','uninstall'):
        actions.add_parser(action,allow_abbrev=False)
    for action in ('prepare','disable-project','diagnose'):
        sub = actions.add_parser(action,allow_abbrev=False)
        sub.add_argument('--native',type=Path,required=True)
        sub.add_argument('launch',nargs=argparse.REMAINDER)
    mcp = actions.add_parser('mcp',allow_abbrev=False)
    mcp.add_argument('--project',required=True)
    mcp.add_argument('--profile',dest='key',required=True)
    mcp.add_argument('--identity',type=int,nargs=3,required=True)
    args = parser.parse_args()
    if not (os.name == 'nt' and sys.flags.isolated and sys.flags.no_site):
        parser.exit(2, 'Use the trusted native Windows interpreter with -I -S.\n')
    # Trusted checkout-style imports are allowed only from this exact verified
    # adapter. The product bootstrap still has its own independent admission.
    if args.operation in ('install','update') and args.bundle is None:
        parser.error('the verified bundle is required')
    try:
        result = operate(args)
        if args.operation=='mcp':
            return result
        print(json.dumps(result, sort_keys=True))
        return 2 if result['status'] == 'PARTIAL' else 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f'Windows lifecycle stopped: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
