"""Select an admitted release's runtime without changing the registered MCP command."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


def _private_directory(path):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("Unsafe runtime control directory")


def _control(path):
    _private_directory(path.parent)
    if path.resolve(strict=True) != path:
        raise ValueError("Unsafe linked runtime control")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1 or info.st_size > 131072):
            raise ValueError("Unsafe runtime control")
        raw = stream.read(131073)
        if len(raw) != info.st_size or os.fstat(stream.fileno()).st_mtime_ns != info.st_mtime_ns:
            raise ValueError("Runtime control changed")
    result = json.loads(raw)
    if type(result) is not dict:
        raise ValueError("Invalid runtime control")
    return result


def _verified_program(path, expected, *, private):
    if (not path.is_absolute() or path.resolve(strict=True) != path
            or not isinstance(expected, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", expected)):
        raise ValueError("Unsafe linked or unpinned runtime executable")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or not info.st_mode & stat.S_IXUSR
                or info.st_size > 64 * 1024**2 or info.st_nlink != 1
                or (private and (info.st_uid != os.getuid() or info.st_mode & 0o022))):
            raise ValueError("Unsafe runtime executable")
        if "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Runtime executable digest differs")
    if not os.path.samestat(info, path.lstat()):
        raise ValueError("Runtime executable changed")
    return str(path)


def executable(app):
    """Use one release snapshot. Legacy receipts keep the invoking interpreter."""
    data = _control(app.parent / "delivery.json")
    admission = _control(app / ".arexon-admission.json").get("runtime")
    if type(admission) is not dict:
        raise ValueError("Invalid application runtime admission")
    if "runtime" not in data:
        if admission.get("executable") != str(Path(sys.executable).resolve(strict=True)):
            raise ValueError("Missing versioned runtime binding for the application admission")
        return sys.executable
    spec = data["runtime"]
    program = prepared_executable(app, spec)
    runtime = Path(program).parent.parent
    if (admission.get("executable") != program
            or admission.get("base_prefix") != str(runtime)
            or admission.get("executable_digest") != spec["executable_digest"]
            or "fingerprint" in spec and fingerprint_pin(admission) != spec["fingerprint"]):
        raise ValueError("Runtime binding differs from the application admission")
    return program


def prepared_executable(app, spec):
    if (type(spec) is not dict or set(spec) not in ({"id", "executable_digest"}, {"id", "executable_digest", "fingerprint"})
            or not isinstance(spec["id"], str) or not re.fullmatch(r"[0-9a-f]{64}", spec["id"])):
        raise ValueError("Invalid versioned runtime binding")
    home = app.parent.parent.parent
    runtimes = home / "runtimes"
    runtime = runtimes / spec["id"]
    for directory in (home, runtimes, runtime, runtime / "bin"):
        _private_directory(directory)
    transport_command(home, required=True)
    return _verified_program(runtime / "bin/python3.14", spec["executable_digest"], private=True)


def transport_command(home, *, required=False):
    """Keep the original registered executable for stable project transports."""
    path = home / "runtime-anchor.json"
    try:
        witness = _control(path)
    except FileNotFoundError:
        if required or os.path.lexists(path):
            raise ValueError("Missing or unavailable stable transport anchor") from None
        return str(Path(sys.executable).absolute())
    if (set(witness) != {"command", "executable_digest"} or type(witness["command"]) is not str):
        raise ValueError("Invalid stable transport runtime binding")
    _verified_program(Path(witness["command"]), witness["executable_digest"], private=False)
    return witness["command"]


def fingerprint_pin(fingerprint):
    return 'sha256:'+hashlib.sha256(json.dumps(fingerprint, sort_keys=True, separators=(',', ':'),
                                               allow_nan=False).encode()).hexdigest()


def _worker(args):
    """Private subprocess entry for the delivery operator, with no switch authority."""
    import importlib.util
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("Use admitted isolated startup")
    path = Path(__file__).with_name("update_candidate.py")
    spec = importlib.util.spec_from_file_location('release_update_worker', path)
    updater = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = updater
    spec.loader.exec_module(updater)
    lifecycle, bootstrap = updater._helpers()
    if args == ['fingerprint']:
        print(json.dumps({'fingerprint':fingerprint_pin(bootstrap.fingerprint())}, sort_keys=True))
        return
    op, target, profile, *inputs = args
    app = Path(target)
    if op == 'install' and len(inputs) in (2,3):
        wheel, pin = inputs[:2]
        if len(inputs) == 3 and fingerprint_pin(bootstrap.fingerprint()) != inputs[2]:
            raise ValueError('Runtime fingerprint changed before install')
        result = lifecycle.install(Path(wheel), app, pin, profile=profile)
    elif op == 'verify' and not inputs:
        result = updater._admit(app, lifecycle, bootstrap, profile=profile or None)
        receipt = updater._read(app/'.arexon-receipt.json', 1048576)
        observed = bootstrap.strict_json(receipt)['application_version']
        lifecycle.verify_startup(app, observed)
    else:
        raise ValueError("Unknown runtime worker operation")
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    _worker(sys.argv[1:])
