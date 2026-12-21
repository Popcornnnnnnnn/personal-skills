"""Offline checks for Council routing instructions."""
from pathlib import Path
import unittest

COUNCIL = Path(__file__).resolve().parents[1] / "council"


class CouncilRoutingTests(unittest.TestCase):
    def test_private_scope_follows_the_data(self):
        text = (COUNCIL / "SKILL.md").read_text()
        for term in ("--scope private", "regardless of the working directory", "Mail", "Finance", "boonray/"):
            self.assertIn(term, text)

    def test_offline_registry_is_locatable(self):
        self.assertIn("~/Workspace/agent-rules/routing/registry.json", (COUNCIL / "SKILL.md").read_text())

    def test_spec_review_resolves_roles(self):
        text = (COUNCIL / "references/spec-review.md").read_text()
        self.assertIn("pick-model role reviewer --executor-family", text)
        self.assertIn("command-code", text)
        self.assertNotRegex(text.lower(), r"\bastra\b|\b[\w-]+-v?\d+\.\d+[-/]")
