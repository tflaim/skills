import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "references" / "detectors.md"


class TestDeslopPlainSpeech(unittest.TestCase):
    def test_skill_imports_plain_speech_not_soul(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("Feeling language", text)
        self.assertIn("Dense sentence the reader has to backtrack", text)
        self.assertIn("Passive when the actor is known", text)
        self.assertIn("Adverb propping a weak verb", text)
        self.assertIn("Fancy synonym", text)
        self.assertIn("Using plain speech as a license to add soul", text)
        self.assertNotIn("Adding soul", text)
        self.assertNotIn("Let some mess in", text)
        self.assertNotIn("Have opinions.", text)

    def test_feeling_heading_is_named_in_the_skill(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("what it feels like", text.lower())

    def test_ability_filler_is_named_and_leverage_stays_banned(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("has the ability to", text)
        self.assertIn("leverage", text.lower())


if __name__ == "__main__":
    unittest.main()
