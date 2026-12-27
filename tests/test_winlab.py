import hashlib
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "winlab/scripts"))
from winlab import package, unpack


class WinLabTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.archive = self.root / "test.zip"
        self.out = self.root / "result"
        self.out.mkdir()

    def digest(self):
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def test_cleanup_does_not_reclaim_running_or_foreign_jobs(self):
        job = "a" * 24
        active = self.root / "WinLab/work/winlab-active"
        active.mkdir(parents=True)
        script = Path(__file__).resolve().parents[1] / "winlab/scripts/control.py"

        def control(action, key=job):
            with (patch.object(Path, "home", return_value=self.root),
                  patch("subprocess.run"),
                  patch.object(sys, "argv", ["control", action, key, "-"]),
                  patch.object(Path, "is_junction", create=True, return_value=False)):
                runpy.run_path(str(script))

        control("reserve")
        (active / job / "test.pyz").touch()
        with self.assertRaises(SystemExit):
            control("reserve", "b" * 24)
        with self.assertRaises(FileNotFoundError):
            control("clean", "b" * 24)
        control("clean")
        self.assertFalse(active.exists())
        control("reserve")
        (active / job / "work").mkdir()
        with self.assertRaises(SystemExit):
            control("clean")
        (active / job).rename(active / (job + ".verified"))
        control("clean")
        self.assertFalse(active.exists())

    def test_stage_explicit_files_only(self):
        source = self.root / "输入 file.txt"
        source.write_text("ok")
        (self.root / "unrelated").touch()
        package(self.archive, ["python", "-V"], [source])
        with zipfile.ZipFile(self.archive) as z:
            self.assertEqual(z.namelist(), ["__main__.py", "argv.json", "input/" + source.name])

    def test_reject_colliding_basenames(self):
        for path in (self.root / "Test", self.out / "test"):
            path.touch()
        with self.assertRaises(ValueError):
            package(self.archive, ["cmd"], [self.root / "Test", self.out / "test"])

    def test_reject_invalid_transfer_and_overwrite(self):
        with zipfile.ZipFile(self.archive, "w") as z:
            z.writestr("log", "job")
        with self.assertRaises(ValueError):
            unpack(self.archive, self.out, "0" * 64)
        self.assertFalse((self.out / "log").exists())
        (self.out / "log").write_text("existing")
        with self.assertRaises(FileExistsError):
            unpack(self.archive, self.out, self.digest())
        self.assertEqual((self.out / "log").read_text(), "existing")

    def test_reject_escaping_or_special_outputs(self):
        for path in ("../outside", r"..\outside", "file:stream", "con.exe", "LPT2"):
            with self.subTest(path=path):
                with zipfile.ZipFile(self.archive, "w") as z:
                    z.writestr(path, "bad")
                with self.assertRaises(ValueError):
                    unpack(self.archive, self.out, self.digest())
        self.assertFalse((self.root / "outside").exists())


if __name__ == "__main__":
    unittest.main()
