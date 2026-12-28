import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "route", Path(__file__).resolve().parents[1] / "read-sources/scripts/route.py")
route = importlib.util.module_from_spec(spec)
spec.loader.exec_module(route)

REACH = dict(status="ready", version="1", usage="read", backends=["yt-dlp"])
FULL = dict(coverage=1, accuracy=1)
PAIR = dict(native=FULL, reach=FULL, version="1")


class ReadSourcesTests(unittest.TestCase):
    def test_pagination_beats_tie(self):
        def select(n):
            return route.choose("github.comments", ["github", "reach"], REACH, n, PAIR)
        self.assertEqual(select(50)["use"], "reach")
        for n in [None, 51]:
            self.assertEqual(select(n)["use"], "github")
            self.assertNotIn("alternate", select(n))

    def test_private_and_missing(self):
        tools = ["reach", "browser", "notion", "github"]
        self.assertIn("stop", route.choose("onenote.page", tools, REACH, private=True))
        self.assertIn("stop", route.choose("web.read", tools, REACH, private=True))
        self.assertNotIn("reach", route.choose("github.repo", tools, REACH, private=True))
        plan = route.choose("reddit.read", tools, {"status": "not_added"})
        self.assertEqual(plan["use"], "browser")

    def test_recovery_does_not_turn_into_repeated_requests(self):
        plan = route.choose("reddit.read", ["browser", "reach"], REACH)
        for error in ("NEED_LOGIN", "RATE_LIMITED", "PLATFORM_BLOCKED", "UNKNOWN"):
            self.assertIn("stop", route.finish(plan, error, None, None))
        partial = route.finish(plan, "OK", 4, 5)
        self.assertEqual(partial["use"], "browser")
        self.assertNotIn("alternate", partial)
        self.assertNotIn("done", route.finish(plan, "OK", None, 5))
        self.assertTrue(route.finish(plan, "OK", 5, 5)["done"])
        youtube = route.choose("youtube.subtitle", ["yt-dlp", "reach"], REACH)
        self.assertNotIn("alternate", youtube)

    def test_local_login_gap_is_distinct_from_a_platform_gate(self):
        tools = ["socialdata", "reach"]
        missing = {"status": "needs_login"}
        self.assertEqual(route.choose("x.search", tools, missing)["use"], "socialdata")
        self.assertEqual(route.choose("x.search", ["reach"], missing)["stop"], "needs_login")
        for status in ("cooldown", "needs_user_action"):
            self.assertEqual(route.choose("x.search", tools, {"status": status})["stop"], status)

    def test_alternate_can_finish_but_cannot_retry(self):
        plan = route.choose("x.quotes", ["socialdata", "browser", "reach"], REACH)
        self.assertEqual(route.finish(plan, "PARTIAL", 1, 2, "socialdata")["use"], "browser")
        self.assertTrue(route.finish(plan, "OK", 2, 2, "browser")["done"])
        self.assertEqual(route.finish(plan, "OK", 1, 2, "browser"), {"stop": "PARTIAL"})
        self.assertEqual(route.finish(plan, "TIMEOUT", None, None, "browser"), {"stop": "TIMEOUT"})
        self.assertEqual(route.finish(plan, "OK", 2, 2, "reach"), {"stop": "route_changed"})

    def test_remote_transcription_needs_separate_authority(self):
        for task in ("youtube.transcribe", "xiaoyuzhou.transcribe"):
            self.assertIn("stop", route.choose(task, ["reach"], REACH))
            plan = route.choose(task, ["reach"], REACH, remote_asr=True)
            self.assertEqual(plan["use"], "reach")
            private = route.choose(task, ["reach"], REACH, private=True, remote_asr=True)
            self.assertIn("stop", private)

    def test_paired_observations(self):
        pair = dict(PAIR, native=dict(FULL, success=1, speed=0),
                    reach=dict(FULL, success=0.5, speed=1))
        self.assertEqual(route.compare(pair), "native")
        pair["native"]["coverage"] = 0.9
        self.assertEqual(route.compare(pair), "reach")
        pair["reach"]["coverage"] = 0.8
        self.assertEqual(route.compare(pair), "partial")
        with self.assertRaises(ValueError):
            route.compare(dict(PAIR, reach=dict(FULL, speed=1)))
        plan = route.choose("github.repo", ["github", "reach"], REACH,
                            pair=dict(PAIR, version="old"))
        self.assertEqual(plan["basis"], "candidate")
