import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate  # noqa: E402


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ValidateTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_valid_skill_passes(self) -> None:
        write(self.root, "skills/awp-x/SKILL.md", "---\nname: awp-x\ndescription: Does a thing.\n---\nBody\n")
        self.assertEqual(validate.check_skills(self.root), [])

    def test_name_must_match_directory(self) -> None:
        write(self.root, "skills/awp-x/SKILL.md", "---\nname: other\ndescription: d\n---\n")
        self.assertTrue(any("must match directory" in e for e in validate.check_skills(self.root)))

    def test_uppercase_name_rejected(self) -> None:
        write(self.root, "skills/Bad/SKILL.md", "---\nname: Bad\ndescription: d\n---\n")
        self.assertTrue(any("invalid name" in e for e in validate.check_skills(self.root)))

    def test_broken_relative_link_detected_and_external_ignored(self) -> None:
        write(self.root, "a.md", "[x](missing.md) [y](https://example.com) [z](#top)")
        errors = validate.check_links(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("missing.md", errors[0])

    def test_duplicate_fixture_id_detected(self) -> None:
        write(self.root, "evals/scenarios/dev/a.json", '{"id": "s1"}')
        write(self.root, "evals/scenarios/holdout/b.json", '{"id": "s1"}')
        self.assertTrue(any("duplicate id" in e for e in validate.check_fixtures(self.root)))

    def test_secret_shape_detected(self) -> None:
        write(self.root, "notes.txt", "key " + "sk-ant-" + "abcdefghijklmnop")
        self.assertEqual(len(validate.check_secrets(self.root)), 1)


if __name__ == "__main__":
    unittest.main()
