"""Check explicit invocation and keep the panel portable."""
from pathlib import Path
import unittest

COUNCIL = Path(__file__).resolve().parents[1] / "council"


class CouncilTests(unittest.TestCase):
    def test_manual_invocation(self):
        frontmatter = (COUNCIL / "SKILL.md").read_text().split("---", 2)[1]
        self.assertIn("disable-model-invocation: true", frontmatter.splitlines())
        metadata = (COUNCIL / "agents/openai.yaml").read_text()
        self.assertIn("  allow_implicit_invocation: false", metadata.splitlines())
        self.assertIn("$council", metadata)

    def test_no_external_picker_or_preset_seats(self):
        for path in COUNCIL.rglob("*.md"):
            with self.subTest(file=path.name):
                text = path.read_text()
                for dependency in ("pick-model", "registry.json", "council-first", "council-joke", "Council N"):
                    self.assertNotIn(dependency, text)
