"""C09 trusted absolute entrypoint. No project, site, plugin or provider discovery."""
import sys
sys.dont_write_bytecode = True

def emit_startup(text, code):
    """Builtin-only output, including denial before filesystem-resolved imports."""
    try:
        sys.stdout.write(text)
        sys.stdout.flush()
    except (BrokenPipeError, OSError):
        try:
            sys.stdout.close()
        except OSError:
            pass
        return 7
    return code


# Reject missing isolation before importing anything discoverable on a filesystem.
if __name__ == '__main__' and not (sys.flags.isolated and sys.flags.no_site):
    import time  # CPython built-in, not resolved from the working directory.
    now = time.time_ns()
    stamp = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now // 1000000000)) + f'.{now // 1000 % 1000000:06d}Z'
    if '--format' in sys.argv and any(x in ('json','jsonl') for x in sys.argv):
        text = ('{"record_type":"OperationEnvelope","schema_version":"2.0","record_id":"op-'
                         + f'{now:032x}' + '","project_id":null,"revision":1,"created_at":"' + stamp +
                         '","operation":"bootstrap.admit","outcome":"DENIED","check_status":"BLOCKED",'
                         '"scope":"Isolated startup required","exit_code":3,"record_refs":[],"diagnostics":[],"page":null,'
                         '"data_digest":null,"records":[],"next_cursor":null,"runtime_observation":null}\n')
    else:
        text = 'Startup denied: invoke the admitted interpreter with -I -S.\n'
    raise SystemExit(emit_startup(text, 3))

import hashlib
import json
import os
from pathlib import Path
import platform
import sys

PATCH_FLOORS = {(3, 12): 16, (3, 13): 18, (3, 14): 11}


def file_hash(path):
    result = hashlib.sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return 'sha256:' + result.hexdigest()


def supported_runtime():
    version = sys.version_info
    return (sys.implementation.name == 'cpython' and version.releaselevel == 'final'
            and version[:2] in PATCH_FLOORS and version.micro >= PATCH_FLOORS[version[:2]])


def fingerprint():
    """Hash the interpreter and admitted stdlib search trees, including loadable bytecode and excluding inactive site packages.

    This runs only under isolated/no-site startup. The external operator must first
    trust this interpreter, its loader and the installer; Python cannot self-attest
    a compromised OS/runtime. No project/global configuration is discovered.
    """
    if not (sys.flags.isolated and sys.flags.no_site and supported_runtime()) or sys.flags.optimize or sys.flags.debug or sys._xoptions or sys.warnoptions:
        raise ValueError('Unqualified interpreter startup')
    base = Path(sys.base_prefix).resolve(strict=True)
    roots = []
    files = {}
    directories_seen = set()
    for item in sys.path:
        path = Path(item)
        if not item or not path.is_absolute() or any(p in ('site-packages','dist-packages') for p in path.parts):
            raise ValueError('Unqualified import root')
        resolved = path.resolve()
        if not resolved.is_relative_to(base):
            raise ValueError('Import root escapes admitted runtime')
        roots.append({'path': str(resolved), 'exists': path.exists()})
        if path.is_file():
            files[str(resolved)] = file_hash(path)
        elif path.is_dir():
            for parent, directories, names in os.walk(path, followlinks=False):
                directories[:] = sorted(n for n in directories if n not in ('site-packages','dist-packages'))
                for name in directories:
                    directory = Path(parent)/name
                    if directory.is_symlink() or bool(getattr(directory.lstat(),'st_file_attributes',0) & 0x400):
                        raise ValueError('Redirected runtime directory')
                    directories_seen.add(str(directory))
                for name in sorted(names):
                    source = Path(parent)/name
                    if source.suffix.lower() not in ('.py','.pyc','.so','.pyd','.dll','.zip'):
                        continue
                    if source.is_symlink() or not source.is_file():
                        raise ValueError('Non-regular runtime inventory entry')
                    files[str(source.resolve())] = file_hash(source)
    native = list(base.glob('*.dll')) + list((base/'lib').glob('*.so*')) + list((base/'lib').glob('*.dylib'))
    if (base/'Python').is_file():native.append(base/'Python')
    for path in native:
        resolved=path.resolve(strict=True)
        if not resolved.is_relative_to(base) or not path.is_file():
            raise ValueError('Native runtime library escapes admitted prefix')
        files[str(path)+' -> '+str(resolved)] = file_hash(path)
    executable_path=Path(sys.executable).absolute()
    venv_config=[]
    for config in (executable_path.parent/'pyvenv.cfg',executable_path.parent.parent/'pyvenv.cfg'):
        if config.is_symlink() or config.exists() and bool(getattr(config.lstat(),'st_file_attributes',0) & 0x400):
            raise ValueError('Redirected runtime configuration')
        if config.exists() and not config.is_file():raise ValueError('Non-regular runtime configuration')
        venv_config.append({'path':str(config),'digest':file_hash(config) if config.is_file() else None})
    interpreter = Path(sys.executable).resolve(strict=True)
    raw = json.dumps({'files':sorted(files.items()),'directories':sorted(directories_seen)}, ensure_ascii=True, separators=(',', ':')).encode()
    return {'python_version': platform.python_version(), 'implementation': sys.implementation.name,
            'os': platform.system(), 'architecture': platform.machine(), 'executable': str(interpreter),
            'executable_digest': file_hash(interpreter), 'base_prefix': str(base), 'search_roots': roots,
            'stdlib_digest': 'sha256:' + hashlib.sha256(raw).hexdigest(), 'stdlib_file_count': len(files),
            'isolated': bool(sys.flags.isolated), 'no_site': bool(sys.flags.no_site), 'venv_config':venv_config}



