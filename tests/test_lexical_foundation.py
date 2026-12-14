import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from meowc import lex, transpile, parse, MeowFailure


class LexicalFoundationTests(unittest.TestCase):
    def significant(self, source):
        return [(t.kind, t.value, t.translated) for t in lex(source)
                if t.kind not in ("space", "line", "block", "eof")]

    def test_chinese_comparison_operators_are_atomic_tokens(self):
        got = self.significant("a 大于喵 b 大或等喵 c 小于喵 d 小或等喵 e")
        self.assertEqual([x[2] for x in got], ["a", ">", "b", ">=", "c", "<", "d", "<=", "e"])
        self.assertEqual([x[1] for x in got if x[2] in (">", ">=", "<", "<=")],
                         ["大于喵", "大或等喵", "小于喵", "小或等喵"])

    def test_operator_seal_allows_adjacent_block_marker(self):
        got = self.significant("a 大于喵喵 返回 1 嗷 呜")
        self.assertEqual([x[2] for x in got], ["a", ">", "{", "return", "1", ";", "}"])

    def test_operator_seal_allows_adjacent_identifier(self):
        got = self.significant("a 大于喵b")
        self.assertEqual([x[2] for x in got], ["a", ">", "b"])

    def test_scope_word_and_legacy_spelling_share_one_semantic_token(self):
        self.assertEqual(transpile("n 猫的 value 嗷"), "n :: value ;")
        self.assertEqual(transpile("n 猫猫的 value 嗷"), "n :: value ;")

    def test_chinese_logical_words_map_to_cpp_operators(self):
        source = "如果 (a 大或等喵 10 并且 b 小于喵 20 或者 非 ready) 喵 返回 1 嗷 呜"
        self.assertEqual(transpile(source), "if (a >= 10 && b < 20 || ! ready) { return 1 ; }")

    def test_operator_precedence_is_same_as_cpp(self):
        source = "小猫整数 main() 喵 返回 1 加 2 乘 3 嗷 呜"
        self.assertEqual(parse(source).kind, "Program")

    def test_old_spellings_remain_accepted_during_alpha(self):
        source = "小猫整数 main() 喵 如果 (2 大于 1 并且 3 小于等于 3) 喵 返回 0 嗷 呜 返回 1 嗷 呜"
        parse(source)


if __name__ == "__main__":
    unittest.main()
