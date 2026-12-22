#!/usr/bin/env python3
"""Trusted external BP01 installer. Requires a reviewed checkout and -I -S.

This never invokes a resolver, package script, shell or global installer. Its caller
admits the interpreter/loader and grants this exact new target; receipts are data.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import base64
import csv
import email.parser
import hashlib
import importlib.util
import io
import json
import os
import re
from pathlib import Path
import stat
import subprocess
import zipfile

REPO = Path(__file__).resolve().parents[1]
VERSION = '0.1.0a4'  # Preserved recipes and receipts.
ALPHA_VERSION = '0.1.0a5'
DAILY_VERSION = '0.1.0a10.dev0'
PREVIOUS_DAILY_VERSIONS = ('0.1.0a9', '0.1.0a8', '0.1.0a7', '0.1.0a6')

# Adapter files executed by the existing daily-local lifecycle and project tools.
DAILY_ADAPTER_FILES = (
    'LICENSE', 'src/arexon_bootstrap.py', 'src/arexon/contracts/__init__.py',
    'tools/lifecycle.py', 'tools/update_candidate.py', 'tools/daily.py',
    'tools/codex_project.py', 'tools/task_support.py', 'tools/project_registry.py',
    'tools/project_memory.py',
)


WINDOWS_CANDIDATE_FILES = (
    'tools/windows_candidate.py', 'tools/windows_delivery.py',
    'tools/windows_onboarding.py', 'tools/windows_enable_codex.ps1',
    'src/arexon/__init__.py', 'src/arexon/state/__init__.py',
    'src/arexon/contracts/validation.py',
)


def adapter_inventory(root, filenames=DAILY_ADAPTER_FILES):
    root = Path(root).absolute()
    if root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError('Adapter requires an ordinary, non-redirected root')
    result = {}
    for filename in filenames:
        path = root / filename
        if not path.is_relative_to(root) or path.resolve(strict=False) != path:
            raise ValueError(f'Unsafe adapter component: {filename}')
        try:
            initial = path.lstat()
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
        except FileNotFoundError:
            raise ValueError(f'Missing adapter component: {filename}') from None
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= 1024 * 1024:
                raise ValueError(f'Invalid adapter component: {filename}')
            raw = stream.read(1024 * 1024 + 1)
            end = os.fstat(stream.fileno())
            final = path.lstat()
            # Keep each metadata comparison within its native observation API.
            # Windows fstat and lstat need not expose identical inode data.
            def stamp(item):
                return item.st_dev, item.st_ino, item.st_size, item.st_mtime_ns, item.st_ctime_ns
            if (len(raw) != info.st_size or info.st_size != final.st_size
                    or any(stat.S_ISLNK(item.st_mode) or getattr(item, 'st_file_attributes', 0) & 0x400
                           for item in (initial, final))
                    or stamp(info) != stamp(end) or stamp(initial) != stamp(final)
                    or os.name != 'nt' and stamp(info) != stamp(final)):
                raise ValueError(f'Adapter component changed: {filename}')
        result[filename] = 'sha256:' + hashlib.sha256(raw).hexdigest()
    return result

DIST = 'arexon_ai_framework-0.1.0a4.dist-info'
APP_FILES = {'arexon_bootstrap.py','arexon/__init__.py','arexon/cli/__init__.py',
             'arexon/installation/__init__.py','arexon/contracts/__init__.py',
             'arexon/contracts/output-v2.schema.json',
             'arexon/contracts/validation.py','arexon/contracts/contracts.schema.json',
             'arexon/contracts/ports.schema.json','arexon/contracts/reader-manifest.schema.json',
             'arexon/contracts/acceptance-plan.schema.json','arexon/core/__init__.py',
             'arexon/policies/__init__.py','arexon/readers/__init__.py','arexon/readers/snapshot.py',
             'arexon/readers/inventory.py','arexon/readers/discovery.py','arexon/extensions/__init__.py','arexon/cli/metadata.py','arexon/cli/project.py','arexon/state/__init__.py',
             'arexon/state/001-initial.sql','arexon/state/append-record.sql',
             'arexon/evidence/__init__.py','arexon/policies/rights.py','arexon/contracts/output-v3.schema.json'}
META_FILES = {DIST+'/'+n for n in ('METADATA','WHEEL','RECORD','top_level.txt','licenses/LICENSE')}
EXPECTED_FILES = APP_FILES | META_FILES
BP05_APP_FILES = frozenset(APP_FILES | {
    'arexon/contracts/supplied.py', 'arexon/readers/instruction.py', 'arexon/readers/pages.py',
    'arexon/extensions/metadata.py', 'arexon/extensions/guidance.py',
    'arexon/context/__init__.py', 'arexon/context/plan.py', 'arexon/context/delivery.py',
    'arexon/workflows/__init__.py', 'arexon/workflows/task.py', 'arexon/workflows/selection.py',
    'arexon/workflows/matching.py', 'arexon/workflows/intents.py',
    'arexon/cli/workflow.py', 'arexon/cli/semantic.py', 'arexon/cli/decisions.py',
    'arexon/performance/__init__.py', 'arexon/performance/quality.py',
    'arexon/performance/matching.py', 'arexon/performance/acceptance.py',
    'arexon/performance/usage.py',
    'arexon/cli/prepared.py', 'arexon/cli/local.py',
})

MVP_NEXT_APP_FILES = BP05_APP_FILES | frozenset({'arexon/extensions/catalog.py','arexon/cli/models.py','arexon/context/memory.py','arexon/workflows/engine.py'})

INTENSIVE02_APP_FILES = MVP_NEXT_APP_FILES | frozenset({'arexon/performance/accounting.py','arexon/performance/evaluation.py'})
INTENSIVE03_APP_FILES = INTENSIVE02_APP_FILES | frozenset({'arexon/context/retrieval.py','arexon/context/compaction.py'})


# Closed combined local recipe; optional transports/services remain unqualified.
SPECIALIST_IDS = ('specialist-agent-coordination', 'specialist-api-design', 'specialist-architecture', 'specialist-benchmark', 'specialist-context-handoff', 'specialist-cpp', 'specialist-data-analysis', 'specialist-db-migration', 'specialist-debugging', 'specialist-delivery-planning', 'specialist-documentation', 'specialist-dotnet', 'specialist-frontend-accessibility', 'specialist-git-review', 'specialist-go', 'specialist-incident-response', 'specialist-java', 'specialist-license-intake', 'specialist-ml-evaluation', 'specialist-mobile', 'specialist-model-integration', 'specialist-performance', 'specialist-postgres', 'specialist-product-research', 'specialist-project-planning', 'specialist-python', 'specialist-research', 'specialist-rust', 'specialist-security-review', 'specialist-sqlite', 'specialist-technical-writing', 'specialist-test-design')
INTENSIVE_CORE_APP_FILES = INTENSIVE03_APP_FILES | frozenset({
    "arexon/cli/recovery.py", "arexon/cli/host.py", "arexon/workflows/operations.py",
    "arexon/policies/admission.py", "arexon/workflows/automation.py",
    "arexon/library/__init__.py", "arexon/library/catalog.json",
}) | frozenset("arexon/library/skills/" + key + "/SKILL.md" for key in SPECIALIST_IDS)


NATIVE_LIBRARY_APP_FILES = (INTENSIVE_CORE_APP_FILES - frozenset({
    "arexon/library/catalog.json",
}) - frozenset("arexon/library/skills/" + key + "/SKILL.md" for key in SPECIALIST_IDS)) | frozenset({
    "arexon/library/packed.py", "arexon/library/catalog-v2.json",
    "arexon/library/project-quality.md",
}) | frozenset("arexon/library/bundles/part-" + str(index).zfill(2) + ".json" for index in range(8))


INTELLIGENT_RULES_APP_FILES = NATIVE_LIBRARY_APP_FILES | frozenset({'arexon/library/rule_management.py','arexon/library/rule-policy.json'})
LOCAL_ASSURANCE_APP_FILES = INTELLIGENT_RULES_APP_FILES | frozenset({
    'arexon/cli/verification.py', 'arexon/context/profiles.py', 'arexon/policies/publication.py',
    'arexon/verification/__init__.py',
})
AUTOMATION_LOCAL_APP_FILES = INTELLIGENT_RULES_APP_FILES | frozenset({
    'arexon/cli/mcp.py', 'arexon/cli/services.py',
    'arexon/context/workspace_memory.py', 'arexon/performance/experiment.py',
})
ALPHA_APP_FILES = LOCAL_ASSURANCE_APP_FILES | AUTOMATION_LOCAL_APP_FILES | frozenset({
    'arexon/cli/task_state.py', 'arexon/context/conversation.py',
    'arexon/policies/git_publication.py',
})
_PAYLOAD_PROFILES = {
    'bp04': frozenset(APP_FILES),
    'bp05': BP05_APP_FILES,
    'mvp-next': MVP_NEXT_APP_FILES,
    'intensive-02': INTENSIVE02_APP_FILES,
    'intensive-03': INTENSIVE03_APP_FILES,
    'intensive-core': INTENSIVE_CORE_APP_FILES,
    'native-library': NATIVE_LIBRARY_APP_FILES,
    'intelligent-rules': INTELLIGENT_RULES_APP_FILES,
    'local-assurance': LOCAL_ASSURANCE_APP_FILES,
    'automation-local': AUTOMATION_LOCAL_APP_FILES,
    'alpha-local': ALPHA_APP_FILES,
    'daily-local': ALPHA_APP_FILES,
}

def payload_files(profile='bp04'):
    """Explicit candidate recipe, not runtime/native/distribution admission.

    Keep the accepted BP04 default and historical artifact usable. BP05 ships only
    original inert modules, not benchmark corpora, tests, agents or executable skills.
    """
    if type(profile) is not str or profile not in _PAYLOAD_PROFILES:
        raise ValueError('Unknown payload profile')
    return _PAYLOAD_PROFILES[profile]


def payload_version(profile):
    payload_files(profile)
    return {'alpha-local': ALPHA_VERSION, 'daily-local': DAILY_VERSION}.get(profile, VERSION)


def supported_version(profile, version, *, allow_previous=False):
    current = payload_version(profile)
    if type(version) is not str:
        return False
    if profile != 'daily-local':
        return version == current
    if allow_previous and version in PREVIOUS_DAILY_VERSIONS:
        return True
    if '.dev' not in current:
        return version == current
    return re.fullmatch(re.escape(current) + r'\+(?:g[0-9a-f]{12}|d[0-9a-f]{16})', version) is not None


def wheel_version(names, profile, *, allow_previous=False):
    metadata = [name for name in names if re.fullmatch(r'arexon_ai_framework-[^/]+\.dist-info/METADATA', name)]
    if len(metadata) != 1:
        raise ValueError('Missing or ambiguous wheel version')
    version = metadata[0].removeprefix('arexon_ai_framework-').removesuffix('.dist-info/METADATA')
    if not supported_version(profile, version, allow_previous=allow_previous):
        raise ValueError('Unsupported wheel version for the selected profile')
    return version


def metadata_files(profile, *, version=None):
    if version is None:
        version = payload_version(profile)
    directory = 'arexon_ai_framework-' + version + '.dist-info/'
    return {directory + relative for relative in ('METADATA','WHEEL','RECORD','top_level.txt','licenses/LICENSE')}


def load_bootstrap():
    spec = importlib.util.spec_from_file_location('admitted_bootstrap', REPO/'src/arexon_bootstrap.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def output(value):
    print(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':')))


def read_wheel(path, expected_digest, *, profile='bp04', allow_previous=False):
    payload = payload_files(profile)
    if path.is_symlink() or not path.is_file() or path.stat().st_size>8388608:
        raise ValueError('Non-regular or oversized artifact')
    with path.open('rb') as stream:raw = stream.read(8388609)
    if len(raw)>8388608 or 'sha256:'+hashlib.sha256(raw).hexdigest()!=expected_digest:
        raise ValueError('Artifact identity mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos=archive.infolist();names=[i.filename for i in infos]
        members = set(names)
        version = wheel_version(names, profile, allow_previous=allow_previous)
        if len(members)!=len(names) or members != payload | metadata_files(profile, version=version):
            raise ValueError('Unexpected wheel payload')
        dist = 'arexon_ai_framework-' + version + '.dist-info'
        if any(i.file_size>1048576 or i.compress_size>8388608 or stat.S_ISLNK(i.external_attr>>16) for i in infos):
            raise ValueError('Unsupported wheel member')
        data={name:archive.read(name) for name in names}
    meta=email.parser.BytesParser().parsebytes(data[dist+'/METADATA'])
    if (meta['Name']!='arexon-ai-framework' or meta['Version']!=version or meta.get_all('Requires-Dist')
            or meta['License-Expression']!='MIT' or data[dist+'/licenses/LICENSE']!=(REPO/'LICENSE').read_bytes()):
        raise ValueError('Unexpected package metadata')
    if b'Root-Is-Purelib: true' not in data[dist+'/WHEEL'] or b'Tag: py3-none-any' not in data[dist+'/WHEEL']:
        raise ValueError('Unsupported wheel layout')
    records=list(csv.reader(io.StringIO(data[dist+'/RECORD'].decode('utf-8'))))
    if len(records)!=len(names) or {r[0] for r in records}!=set(names):
        raise ValueError('Incomplete wheel RECORD')
    for name, digest, size in records:
        if name==dist+'/RECORD':
            if digest or size:raise ValueError('Invalid self RECORD')
        elif digest!='sha256='+base64.urlsafe_b64encode(hashlib.sha256(data[name]).digest()).rstrip(b'=').decode() or size!=str(len(data[name])):
            raise ValueError('Wheel RECORD mismatch')
    return data


def new_target(value):
    path=Path(value).absolute()
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise ValueError('Target must be absent under an existing owned parent')
    # Reject redirected ancestors; never resolve and then silently widen the target.
    bootstrap=load_bootstrap()
    for parent in [path.parent,*path.parent.parents]:
        if bootstrap.is_link(parent):raise ValueError('Linked target ancestor')
    return path


def preflight(wheel, target, expected, *, profile='bp04'):
    """Inspect an explicit artifact, interpreter and fresh target without writing."""
    import shutil

    data = read_wheel(wheel, expected, profile=profile, allow_previous=True)
    version = wheel_version(data, profile, allow_previous=True)
    new_target(target)
    runtime = load_bootstrap().fingerprint()
    sqlite = {'version': None, 'state_version_floor': 'UNKNOWN'}
    try:
        import sqlite3
    except ImportError:
        sqlite['state_version_floor'] = 'UNAVAILABLE'
    else:
        sqlite = {'version': sqlite3.sqlite_version,
                  'state_version_floor': 'MET' if sqlite3.sqlite_version_info >= (3, 51, 3) else 'BELOW_MINIMUM'}
    return {'status': 'PRECONDITIONS_CHECKED', 'application_version': version,
            'artifact_digest': expected, 'payload_profile': profile,
            'platform': {key: runtime[key] for key in ('os', 'architecture', 'python_version', 'implementation')},
            'sqlite': sqlite, 'codex_discoverable': shutil.which('codex') is not None,
            'target': 'ABSENT', 'installation': 'NOT_RUN', 'publisher_authentication': 'NOT_RUN',
            'platform_qualification': 'NOT_RUN'}


def verify_startup(app, version, *, runtime=None):
    """Use a fresh isolated process to observe the installed CLI version."""
    result = subprocess.run([runtime or sys.executable, '-I', '-S', '-B',
                             str(app / 'arexon_bootstrap.py'), '--format', 'json', '--version'],
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=30, check=False)
    if result.returncode != 0 or len(result.stdout) > 32768:
        raise ValueError('Installed CLI startup failed')
    observed = json.loads(result.stdout)
    if observed['runtime_observation']['application_version'] != version:
        raise ValueError('Installed CLI version differs from the receipt')


def install(wheel, target, expected, *, profile='bp04'):
    payload_files(profile)  # Reject unknown scope before runtime inspection or IO.
    bootstrap=load_bootstrap()
    runtime=bootstrap.fingerprint()
    data=read_wheel(wheel,expected,profile=profile,allow_previous=True)
    version = wheel_version(data, profile, allow_previous=True)
    target=new_target(target)
    # mkdir is exclusive. No overwrite of an existing destination, including races.
    target.mkdir(mode=0o700)
    try:
        for relative,raw in data.items():
            dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as stream:stream.write(raw)
        payload={n:bootstrap.file_hash(target/n) for n in sorted(data)}
        admission={'format_version':'1.0','runtime':runtime,'payload':payload,'wheel_digest':expected}
        with (target/'.arexon-admission.json').open('x') as stream:json.dump(admission,stream,sort_keys=True,separators=(',',':'))
        # Load only the already verified original record constructor, never an installer plugin.
        spec=importlib.util.spec_from_file_location('admitted_contracts',REPO/'src/arexon/contracts/__init__.py')
        contracts=importlib.util.module_from_spec(spec);spec.loader.exec_module(contracts)
        receipt=contracts.header('InstallReceipt','rcp-')
        receipt.update(application_version=version,artifact_digest=expected,runtime_version=runtime['python_version'],
                       runtime_artifact_digest=runtime['executable_digest'],bootstrap_digest=payload['arexon_bootstrap.py'],
                       file_changes=[dict(relative_path=n,before_digest=None,after_digest=payload[n],ownership='OWNED_UNCHANGED',action='CREATE') for n in sorted(payload)],
                       lifecycle_state='APPLIED',rights_status='PASS',qualified_entrypoint=[str(Path(sys.executable).absolute()),'-I','-S',str(target/'arexon_bootstrap.py')])
        with (target/'.arexon-receipt.json').open('xb') as stream:stream.write(contracts.canonical(receipt))
        return receipt
    except BaseException:
        # No recursive cleanup: retain the new owned tree and a bounded failure marker.
        try:
            with (target/'.arexon-failed-install.json').open('x') as stream:
                json.dump({'operation':'install','state':'INCOMPLETE','automatic_cleanup':False},stream)
        except OSError:
            pass  # A full/unwritable volume can prevent even the marker; stdout reports failure.
        raise


def validate_uninstall_plan(root, receipt, admission):
    """Narrow C09 plan validation, before any unlink; not a general record validator."""
    import datetime
    import re
    required={'record_type','schema_version','record_id','project_id','revision','created_at',
              'application_version','artifact_digest','runtime_version','runtime_artifact_digest',
              'bootstrap_digest','file_changes','lifecycle_state','rights_status','qualified_entrypoint'}
    if type(receipt) is not dict or set(receipt)!=required:
        raise ValueError('Unknown receipt shape')
    if (receipt['record_type']!='InstallReceipt' or receipt['schema_version']!='1.0' or not any(supported_version(profile, receipt['application_version'], allow_previous=True)
                       for profile in _PAYLOAD_PROFILES)
            or receipt['project_id'] is not None or type(receipt['revision']) is not int or receipt['revision']!=1
            or receipt['lifecycle_state']!='APPLIED' or receipt['rights_status']!='PASS'
            or type(receipt['record_id']) is not str or not re.fullmatch('rcp-[0-9a-f]{32}',receipt['record_id'])):
        raise ValueError('Unknown receipt scope')
    if type(receipt['created_at']) is not str or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z',receipt['created_at']):
        raise ValueError('Invalid receipt time')
    datetime.datetime.strptime(receipt['created_at'],'%Y-%m-%dT%H:%M:%S.%fZ')
    def hash_value(value):
        return type(value) is str and re.fullmatch('sha256:[0-9a-f]{64}',value) is not None
    if any(not hash_value(receipt[k]) for k in ('artifact_digest','runtime_artifact_digest','bootstrap_digest')):
        raise ValueError('Invalid receipt digest')
    if type(receipt['runtime_version']) is not str or not re.fullmatch(r'3\.(12|13|14)\.[0-9]+',receipt['runtime_version']):
        raise ValueError('Unknown receipt runtime')
    entry=receipt['qualified_entrypoint']
    if (type(entry) is not list or len(entry)!=4 or any(type(x) is not str for x in entry)
            or entry[1:3]!=['-I','-S'] or entry[3]!=str(root/'arexon_bootstrap.py') or not Path(entry[0]).is_absolute()):
        raise ValueError('Invalid receipt entrypoint')
    if (type(admission) is not dict or set(admission)!={'format_version','runtime','payload','wheel_digest'}
            or admission['format_version']!='1.0' or admission['wheel_digest']!=receipt['artifact_digest']):
        raise ValueError('Invalid admission')
    payload=admission['payload'];runtime=admission['runtime']
    version = receipt['application_version']
    allowed_file_sets = tuple(files | metadata_files(profile,version=version) for profile,files in _PAYLOAD_PROFILES.items()
                              if supported_version(profile, version, allow_previous=True))
    if (type(payload) is not dict or set(payload) not in allowed_file_sets or any(not hash_value(v) for v in payload.values())
            or type(runtime) is not dict or runtime.get('executable_digest')!=receipt['runtime_artifact_digest']
            or runtime.get('python_version')!=receipt['runtime_version'] or payload['arexon_bootstrap.py']!=receipt['bootstrap_digest']):
        raise ValueError('Receipt/admission disagreement')
    changes=receipt['file_changes']
    expected_files = set(payload)
    if type(changes) is not list or len(changes)!=len(expected_files):
        raise ValueError('Invalid change plan')
    seen=set()
    for change in changes:
        if type(change) is not dict or set(change)!={'relative_path','before_digest','after_digest','ownership','action'}:
            raise ValueError('Invalid change shape')
        name=change['relative_path']
        if (type(name) is not str or name not in expected_files or name in seen or change['before_digest'] is not None
                or change['after_digest']!=payload[name] or change['ownership']!='OWNED_UNCHANGED' or change['action']!='CREATE'):
            raise ValueError('Invalid change scope')
        seen.add(name)
    if seen!=expected_files:raise ValueError('Incomplete change plan')
    return changes


def uninstall(target):
    bootstrap=load_bootstrap();root=Path(target).absolute()
    for path in [root,*root.parents]:
        if bootstrap.is_link(path):raise ValueError('Linked uninstall target')
    for name in ('.arexon-receipt.json','.arexon-admission.json'):
        if bootstrap.is_link(root/name):raise ValueError('Linked control file')
    receipt=bootstrap.read_control(root/'.arexon-receipt.json')
    admission=bootstrap.read_control(root/'.arexon-admission.json')
    changes=validate_uninstall_plan(root,receipt,admission)
    retained=[];removed=[]
    # Validate scope/paths in the whole plan before removing any file.
    for c in changes:
        relative=c['relative_path']
        if not bootstrap.safe_relative(relative):raise ValueError('Unowned receipt path')
        for ancestor in (root/relative).parents:
            if ancestor==root:break
            if ancestor.exists() and bootstrap.is_link(ancestor):raise ValueError('Linked payload ancestor')
    for c in changes:
        path=root/c['relative_path']
        if not path.exists() and not path.is_symlink():continue
        if bootstrap.is_link(path) or not path.is_file() or bootstrap.file_hash(path)!=c['after_digest']:
            retained.append(c['relative_path']);continue
        path.unlink();removed.append(c['relative_path'])
    # Keep control files while drift/unrelated files remain; safe repeat can finish.
    controls={'.arexon-admission.json','.arexon-receipt.json'}
    owned_dirs={parent.as_posix() for name in admission['payload'] for parent in Path(name).parents if parent!=Path('.')}
    actual={x.relative_to(root).as_posix() for x in root.rglob('*')}
    extra=actual-controls-owned_dirs
    if not retained and not extra:
        for name in controls:
            path=root/name
            if bootstrap.is_link(path):raise ValueError('Linked control file')
            path.unlink()
        for name in sorted(owned_dirs,key=lambda x:len(Path(x).parts),reverse=True):
            directory=root/name
            if directory.is_dir():directory.rmdir()
        root.rmdir()
        state='REMOVED'
    else:state='INCOMPLETE'
    return {'operation':'uninstall','state':state,'removed_count':len(removed),'retained_count':len(retained),'unrelated_or_remaining_count':len(extra)}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError('Invalid lifecycle arguments')


def main():
    parser=Parser(description='BP01 owned wheel lifecycle; requires trusted -I -S startup')
    sub=parser.add_subparsers(dest='operation',required=True)
    for action in ('install', 'preflight'):
        command = sub.add_parser(action)
        command.add_argument('--wheel', type=Path, required=True)
        command.add_argument('--target', required=True)
        command.add_argument('--sha256', required=True)
        command.add_argument('--payload-profile', choices=tuple(_PAYLOAD_PROFILES), default='bp04')
        if action == 'install':
            command.add_argument('--verify-startup', action='store_true')
    rem=sub.add_parser('uninstall');rem.add_argument('--target',required=True)
    read_only = False
    try:
        if not (sys.flags.isolated and sys.flags.no_site):raise ValueError('Isolated startup required')
        args=parser.parse_args()
        read_only = args.operation == 'preflight'
        if args.operation == 'uninstall':
            value = uninstall(args.target)
        else:
            operation = preflight if args.operation == 'preflight' else install
            value = operation(args.wheel, args.target, args.sha256, profile=args.payload_profile)
            if not read_only and args.verify_startup:
                try:
                    verify_startup(Path(args.target).absolute(), value['application_version'])
                except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError):
                    value = {'state': 'INCOMPLETE', 'startup': 'NOT_VERIFIED', 'receipt': value}
                else:
                    value = {'state': 'INSTALLED', 'startup': 'VERIFIED', 'receipt': value}
        output(value)
        return 6 if value.get('state')=='INCOMPLETE' else 0
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile,csv.Error,UnicodeError,RecursionError):
        output({'outcome':'DENIED','exit_code':3,'message':'Lifecycle scope, artifact or ownership validation failed; no global action was requested.'})
        return 3
    except KeyboardInterrupt:
        message = ('Read-only preflight cancelled.' if read_only else
                   'Installation may be incomplete; preserve the owned target for inspection.')
        output({'outcome':'CANCELLED','exit_code':130,'message':message})
        return 130
    except Exception:
        message = ('Read-only preflight failed.' if read_only else
                   'Lifecycle operation failed; preserve the owned target for inspection.')
        output({'outcome':'FAILED','exit_code':7,'message':message})
        return 7


if __name__=='__main__':
    raise SystemExit(main())
