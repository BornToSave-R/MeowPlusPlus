import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import meowc as m


class RegistryTests(unittest.TestCase):
    def test_unique_ids_and_spelling_round_trip(self):
        self.assertEqual(len(set(s.id for s in m.TOKEN_REGISTRY)), len(m.TOKEN_REGISTRY))
        self.assertEqual(len(m.KEYWORDS), len(m.TOKEN_REGISTRY))
        for spec in m.TOKEN_REGISTRY:
            with self.subTest(word=spec.spelling):
                token, end = m.lex(spec.spelling)
                self.assertEqual((token.kind, token.translated), ("keyword", spec.cpp))
                self.assertEqual(end.kind, "eof")

    def test_boundary_modes(self):
        cases = {
            "大于喵喵": [">", "{"],
            "大于喵变量": [">", "变量"],
            "大或等喵5": [">=", "5"],
            "猫猫大于喵5": None,
            "喵呜声": None,
            "猫的数据": None,
            "非理性": None,
            "等于b": None,
        }
        for word, split in cases.items():
            for mode in (True, False):
                with self.subTest(word=word, mode=mode):
                    actual = m.lex(word, reserve_paw_prefix=mode)
                    expected = split if mode and split else [word]
                    self.assertEqual([t.translated for t in actual[:-1]], expected)

    def test_whitespace(self):
        for sep in (" ", "\t", "\n", "\r\n"):
            tokens = m.lex(sep.join(["非", "理性", "猫的", "数据", "等于", "b"]))
            self.assertEqual([t.translated for t in tokens if t.kind not in ("space", "eof")],
                             ["!", "理性", "::", "数据", "==", "b"])

    def test_export_matches_registry(self):
        import dataclasses
        import json
        export = Path(__file__).resolve().parents[1] / "TOKENS.json"
        self.assertEqual(json.loads(export.read_text(encoding="utf-8")),
                         [dict(dataclasses.asdict(spec), reserved_prefix=spec.reserved_prefix)
                          for spec in m.TOKEN_REGISTRY])
