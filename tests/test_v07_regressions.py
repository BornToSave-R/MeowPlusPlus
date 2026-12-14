import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from meowc import MeowFailure, parse

ROOT = Path(__file__).resolve().parents[1]

PROGRAM = """小猫命名空间喵 n 喵
    使用 Count 变成 小猫整数 嗷
呜
声明猫猫类喵 Secret 喵
    小猫整数 value 变成 42 嗷
    猫猫好友 小猫整数 reveal(Secret s) 嗷
公开声明喵:
    猫猫虚拟 n 猫猫的 Count number(n 猫猫的 Count value) 喵 返回 value 嗷 呜
呜 嗷
小猫整数 reveal(Secret s) 喵 返回 s 猫爪 value 嗷 呜
小猫整数 branch(小猫整数 n) 喵
    猫猫分支 (n) 喵
        遇到 1 小于 2: 遇到 2:
            试试看喵 喵
                试试看喵 喵 炸毛喵 7 嗷 呜
                被抓住喵 (小猫整数 e) 喵 炸毛喵 嗷 呜
            呜 被抓住喵 (小猫浮点数 e) 喵 返回 3 嗷 呜
               被抓住喵 (小猫整数 e) 喵 返回 e 嗷 呜
        遇到 猫猫是 ? 4 : 5: 返回 4 嗷
        其他情况: 返回 0 嗷
    呜
呜
小猫整数 main() 喵
    Secret s 嗷
    返回 reveal(s) 加 branch(2) 加 branch(4) 加 s 猫爪 number(1) 嗷
呜
"""


def nodes(root):
    yield root
    for child in root.children:
        yield from nodes(child)


class V07RegressionTests(unittest.TestCase):
    def test_ast_boundaries_and_qualified_member_return(self):
        all_nodes = list(nodes(parse(PROGRAM)))
        self.assertEqual(sum(n.kind == "Throw" for n in all_nodes), 2)
        self.assertEqual(sum(n.kind == "Case" for n in all_nodes), 3)
        self.assertEqual(sum(n.kind == "Default" for n in all_nodes), 1)
        self.assertEqual(sum(n.kind == "AccessLabel" for n in all_nodes), 1)
        self.assertEqual(sum(n.kind == "Friend" for n in all_nodes), 1)
        method = next(n for n in all_nodes if n.kind == "Construct"
                      and any(t.value == "number" for t in n.tokens))
        self.assertEqual([t.translated for t in method.tokens[:4]],
                         ["virtual", "n", "::", "Count"])

    def test_virtual_void(self):
        parse("""声明猫猫类喵 A 喵
公开声明喵:
    猫猫虚拟 小猫空 f() 喵 返回 嗷 呜
呜 嗷
""")

    def test_virtual_member_real_type_mismatch_still_fails(self):
        with self.assertRaises(MeowFailure) as caught:
            parse("""声明猫猫类喵 A 喵
公开声明喵:
    猫猫虚拟 小猫整数 f() 喵 返回 "not an int" 嗷 呜
呜 嗷
""")
        self.assertEqual(caught.exception.diagnostic.code, "E2005")

    def test_missing_delimiters_still_fail(self):
        for stmt, code in [
            ("炸毛喵 1", "E1007"),
            ("猫猫好友 小猫整数 f()", "E1007"),
            ("遇到 1 返回 0 嗷", "E1007"),
            ("其他情况 返回 0 嗷", "E1007"),
            ("遇到 : 返回 0 嗷", "E1001"),
            ("炸毛喵 1 2 嗷", "E1001"),
            ("炸毛喵 加 嗷", "E1001"),
            ("炸毛喵 () 嗷", "E1001"),
            ("猫猫好友 嗷", "E1001"),
        ]:
            with self.subTest(stmt=stmt), self.assertRaises(MeowFailure) as caught:
                parse(f"小猫整数 main() 喵 {stmt} 呜")
            self.assertEqual(caught.exception.diagnostic.code, code, stmt)

    def test_access_labels_do_not_become_field_types(self):
        with self.assertRaises(MeowFailure) as caught:
            parse("""声明猫猫类喵 A 喵
公开声明喵:
    小猫整数 n 变成 "wrong" 嗷
呜 嗷
""")
        self.assertEqual(caught.exception.diagnostic.code, "E2002")

    @unittest.skipUnless(any(shutil.which(c) for c in ("clang++", "g++", "c++", "cl")),
                         "C++ compiler unavailable")
    def test_cli_check_compile_and_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "regression.meow"
            binary = Path(tmp) / "regression.exe"
            src.write_text(PROGRAM, encoding="utf-8")
            cli = [sys.executable, str(ROOT / "meowc.py"), str(src)]
            for args in (["--check"], ["-o", str(binary)]):
                p = subprocess.run(cli + args, cwd=tmp, capture_output=True,
                                   text=True, encoding="utf-8")
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(subprocess.run([str(binary)], check=False).returncode, 54)

