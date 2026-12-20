"""Hosted NTFS test of the common C09 entry points, with one synthetic older ID."""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from arexon.state import _windows_backend


def digest(body):
    return 'sha256:' + hashlib.sha256(body).hexdigest()


def earlier_fixture(prepared, destination):
    shutil.copytree(prepared, destination)
    manifest_path = destination/'bundle.json'
    manifest = json.loads(manifest_path.read_bytes())
    version = manifest['version']
    older = version.split('+',1)[0] + '+d' + '1'*16
    old_wheel = destination/manifest['wheel']
    new_wheel = destination/old_wheel.name.replace(version,older)
    with zipfile.ZipFile(old_wheel) as source:
        entries = {name.replace(version,older): source.read(name) for name in source.namelist()
                   if not name.endswith('.dist-info/RECORD')}
    for name in entries:
        if name == 'arexon/__init__.py' or name.endswith('.dist-info/METADATA'):
            entries[name] = entries[name].replace(version.encode(),older.encode())
    record = next(name for name in entries if name.endswith('.dist-info/METADATA')).removesuffix('METADATA')+'RECORD'
    table = io.StringIO(newline='')
    writer = csv.writer(table,lineterminator='\n')
    for name, body in sorted(entries.items()):
        pin = base64.urlsafe_b64encode(hashlib.sha256(body).digest()).rstrip(b'=').decode()
        writer.writerow((name,'sha256='+pin,len(body)))
    writer.writerow((record,'',''))
    with zipfile.ZipFile(new_wheel,'x',compression=zipfile.ZIP_DEFLATED) as output:
        for name, body in entries.items():
            output.writestr(name,body)
        output.writestr(record,table.getvalue())
    old_wheel.unlink()
    manifest.update(version=older,wheel=new_wheel.name,sha256=digest(new_wheel.read_bytes()))
    manifest_path.write_text(json.dumps(manifest),encoding='utf-8')
    return manifest['sha256']


def run(source, state, operation, *, success=True):
    script = source/'adapter/tools/windows_delivery.py'
    result = subprocess.run([sys.executable,'-I','-S','-B',str(script),'--state-dir',str(state),
                             '--bundle',str(source),operation], text=True,capture_output=True,timeout=60)
    if success:
        if result.returncode:
            raise RuntimeError(f'{operation} failed: {result.stdout} {result.stderr}')
        return json.loads(result.stdout)
    assert result.returncode != 0, 'Unexpected success'
    return result


def main():
    archive = Path(sys.argv[1]).resolve(strict=True)
    # Use the same admitted scratch volume as the generated archive. The
    # runner's default TEMP may resolve to a different volume.
    if shutil.disk_usage(archive.parent).free < (30 * 1024**3 + 128 * 1024**2):
        raise SystemExit('NOT_RUN: hosted NTFS target cannot retain the 30 GiB storage floor')
    with tempfile.TemporaryDirectory(prefix='arexon-switch-', dir=archive.parent) as name:
        work = Path(name).resolve(strict=True)
        with zipfile.ZipFile(archive) as source:
            for filename in source.namelist():
                assert not Path(filename).is_absolute() and '..' not in filename.split('/') and '\\' not in filename
            source.extractall(work)
        bundle = work/'AreXoN Lite Windows amd64'
        earlier = work/'earlier'
        original = earlier_fixture(bundle, earlier)
        parent = _windows_backend().directory(work, False)
        try:
            parent.mkdir('private')
        finally:
            parent.close()
        state = work/'private'
        canary = state/'project-notes.txt'
        canary.write_bytes(b'preserve my configuration and notes')
        assert run(earlier,state,'install')['status']=='INSTALLED'
        before=(state/'active.json').read_bytes()
        run(bundle,state,'rollback',success=False)
        assert before==(state/'active.json').read_bytes()
        assert run(bundle,state,'update')['status']=='UPDATED'
        current=run(bundle,state,'inspect')
        assert current['app']['wheel_digest']!=original
        assert run(bundle,state,'rollback')['status']=='ROLLED_BACK'
        assert run(bundle,state,'inspect')['app']['wheel_digest']==original
        assert run(bundle,state,'uninstall')['status']=='REMOVED'
        assert canary.read_bytes()==b'preserve my configuration and notes'
        assert not (state/'active.json').exists()
    print('PASS: native NTFS install, guarded update, rollback and owned removal preserved user data')


if __name__ == '__main__':
    main()
