import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [PYTHON, str(ROOT / "meowc.py"), *map(str, args)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
        )

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("1.0.0-rc.2", result.stdout)

    def test_check_example(self):
        result = self.run_cli("examples/loops.meow", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("检查通过", result.stdout)


    def test_utf8_bom_source_is_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "bom.meow"
            source.write_text("小猫整数 main() 喵 返回 0 嗷 呜\n", encoding="utf-8-sig")
            result = self.run_cli(source, "--check")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("检查通过", result.stdout)

    def test_emit_cpp(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "loops.cpp"
            result = self.run_cli("examples/loops.meow", "--emit-cpp", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            generated = output.read_text(encoding="utf-8")
            self.assertIn("for (int i = 0 ; i < 5 ; i ++)", generated)
            self.assertIn("总和 += i ;", generated)


if __name__ == "__main__":
    unittest.main()
