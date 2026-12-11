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

    def test_links_in_code_fences_ignored_and_query_stripped(self) -> None:
        write(self.root, "ok.md", "x")
        write(self.root, "a.md", "```\n[x](nowhere.md)\n```\n[q](ok.md?x=1)")
        self.assertEqual(validate.check_links(self.root), [])

    def test_absolute_link_rejected(self) -> None:
        write(self.root, "a.md", "[x](/etc/passwd)")
        self.assertTrue(any("absolute link" in e for e in validate.check_links(self.root)))

    def test_crlf_frontmatter_parses(self) -> None:
        write(self.root, "skills/awp-x/SKILL.md", "---\r\nname: awp-x\r\ndescription: d\r\n---\r\nBody\r\n")
        self.assertEqual(validate.check_skills(self.root), [])

    def test_folded_description_rejected(self) -> None:
        write(self.root, "skills/awp-x/SKILL.md", "---\nname: awp-x\ndescription: >\n  text\n---\n")
        self.assertTrue(any("description" in e for e in validate.check_skills(self.root)))

    def test_missing_frontmatter_and_long_body_rejected(self) -> None:
        write(self.root, "skills/awp-a/SKILL.md", "no frontmatter")
        write(self.root, "skills/awp-b/SKILL.md", "---\nname: awp-b\ndescription: d\n---\n" + "x\n" * 501)
        errors = validate.check_skills(self.root)
        self.assertTrue(any("missing frontmatter" in e for e in errors))
        self.assertTrue(any("over 500" in e for e in errors))

    def test_non_object_and_invalid_json_fixtures_rejected(self) -> None:
        write(self.root, "evals/scenarios/dev/a.json", "[1]")
        write(self.root, "evals/scenarios/dev/b.json", "{bad")
        self.assertEqual(len(validate.check_fixtures(self.root)), 2)

    def test_planted_validate_py_elsewhere_is_scanned(self) -> None:
        write(self.root, "docs/validate.py", "k = '" + "sk-ant-" + "abcdefghijkl'")
        self.assertEqual(len(validate.check_secrets(self.root)), 1)

    def test_duplicate_fixture_id_detected(self) -> None:
        write(self.root, "evals/scenarios/dev/a.json", '{"id": "s1"}')
        write(self.root, "evals/scenarios/holdout/b.json", '{"id": "s1"}')
        self.assertTrue(any("duplicate id" in e for e in validate.check_fixtures(self.root)))

    def test_secret_shape_detected(self) -> None:
        write(self.root, "notes.txt", "key " + "sk-ant-" + "abcdefghijklmnop")
        self.assertEqual(len(validate.check_secrets(self.root)), 1)


    def test_skill_md_outside_skills_dir_is_flagged(self) -> None:
        write(self.root, "evals/candidates/x/SKILL.md", "---\nname: x\ndescription: d\n---\n")
        self.assertTrue(any("would be discovered" in e for e in validate.check_discoverable(self.root)))

    def test_candidate_file_and_skills_dir_are_not_flagged(self) -> None:
        write(self.root, "evals/candidates/x/CANDIDATE.md", "---\nname: x\ndescription: d\n---\n")
        write(self.root, "skills/awp-x/SKILL.md", "---\nname: awp-x\ndescription: d\n---\n")
        self.assertEqual(validate.check_discoverable(self.root), [])


if __name__ == "__main__":
    unittest.main()
