import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meowc import transpile

class TranspileTests(unittest.TestCase):
    def test_keywords(self):
        self.assertEqual(transpile("小猫整数 x 变成 2 嗷"), "int x = 2 ;")
    def test_strings_are_protected(self):
        self.assertEqual(transpile('小猫输出 吐出 "如果 小猫整数" 嗷'),
                         'std::cout << "如果 小猫整数" ;')
    def test_comments_are_protected(self):
        self.assertEqual(transpile("// 如果 小猫整数\n小猫整数 x 嗷"),
                         "// 如果 小猫整数\nint x ;")
    def test_structural_symbols_inside_literals_and_comments_are_protected(self):
        self.assertEqual(transpile('小猫字符串 text 变成 "}; 喵 嗷" 嗷 // ; }\n'),
                         'std::string text = "}; 喵 嗷" ; // ; }\n')
    def test_keyword_prefix_inside_identifier(self):
        self.assertEqual(transpile("小猫整数 喵呜声 变成 1 嗷"), "int 喵呜声 = 1 ;")
    def test_block_marker(self):
        self.assertEqual(transpile("如果 (x) 喵 返回 0 嗷 呜"),
                         "if (x) { return 0 ; }")

    def test_preprocessor_directives_are_opaque(self):
        source = '#include <小猫向量>\n#define CAT {\\\n  ; }\n小猫整数 value 嗷'
        self.assertEqual(transpile(source), '#include <小猫向量>\n#define CAT {\\\n  ; }\nint value ;')

    def test_shift_operators_are_preserved(self):
        self.assertEqual(transpile('小猫输出 吐出 8 吐出 小猫换行 嗷'), 'std::cout << 8 << std::endl ;')

if __name__ == "__main__":
    unittest.main()
