import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from meowc import MeowFailure, parse, transpile


class ExampleGoldenTests(unittest.TestCase):
    def test_supported_examples_parse_and_match_golden_cpp(self):
        for name in ("hello", "logic", "loops"):
            with self.subTest(example=name):
                source = (ROOT / "examples" / f"{name}.meow").read_text(encoding="utf-8")
                parse(source)
                expected = (ROOT / "tests" / "golden" / f"{name}.cpp.txt").read_text(encoding="utf-8")
                self.assertEqual(transpile(source), expected)

    def test_broken_example_is_rejected(self):
        source = (ROOT / "examples" / "broken_missing_semicolon.meow").read_text(encoding="utf-8")
        with self.assertRaises(MeowFailure) as ctx:
            parse(source)
        self.assertEqual(ctx.exception.diagnostic.code, "E1007")



    def test_functions_example_parses(self):
        source = (ROOT / "examples" / "functions.meow").read_text(encoding="utf-8")
        parse(source)

if __name__ == "__main__":
    unittest.main()