class FunctionPrototypeTests(unittest.TestCase):
    def test_prototype_and_default_argument_allow_omitted_trailing_argument(self):
        source = """小猫整数 加法(小猫整数 a, 小猫整数 b = 10) 嗷
小猫整数 main() 喵
    返回 加法(5) 嗷
呜
小猫整数 加法(小猫整数 a, 小猫整数 b) 喵
    返回 a + b 嗷
呜
"""
        parse(source)

    def test_prototype_default_argument_still_requires_non_default_argument(self):
        source = """小猫整数 加法(小猫整数 a, 小猫整数 b = 10) 嗷
小猫整数 main() 喵
    返回 加法() 嗷
呜
小猫整数 加法(小猫整数 a, 小猫整数 b) 喵
    返回 a + b 嗷
呜
"""
        with self.assertRaises(MeowFailure) as caught:
            parse(source)
        self.assertEqual(caught.exception.diagnostic.code, "E2003")

    def test_default_argument_with_nested_call_before_later_parameters(self):
        """默认值里的嵌套调用用掉的逗号不能截断后面的参数（v0.7 复核 P1）。"""
        source = """小猫整数 g(小猫整数 x, 小猫整数 y) 喵 返回 x 加 y 嗷 呜
小猫整数 f(小猫整数 a = g(1, 2), 小猫整数 b = 3) 喵 返回 a 加 b 嗷 呜
小猫整数 main() 喵 返回 f() 嗷 呜
"""
        parse(source)

    def test_parenthesized_default_before_later_parameters(self):
        source = """小猫整数 f(小猫整数 a = (1 加 2), 小猫整数 b = 3) 喵 返回 a 加 b 嗷 呜
小猫整数 main() 喵 返回 f() 嗷 呜
"""
        parse(source)

    def test_direct_initialization_is_not_a_prototype(self):
        """`int x(1)` 是变量直接初始化，不能被登记成函数原型。"""
        with self.assertRaises(MeowFailure) as caught:
            parse("""小猫整数 main() 喵
    小猫整数 x(1) 嗷
    返回 x 嗷
呜
""")
        self.assertEqual(caught.exception.diagnostic.code, "E1001")

    def test_nested_default_keeps_required_parameter_count(self):
        """嵌套调用的默认值不能把后面的必需参数一起吞掉。"""
        source = """小猫整数 g(小猫整数 x, 小猫整数 y) 喵 返回 x 加 y 嗷 呜
小猫整数 f(小猫整数 a = g(1, 2), 小猫整数 b) 喵 返回 a 加 b 嗷 呜
小猫整数 main() 喵 返回 f() 嗷 呜
"""
        with self.assertRaises(MeowFailure) as caught:
            parse(source)
        self.assertEqual(caught.exception.diagnostic.code, "E2003")

    def test_condition_leftover_tokens_are_rejected(self):
        """条件表达式必须消费全部 token，避免把 `a 等于b` 这类连写当成合法条件。"""
        cases = [
            ("如果 (a 等于b) 喵 返回 1 嗷 呜", "if"),
            ("如果 (a b) 喵 返回 1 嗷 呜", "if"),
            ("当 (a 2) 喵 返回 1 嗷 呜", "while"),
            ("巡逻喵 (小猫整数 i 变成 0 嗷 i 等于b 嗷 i 长一岁喵) 喵 返回 1 嗷 呜", "for-cond"),
            ("巡逻喵 (小猫整数 i 变成 0 嗷 i 小于喵 3 嗷 i 加变成 1 2) 喵 返回 1 嗷 呜", "for-inc"),
        ]
        cases.extend((f"{kw} ({expr}) 喵 呜", kw)
                     for kw in ("如果", "当", "猫猫分支")
                     for expr in ("", "a b", "等于", "a ? 1 :", "a +"))
        for stmt, context in cases:
            with self.subTest(stmt=stmt, context=context):
                with self.assertRaises(MeowFailure) as caught:
                    parse(f"小猫整数 main() 喵 小猫整数 a 变成 1 嗷 {stmt} 返回 0 嗷 呜")
                self.assertEqual(caught.exception.diagnostic.code, "E1001")

    def test_empty_for_condition(self):
        parse("小猫整数 main() 喵 巡逻喵 (嗷 嗷) 喵 呜 返回 0 嗷 呜")

    @unittest.skipUnless(any(shutil.which(c) for c in ("clang++", "g++", "c++", "cl")), "C++ compiler unavailable")
    def test_prototype_default_argument_compiles_and_runs(self):
        source = """#include <iostream>
小猫整数 加法(小猫整数 a, 小猫整数 b = 10) 嗷
小猫整数 main() 喵
    小猫输出 吐出 加法(5) 吐出 小猫换行 嗷
    返回 0 嗷
呜
小猫整数 加法(小猫整数 a, 小猫整数 b) 喵
    返回 a + b 嗷
呜
"""
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "prototype.meow"
            binary = Path(tmp) / ("prototype.exe" if sys.platform == "win32" else "prototype")
            src.write_text(source, encoding="utf-8")
            cli = [sys.executable, str(ROOT / "meowc.py"), str(src)]
            checked = subprocess.run(cli + ["--check"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
            built = subprocess.run(cli + ["-o", str(binary)], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
            ran = subprocess.run([str(binary)], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
            self.assertEqual(ran.stdout.strip(), "15")
