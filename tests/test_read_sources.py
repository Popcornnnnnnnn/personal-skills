import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "route", Path(__file__).resolve().parents[1] / "read-sources/scripts/route.py")
route = importlib.util.module_from_spec(spec)
spec.loader.exec_module(route)
doctor_spec = importlib.util.spec_from_file_location("doctor", Path(spec.origin).with_name("doctor.py"))
doctor = importlib.util.module_from_spec(doctor_spec)
with patch.dict(sys.modules, {"route": route}):
    doctor_spec.loader.exec_module(doctor)

REACH = dict(status="ready", version="1", usage="read", backends=["yt-dlp"])
FULL = dict(coverage=1, accuracy=1)
PAIR = dict(native=FULL, reach=FULL, version="1")


class ReadSourcesTests(unittest.TestCase):
    def test_expired_social_checks_do_not_displace_an_approved_browser(self):
        tools = ["browser", "reach"]
        expired = dict(REACH, status="unverified", backends=["opencli"])
        for task in ("reddit.search", "reddit.read", "xiaohongshu.search",
                     "xiaohongshu.read", "xiaohongshu.comments", "boss.search",
                     "boss.read", "facebook.profile", "facebook.search"):
            plan = route.choose(task, tools, expired)
            self.assertEqual(plan, {"use": "browser", "basis": "reach_unverified"})
            self.assertEqual(route.choose(task, ["reach"], expired)["use"], "reach")
            self.assertEqual(route.choose(task, tools, dict(expired, status="ready"))["use"], "reach")
            for gate in ("needs_user_action", "cooldown"):
                self.assertEqual(route.choose(task, tools, {"status": gate}), {"stop": gate})
        self.assertEqual(route.choose("reddit.comments", tools, {})["use"], "browser")
        self.assertIn("stop", route.choose("reddit.comments", ["reach"], {}))

    def test_web_quota_only_excludes_reach_before_the_read(self):
        for task in ("web.search", "web.read"):
            tools = ["web", "reach"]
            quota = {"status": "cooldown"}
            plan = route.choose(task, tools, quota)
            self.assertEqual(plan, {"use": "web", "basis": "reach_cooldown"})
            self.assertEqual(route.choose(task, ["reach"], quota), {"stop": "cooldown"})
            self.assertIn("stop", route.choose(task, tools, {"status": "needs_user_action"}))
            plan = route.choose(task, tools, REACH)
            self.assertEqual(route.finish(plan, "RATE_LIMITED", None, None), {"stop": "RATE_LIMITED"})

    def test_transcript_requires_an_authorized_browser(self):
        task = "youtube.subtitle"
        tools = ["yt-dlp", "reach", "browser"]
        plan = route.choose(task, tools, REACH)
        self.assertEqual(plan, {"use": "browser", "alternate": "yt-dlp", "basis": "rendered_transcript"})
        self.assertIn("stop", route.finish(plan, "PLATFORM_BLOCKED", None, None))
        self.assertEqual(route.choose(task, tools[:2], REACH)["use"], "yt-dlp")
        self.assertEqual(route.choose(task, tools[1:], {"status": "needs_login"})["use"], "browser")
        self.assertIn("stop", route.choose(task, tools, {"status": "needs_user_action"}))
        self.assertIn("stop", route.choose(task, tools, REACH, private=True))

    def test_pagination_beats_tie(self):
        def select(n):
            return route.choose("github.comments", ["github", "reach"], REACH, n, PAIR)
        self.assertEqual(select(50)["use"], "reach")
        for n in [None, 51]:
            self.assertEqual(select(n)["use"], "github")
            self.assertNotIn("alternate", select(n))

    def test_private_and_missing(self):
        tools = ["reach", "browser", "notion", "github"]
        self.assertIn("stop", route.choose("wechat.chat", tools, REACH, private=True))
        self.assertEqual(route.choose("notion.page", tools, REACH, private=True)["use"], "notion")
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


class SourceDoctorTests(unittest.TestCase):
    def test_local_checks_are_scoped_and_redacted(self):
        channels = [{"channel": "twitter", "status": "not_added"},
                    {"channel": "reddit", "status": "private detail"},
                    {"channel": "bilibili", "status": "ready"}]
        with patch.object(doctor.shutil, "which", return_value="installed"), patch.object(
            doctor, "run", side_effect=[
                {"result": {"version": "1.6.1", "channels": channels}},
                {"result": {"opencli_connected": True, "profile": "private detail"}},
                {"ok": "private detail"},
            ]
        ) as run:
            data = doctor.report()
        self.assertEqual([c.args for c in run.call_args_list], [
            ("agent-reach", "doctor"), ("agent-reach", "browser", "status"),
            ("linkget", "doctor", "--json", "--non-interactive")])
        self.assertNotIn("private detail", json.dumps(data))
        rows = {row["site"]: row for row in data["channels"]}
        self.assertEqual(rows["x"]["reach"], "not_added")
        self.assertEqual(rows["bilibili"]["reach"], "upgrade_required")
        self.assertTrue(all(row["probe"] is None for row in rows.values()))

    def test_public_probes_respect_gates_and_scope(self):
        with patch.object(doctor, "run") as run:
            for site in doctor.PROBES:
                for status in ("needs_user_action", "needs_login", "broken"):
                    self.assertEqual(doctor.probe(site, status), "skipped")
            self.assertEqual(doctor.probe("youtube", "cooldown"), "skipped")
            run.assert_not_called()
            run.return_value = {"ok": True}
            self.assertEqual(doctor.probe("web", "cooldown"), "HTTP text OK")
            for title, result in [(" ", "empty"), ("sample", "search OK")]:
                run.return_value = {"ok": True, "items": [{"title": title}]}
                self.assertEqual(doctor.probe("youtube", "search_ready"), result)
            run.return_value = {"ok": False, "error": {"code": "private detail"}}
            self.assertEqual(doctor.probe("youtube", "search_ready"), "failed")
