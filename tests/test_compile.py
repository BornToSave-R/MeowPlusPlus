import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def available_compiler():
    for name in ("clang++", "g++", "c++", "cl"):
        found = shutil.which(name)
        if found:
            return found
    return None


@unittest.skipUnless(available_compiler(), "没有可用的 C++ 编译器，跳过真实编译测试")
class CompileIntegrationTests(unittest.TestCase):
    def test_namespace_templates_and_numeric_literals_compile_and_run(self):
        source = '''小猫命名空间喵 n 喵
    小猫整数 base 变成 7 嗷
呜
小猫编译期常量 小猫整数 answer 变成 42 嗷
小猫整数 main() 喵
    小猫向量<小猫向量<小猫整数>> values 嗷
    小猫字典<小猫字符串, 小猫整数> counts 嗷
    小猫不可变 小猫整数 fixed 变成 3 嗷
    小猫静止 小猫整数 count 变成 0 嗷
    返回 n 猫猫的 base 加 answer 加 fixed 加 count 嗷
呜
'''
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "integration.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("integration.exe" if os.name == "nt" else "integration")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 52, ran.stdout + ran.stderr)


    def test_named_and_anonymous_namespace_members_compile_and_run(self):
        source = """小猫命名空间喵 n 喵
    小猫整数 value 变成 1 嗷
    小猫整数 add(小猫整数 x) 喵
        返回 x 加 value 嗷
    呜
呜
小猫命名空间喵 喵
    小猫整数 hidden 变成 2 嗷
呜
小猫整数 main() 喵
    n::value 变成 5 嗷
    n 猫猫的 value 加变成 1 嗷
    返回 n::add(hidden) 嗷
呜
"""
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "namespaces.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("namespaces.exe" if os.name == "nt" else "namespaces")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 8, ran.stdout + ran.stderr)

    def test_preprocessor_include_and_stream_output_compile_and_run(self):
        source = """#include <iostream>
小猫整数 main() 喵
    小猫整数 x 变成 7 嗷
    小猫输出 吐出 x 吐出 小猫换行 嗷
    返回 0 嗷
呜
"""
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "preprocessor.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("preprocessor.exe" if os.name == "nt" else "preprocessor")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
            self.assertEqual(ran.stdout.strip(), "7")


    def test_chinese_lexical_operators_and_scope_word_compile_and_run(self):
        source = """小猫命名空间喵 n 喵
    小猫整数 value 变成 7 嗷
呜
小猫整数 main() 喵
    小猫整数 x 变成 10 嗷
    如果 (x 大或等喵 10 并且 x 大于喵 5 或者 非 猫猫是) 喵
        返回 n 猫的 value 嗷
    呜
    返回 99 嗷
呜
"""
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "lexical.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("lexical.exe" if os.name == "nt" else "lexical")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 7, ran.stdout + ran.stderr)

    def test_functions_example_compiles_and_runs(self):
        meow = ROOT / "examples" / "functions.meow"
        with tempfile.TemporaryDirectory() as temp:
            binary = Path(temp) / ("functions-example.exe" if os.name == "nt" else "functions-example")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
            self.assertIn("8 >> 1 + 3 = 7", ran.stdout)

    def test_macro_continuation_and_macro_punctuation_are_opaque(self):
        source = r"""#define VALUE (2 + \
    3)
#define UNUSED { ; }
小猫整数 main() 喵
    返回 VALUE 嗷
呜
"""
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "macro.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("macro.exe" if os.name == "nt" else "macro")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 5, ran.stdout + ran.stderr)

    def test_function_signatures_and_shift_operator_compile_and_run(self):
        source = """小猫整数 add(小猫整数 a, 小猫整数 b) 喵
    返回 a 加 b 嗷
呜
小猫整数 main() 喵
    返回 add(8 吃进 1, 3) 嗷
呜
"""
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            meow = temp / "functions.meow"
            meow.write_text(source, encoding="utf-8")
            binary = temp / ("functions.exe" if os.name == "nt" else "functions")
            compiled = subprocess.run(
                [sys.executable, str(ROOT / "meowc.py"), str(meow), "-o", str(binary)],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(compiled.returncode, 0, compiled.stdout + compiled.stderr)
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 7, ran.stdout + ran.stderr)

if __name__ == "__main__":
    unittest.main()
