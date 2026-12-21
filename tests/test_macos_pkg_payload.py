"""Regression for private staging metadata entering a public Mac payload."""

import gzip
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as XML

from tools import build_macos_pkg, check_delivery_privacy


@unittest.skipUnless(sys.platform == 'darwin', 'requires native macOS package tools')
class MacPayloadTests(unittest.TestCase):
    def test_preserves_files_and_modes_without_staging_metadata(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            source, component = root/'source', root/'component'
            source.mkdir(mode=0o755)
            source.chmod(0o755)
            component.mkdir()
            command = source/'INSTALL.command'
            command.write_bytes(b'#!/bin/sh\nexit 0\n')
            command.chmod(0o755)
            subprocess.run(['/usr/bin/xattr','-w','com.example.build-id','synthetic',str(command)],
                           check=True)
            info = XML.fromstring('<pkg-info><payload numberOfFiles="9" /></pkg-info>')
            (component/'Bom').touch()
            build_macos_pkg.build_payload(component,source,{'.','INSTALL.command'},info)
            self.assertEqual(info.find('payload').get('numberOfFiles'),'2')
            self.assertEqual(check_delivery_privacy.pkg_payload_issues(component/'Payload',set()),set())
            listing = subprocess.check_output(['/usr/bin/lsbom',str(component/'Bom')],text=True)
            self.assertIn('./INSTALL.command\t100755\t0/0',listing)
            data = BytesIO(gzip.decompress((component/'Payload').read_bytes()))
            inventory = {}
            while header := data.read(76):
                name = data.read(int(header[59:65],8))[:-1]
                if name == b'TRAILER!!!':
                    break
                inventory[name] = tuple(int(header[i:j],8) for i,j in ((18,24),(24,30),(30,36)))
                data.read(int(header[65:76],8))
            self.assertEqual(inventory,{b'.': (0o40755,0,0),b'./INSTALL.command': (0o100755,0,0)})
            archived = subprocess.check_output(
                ['/usr/bin/tar','-xOf',str(component/'Payload'),'./INSTALL.command'],
                stderr=subprocess.PIPE)
            self.assertEqual(archived,command.read_bytes())
            self.assertEqual(subprocess.check_output(
                ['/usr/bin/xattr','-p','com.example.build-id',str(command)]).strip(),b'synthetic')


if __name__ == '__main__':
    unittest.main()
