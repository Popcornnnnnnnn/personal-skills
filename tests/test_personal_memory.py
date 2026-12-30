"""Exercise the installed command shape with a temporary, fictional home."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "personal-memory/scripts/recall.py"


class RecallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / ".config/personal-skills/profiles/personal-memory"

    def note(self, name, content):
        path = self.root / name
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        path.chmod(0o600)
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-IB", str(SCRIPT), *args],
                              env=dict(os.environ, HOME=str(self.home)),
                              capture_output=True, text=True)

    def test_missing_or_unconfirmed(self):
        self.assertIn("Missing", self.run_cli("--private-owner", "tea").stderr)
        self.assertFalse(self.root.exists())
        self.note("INDEX.md", "directory")
        self.note("About-Me.md", "tea")
        for args in [("tea",), ("--private-owner", " ")]:
            result = self.run_cli(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)

    def test_literal_multilingual_locators_and_no_stale_results(self):
        self.note("INDEX.md", "directory")
        (self.root / "Portrait").mkdir(mode=0o700)
        for path in ["Sources/raw.md", "Observations/note.md", "Memories/.backup.md",
                     "Portrait/Private/note.md"]:
            self.note(path, "钟楼 clock tower")
        note = self.note("Memories/Rain.md", 'Rain\n钟楼旁边的 "clock tower"')
        for phrase in ("钟楼", "钟楼旁边", '"clock tower"', "CLOCK TOWER"):
            result = self.run_cli("--private-owner", phrase)
            self.assertEqual(result.stdout, "Memories/Rain.md:2\n", result.stderr)
        note.unlink()
        self.assertEqual(self.run_cli("--private-owner", "钟楼").stdout, "No curated matches.\n")

    def test_linked_ancestor_is_rejected(self):
        self.note("INDEX.md", "directory")
        self.note("About-Me.md", "tea")
        folder = self.home / ".config"
        folder.rename(self.home / "alternate")
        folder.symlink_to(self.home / "alternate")
        result = self.run_cli("--private-owner", "tea")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)

    def test_bad_permissions_and_links_stop_without_partial_output(self):
        self.note("INDEX.md", "directory")
        self.note("About-Me.md", "tea")
        note = self.note("Portrait/Tea.md", "tea")
        note.chmod(0o644)
        for link in ("shared", "symlink", "hardlink", "folder"):
            if link != "shared":
                note.unlink()
                if link == "symlink":
                    note.symlink_to(self.root / "About-Me.md")
                elif link == "hardlink":
                    os.link(self.root / "INDEX.md", note)
                else:
                    note.parent.rmdir()
                    note.parent.symlink_to(self.root)
            result = self.run_cli("--private-owner", "tea")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