def read_control(path):
    if is_link(path) or not path.is_file() or path.stat().st_size>1048576:
        raise ValueError('Invalid control file')
    with path.open('rb') as stream:
        return strict_json(stream.read(1048577))


def strict_json(raw):
    if len(raw) > 1048576 or raw.startswith(b'\xef\xbb\xbf'):
        raise ValueError('Invalid admission frame')
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError('Duplicate key')
            value[key] = item
        return value
    def number(_):
        raise ValueError('Non-integer admission number')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_float=number, parse_constant=number)


def safe_relative(value):
    return (isinstance(value, str) and value and '\\' not in value and ':' not in value
            and all(part not in ('', '.', '..') for part in value.split('/')) and not value.startswith('/'))


def is_link(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, 'st_file_attributes', 0) & 0x400)


class RuntimeDriftError(ValueError):
    def __init__(self, fields):
        self.fields=fields  # Names from our fixed runtime record, never input values.


def admitted_load(root):
    import importlib.util
    import importlib.machinery
    if not (sys.flags.isolated and sys.flags.no_site):
        raise ValueError('Use isolated no-site startup')
    expected_importers = [importlib.machinery.BuiltinImporter, importlib.machinery.FrozenImporter, importlib.machinery.PathFinder]
    if sys.meta_path != expected_importers:
        raise ValueError('Unknown importer')
    if any(key.startswith(('DYLD_', 'LD_')) for key in os.environ):
        raise ValueError('Unknown loader environment')
    admission_file = root/'.arexon-admission.json'
    if is_link(admission_file) or is_link(root):
        raise ValueError('Linked installation')
    admission = read_control(admission_file)
    if set(admission) != {'format_version','runtime','payload','wheel_digest'} or admission['format_version'] != '1.0':
        raise ValueError('Unknown admission format')
    current=fingerprint()
    if json.dumps(current,sort_keys=True,separators=(',',':'),allow_nan=False) != json.dumps(admission['runtime'],sort_keys=True,separators=(',',':'),allow_nan=False):
        fields=tuple(k for k in current if type(admission['runtime']) is not dict or admission['runtime'].get(k)!=current[k])
        raise RuntimeDriftError(fields)
    payload = admission['payload']
    if not isinstance(payload, dict) or not payload or len(payload) > 128:
        raise ValueError('Invalid payload')
    actual = set()
    for parent, directories, names in os.walk(root, followlinks=False):
        for name in directories + names:
            path = Path(parent)/name
            if is_link(path) or not (path.is_file() or path.is_dir()):
                raise ValueError('Linked or non-regular installation entry')
        for name in names:
            relative = (Path(parent)/name).relative_to(root).as_posix()
            actual.add(relative)
    if actual != set(payload) | {'.arexon-admission.json','.arexon-receipt.json'}:
        raise ValueError('Unexpected installation content')
    for relative, expected in payload.items():
        if not safe_relative(relative) or (root/relative).stat().st_size>1048576 or file_hash(root/relative) != expected:
            raise ValueError('Package changed')
    spec = importlib.util.spec_from_file_location('arexon', root/'arexon/__init__.py', submodule_search_locations=[str(root/'arexon')])
    module = importlib.util.module_from_spec(spec)
    sys.modules['arexon'] = module
    spec.loader.exec_module(module)
    from arexon.cli import main
    return main


def startup_error(outcome='DENIED', category='startup.validation', fields=()):
    """Produce a bounded contract without importing an unadmitted application."""
    import datetime
    import uuid
    value = {'record_type':'OperationEnvelope','schema_version':'2.0','record_id':'op-'+uuid.uuid4().hex,
             'project_id':None,'revision':1,'created_at':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
             'operation':'bootstrap.admit','outcome':outcome,'check_status':'BLOCKED','scope':'Owned installation startup only',
             'exit_code':3 if outcome=='DENIED' else 130,'record_refs':[],
             'diagnostics':[{'code':outcome,'scope':category,'message':'Startup was cancelled.' if outcome=='CANCELLED' else 'An unchanged admitted isolated installation is required.' + (' Changed runtime fields: '+','.join(fields) if fields else ''),
                             'remedy':'Retry only the intended operation.' if outcome=='CANCELLED' else 'Use the reviewed installer and its exact -I -S entrypoint.','status':'BLOCKED'}],
             'page':None,'data_digest':None,'records':[],'next_cursor':None,'runtime_observation':None}
    data = {k:value[k] for k in ('records','page','next_cursor','runtime_observation')}
    value['data_digest'] = 'sha256:'+hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if '--format' in sys.argv and any(x in ('json','jsonl') for x in sys.argv):
        text=json.dumps(value,separators=(',',':'))+'\n'
    else:
        text='Startup denied: use the admitted isolated BP01 installation.\n'
    return emit_startup(text,value['exit_code'])


def bootstrap():
    try:
        main = admitted_load(Path(__file__).absolute().parent)
    except KeyboardInterrupt:
        return startup_error('CANCELLED')
    except RuntimeDriftError as error:
        return startup_error(category='startup.runtime',fields=error.fields)
    except (OSError,ValueError,TypeError,KeyError,ImportError,RuntimeError,RecursionError) as error:
        known={'Use isolated no-site startup':'startup.flags','Unknown importer':'startup.importers',
               'Unknown loader environment':'startup.loader','Package changed':'startup.payload',
               'Unexpected installation content':'startup.payload','Unknown admission format':'startup.admission'}
        category='startup.io' if isinstance(error,OSError) else known.get(str(error),'startup.validation') if type(error) is ValueError else 'startup.validation'
        return startup_error(category=category)
    return main()


if __name__ == '__main__':
    raise SystemExit(bootstrap())
