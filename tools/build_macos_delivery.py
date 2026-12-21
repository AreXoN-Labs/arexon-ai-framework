#!/usr/bin/env python3
"""Assemble an unsigned platform-specific Lite ZIP from one reviewed revision."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import lifecycle
import macos_delivery as delivery
import macos_release


def build(artifact, python_package, destination, architecture="arm64", platform_name="macos"):
    targets = {"macos": {"arm64", "x86_64"}, "linux": {"x86_64", "aarch64"},
               "windows": {"amd64"}}
    if architecture not in targets.get(platform_name, ()) or python_package and platform_name != "macos":
        raise ValueError("Unsupported delivery archive target")
    target = f"{platform_name}-{architecture}"
    build_record = delivery.document(artifact)
    wheel = Path(build_record['wheel']).absolute()
    source = build_record['source_revision']
    pin = build_record['sha256']
    head = subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
    if source != head or build_record['payload_profile'] != 'daily-local':
        raise ValueError('Build provenance must pin the current exact daily-local source revision')
    data = lifecycle.read_wheel(wheel, pin, profile='daily-local')
    version = lifecycle.wheel_version(data, 'daily-local')
    if version != build_record['version']:
        raise ValueError('Build record version differs from wheel')
    delivery.storage(destination.absolute().parent)
    if python_package is not None:
        macos_release.verify_runtime(python_package)
    adapters = lifecycle.DAILY_ADAPTER_FILES + delivery.EXTRA_COMPONENTS
    if platform_name == 'windows':
        adapters += lifecycle.WINDOWS_CANDIDATE_FILES
    manifest = dict(format=1,wheel=wheel.name,sha256=pin,source=head,version=version,
                    adapter=lifecycle.adapter_inventory(ROOT, adapters), target=target)
    sources = {}
    intake = {"macos": "tools/macos_install.command", "linux": "tools/linux_install.sh",
              "windows": "tools/windows_install.ps1"}[platform_name]
    extras = (intake, 'docs/user-guide/macos-lite-delivery.md', 'docs/legal/macos-lite-delivery-notices.md')
    if platform_name != 'macos':
        extras += ('docs/user-guide/portable-lite-delivery.md',)
    if platform_name == 'windows':
        extras += ('tools/windows_qualification.ps1','docs/user-guide/physical-windows-qualification.md')
    for path in (*adapters, *extras):
        raw = delivery.read(ROOT/path, 1024*1024)
        committed = subprocess.check_output(['git','-C',str(ROOT),'show',f'{head}:{path}'])
        if raw != committed:
            raise ValueError(f'Delivery input differs from reviewed source: {path}')
        sources[path] = raw
    for name in adapters:
        if delivery.digest(sources[name]) != manifest['adapter'][name]:
            raise ValueError(f'Adapter changed during assembly: {name}')
    wheel_body = delivery.read(wheel, 8_388_608)
    if delivery.digest(wheel_body) != pin:
        raise ValueError('Wheel changed after lifecycle verification')
    content = {'adapter/'+path: sources[path] for path in adapters}
    content.update({
        'INSTALL.md': sources['docs/user-guide/macos-lite-delivery.md'],
        'LICENSE': sources['LICENSE'],
        'THIRD-PARTY-NOTICES.md': sources['docs/legal/macos-lite-delivery-notices.md'],
        wheel.name: wheel_body,
        'bundle.json': delivery.encoded(manifest),
    })
    if platform_name == 'macos':
        for action in ('INSTALL', 'UPDATE', 'UNINSTALL', 'ROLLBACK'):
            content[action+'.command'] = sources[intake].replace(b'@TARGET_ARCH@', architecture.encode())
    elif platform_name == 'linux':
        content['setup.sh'] = sources[intake].replace(b'@TARGET_ARCH@', architecture.encode())
    else:
        content['Setup.ps1'] = sources[intake]
        content['Collect-Qualification.ps1'] = sources['tools/windows_qualification.ps1']
        content['PHYSICAL-TEST.md'] = sources['docs/user-guide/physical-windows-qualification.md']
    if platform_name != 'macos':
        content['INSTALL.md'] = sources['docs/user-guide/portable-lite-delivery.md']
    if python_package is not None:
        package = delivery.read(python_package, 100_000_000)
        if hashlib.sha256(package).hexdigest() != macos_release.RUNTIME_SHA256:
            raise ValueError('Python package changed after vendor verification')
        content[delivery.PACKAGE] = package
    content['SHA256SUMS'] = ''.join(
        f'{hashlib.sha256(body).hexdigest()}  {name}\n' for name, body in sorted(content.items())
    ).encode()
    name = {'macos':'macOS', 'linux':'Linux', 'windows':'Windows'}[platform_name]
    package_root = f'AreXoN Lite {name} {architecture}/'
    with zipfile.ZipFile(destination, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, body in sorted(content.items()):
            entry = zipfile.ZipInfo(package_root+name)
            entry.create_system = 3
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = (0o100755 if name.endswith(('.command','.sh')) else 0o100644) << 16
            archive.writestr(entry,body)
    _, checksum = macos_release._bounded(destination, 128*1024**2, digest=True)
    return dict(status='UNSIGNED_DELIVERY',version=version,source_revision=head,target=target,
                wheel_sha256=pin,archive_sha256='sha256:'+checksum,
                archive_bytes=destination.stat().st_size,components=len(content))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact',type=Path,required=True)
    parser.add_argument('--python-package',type=Path,help='Include the vendor package in a private rehearsal archive')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--platform',choices=('macos','linux','windows'),default='macos')
    parser.add_argument('--architecture',choices=('arm64','x86_64','aarch64','amd64'),default='arm64')
    args=parser.parse_args()
    try:
        result=build(args.artifact,args.python_package,args.output,args.architecture,args.platform)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as error:
        parser.exit(2,f'MacOS delivery: {error}\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
