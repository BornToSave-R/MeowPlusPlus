import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class EditorPackage(unittest.TestCase):
    def test_vsix_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            import shutil
            shutil.copytree(ROOT / "editors", root / "editors")
            for name in ("tools/run_meow.py","tools/build_vsix.py","meowc.py","TOKENS.json","LICENSE"):
                dest = root / name
                dest.parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / name, dest)
            subprocess.run([sys.executable, root / "tools/build_vsix.py"],check=True,stdout=subprocess.PIPE)
            with zipfile.ZipFile(next((root/"dist").glob("*.vsix"))) as archive:
                ElementTree.fromstring(archive.read("extension.vsixmanifest"))
                ElementTree.fromstring(archive.read("[Content_Types].xml"))
                for name in ("package.json","grammar.json","language.json","TOKENS.json"):
                    json.loads(archive.read("extension/"+name))
                meta = json.loads(archive.read("extension/package.json"))
                self.assertTrue(archive.read("extension/"+meta["icon"]).startswith(b"\x89PNG"))
                for icon in meta["contributes"]["languages"][0]["icon"].values():
                    ElementTree.fromstring(archive.read("extension/"+icon.removeprefix("./")))
                archive.extractall(root)
            for name,expected in [("count",None),("broken_missing_semicolon","E1007")]:
                output = subprocess.check_output(
                    [sys.executable,"-E","-s",root/"extension/check.py"],
                    input=(ROOT/"examples"/(name+".meow")).read_bytes(),cwd=root)
                value=json.loads(output)
                self.assertEqual(value[0] if value else None, expected)
