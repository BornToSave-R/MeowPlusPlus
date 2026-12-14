import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import meowc as m


class FrontEnd(unittest.TestCase):
    def test_unclosed(self):
        for text in ['"', "'", '/*', '"abc' + chr(92) + '"', '"a\nb"']:
            with self.subTest(text=text), self.assertRaises(m.MeowFailure) as err:
                m.lex(text)
            self.assertEqual(err.exception.diagnostic.code, "E1002")

    def test_identifiers(self):
        for word in ("cat猫", "猫cat", "_猫", "c大于喵", "猫的数据"):
            self.assertEqual(m.lex(word)[0].value, word)

    def test_bad_statements(self):
        for text in ("如果 (1) 小猫整数 n 嗷 返回 n 嗷", "否则 喵 呜",
                     "先做喵 喵 呜", "先做喵 喵 呜 当 () 嗷",
                     "小猫整数 n 变成 嗷", "试试看喵 喵 呜"):
            with self.subTest(text=text), self.assertRaises(m.MeowFailure):
                m.parse("小猫整数 main() 喵 " + text + " 呜")

    def test_namespace_over_global(self):
        m.parse("""小猫整数 f(小猫整数 n) 喵 返回 n 嗷 呜
        小猫命名空间喵 N 喵
            小猫整数 f() 喵 返回 0 嗷 呜
            小猫整数 g() 喵 返回 f() 嗷 呜
        呜""")

    def test_do_loop(self):
        m.parse((ROOT / "examples/count.meow").read_text(encoding="utf-8"))

    def test_unnamed_parameter(self):
        head = "小猫整数 f(小猫整数) 嗷 "
        m.parse(head + "小猫整数 main() 喵 返回 f(2) 嗷 呜")
        with self.assertRaises(m.MeowFailure) as err:
            m.parse(head + "小猫整数 main() 喵 返回 f() 嗷 呜")
        self.assertEqual(err.exception.diagnostic.code, "E2003")


    def test_bom_is_accepted_by_library_api(self):
        source = "\ufeff小猫整数 main() 喵 返回 0 嗷 呜"
        self.assertEqual(m.parse(source).kind, "Program")
        self.assertNotIn("\ufeff", m.transpile(source))
    def test_comparison_default_keeps_next_parameter(self):
        m.parse("""小猫整数 f(小猫布尔 ok = 1 小于喵 2, 小猫整数 n = 4) 喵 返回 n 嗷 呜
        小猫整数 main() 喵 返回 f(猫猫是, 7) 嗷 呜""")

    def test_identifier_left_boundary(self):
        for word in ("x大于喵5", "n猫的", "count猫"):
            self.assertEqual([(t.kind,t.value) for t in m.lex(word)[:-1]], [("ident",word)])
        self.assertEqual(m.transpile("x 大于喵5"), "x >5")
        self.assertEqual(m.transpile("n 猫的 value"), "n :: value")
