"""Static install smoke test: copy each skill the way the docs say, then re-validate.

This checks layout and completeness only. It does not show that Claude Code or Codex
activates the skill; see docs/adoption.md.
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

TARGETS = {"claude-code": ".claude/skills", "codex": ".agents/skills"}
EXPECTED_SKILLS = {"awp-autonomous-execution", "awp-strategic-judgment"}


class InstallSmokeTests(unittest.TestCase):
    def test_every_skill_installs_and_validates_in_each_documented_location(self) -> None:
        dirs = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual({p.name for p in dirs}, EXPECTED_SKILLS, "skill set changed: update EXPECTED_SKILLS deliberately")
        for p in dirs:
            self.assertTrue((p / "SKILL.md").is_file(), f"{p.name} has no SKILL.md")
        skills = dirs
        for tool, rel in TARGETS.items():
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / rel
                dest.mkdir(parents=True)
                for skill in skills:
                    shutil.copytree(skill, dest / skill.name)
                # validate.check_skills looks under <root>/skills, so mirror the layout
                mirror = Path(tmp) / "skills"
                shutil.copytree(dest, mirror)
                self.assertEqual(validate.check_skills(Path(tmp)), [], tool)
                for skill in skills:
                    for src in skill.rglob("*"):
                        if src.is_file():
                            self.assertTrue((dest / skill.name / src.relative_to(skill)).is_file(), f"{tool}: missing {src}")
                self.assertEqual(validate.check_links(mirror), [], tool)


if __name__ == "__main__":
    unittest.main()
