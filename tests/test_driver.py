import os
import sys
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / 'meowc.py'
BACKEND = any(shutil.which(name) for name in ('clang++','g++','cl','c++'))


class Driver(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root / "猫 cat.meow"
        self.src.write_text("小猫整数 main() 喵 返回 0 嗷 呜", encoding="utf-8")
        self.out = self.root / "out" / ("cat.exe" if os.name == "nt" else "cat")

    def invoke(self, *args):
        return subprocess.run([sys.executable, str(CLI), str(self.src), *map(str,args)],
                              capture_output=True, encoding='utf-8', errors='replace')

    def test_source_collision(self):
        before = self.src.read_bytes()
        for option in ("--emit-cpp", "-o"):
            self.assertEqual(self.invoke(option,self.src).returncode, 2)
            self.assertEqual(self.src.read_bytes(), before)

    def test_missing_tool(self):
        self.assertEqual(self.invoke("--verify","--compiler","missing-meow-compiler").returncode, 3)

    @unittest.skipUnless(BACKEND, "C++ unavailable")
    def test_verify_with_local_header(self):
        (self.root / 'local.h').write_text('#define VALUE 0')
        self.src.write_text('#include "local.h"\n小猫整数 main() 喵 返回 0 嗷 呜', encoding='utf-8')
        proc = self.invoke("--verify")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(list(self.root.iterdir())), 2)

    @unittest.skipUnless(BACKEND, "C++ unavailable")
    def test_bad_backend_preserves_previous_outputs(self):
        self.src.write_text("小猫整数 main() 喵 返回 missingFn() 嗷 呜",encoding="utf-8")
        self.out.parent.mkdir()
        self.out.write_bytes(b'old')
        cpp = self.src.with_suffix(".meow.generated.cpp")
        cpp.write_bytes(b'notes')
        self.assertEqual(self.invoke("--check").returncode, 0)
        for args in [("--verify",), ("-o",self.out), ("--keep-cpp","-o",self.out)]:
            self.assertNotEqual(self.invoke(*args).returncode, 0)
        self.assertEqual(self.out.read_bytes(), b'old')
        self.assertEqual(cpp.read_bytes(), b'notes')

    @unittest.skipUnless(BACKEND, "C++ unavailable")
    def test_keep(self):
        result = self.invoke("-o",self.out,"--keep-cpp")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.src.with_suffix(".meow.generated.cpp").is_file())
        self.assertEqual(subprocess.run([str(self.out)]).returncode, 0)

    @unittest.skipUnless(os.name == 'nt' and BACKEND, 'Windows compiler required')
    def test_static_windows(self):
        proc = self.invoke('--static', '-o', self.out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        env = dict(os.environ, PATH=os.environ['SystemRoot'] + r'\System32')
        self.assertEqual(subprocess.run([str(self.out)], env=env).returncode, 0)


class CompilerSelection(unittest.TestCase):
    def test_developer_shell_preference(self):
        from unittest.mock import patch
        import meowc
        with patch.object(meowc.os, "name", "nt"), patch.dict(os.environ, {"VSCMD_VER":"18"}), patch.object(shutil, "which", side_effect=lambda name: name):
            self.assertEqual(meowc.find_compiler(None), ["cl"])
            self.assertEqual(meowc.find_compiler("clang++"), ["clang++"])
