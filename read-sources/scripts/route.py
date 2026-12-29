"""Select one read tool. The host owns credentials, execution and consent."""
import argparse
import json
import subprocess
from pathlib import Path

UNSAFE_BILI_VERSIONS = {"1.6.0", "1.6.1"}
PROFILE = Path.home() / ".config/personal-skills/profiles/read-sources/comparisons.json"
WEIGHTS = dict(coverage=35, success=25, accuracy=15, speed=10, tokens=5, cost=5, upkeep=5)

# Keys describe the requested artifact. Alternatives must produce that artifact.
ROUTES = {
    "github.repo": ("github", "github.read"),
    "github.search": ("github", "github.search"),
    "github.comments": ("github", "github.read"),
    "github.review": ("github", None),
    "x.post": ("socialdata", "twitter.thread"),
    "x.thread": ("socialdata", "twitter.thread"),
    "x.search": ("socialdata", "twitter.search"),
    "x.profile": ("socialdata", "twitter.profile"),
    "x.tweets": ("socialdata", "twitter.tweets"),
    "x.replies": ("socialdata", None),
    "x.quotes": ("socialdata", None),
    "x.article": ("browser", None),
    "xiaohongshu.images": ("vision", None),
    "xiaohongshu.video": ("vision", None),
    "reddit.comments": ("browser", None),
    "youtube.frames": ("vision", None),
    "bilibili.frames": ("vision", None),
    "youtube.comments": ("linkget", None),
    "bilibili.comments": ("linkget", None),
    "youtube.transcribe": ("linkget", "youtube.transcribe"),
    "bilibili.transcribe": ("linkget", None),
    "wechat.chat": ("chatvault", None),
    "onenote.page": ("onenote", None),
    "notion.page": ("notion", None),
}
for source, native, actions in [
    ("web", "web", "read search"),
    ("youtube", "yt-dlp", "read search subtitle"),
    ("bilibili", "bili", "read search subtitle hot"),
    ("v2ex", "v2ex-api", "hot node read user"),
    ("xiaohongshu", "browser", "search read comments"),
    ("reddit", "browser", "search read subreddit"),
    ("linkedin", "browser", "jobs read"),
    ("boss", "browser", "search read"),
    ("xueqiu", "browser", "quote search hot_posts hot_stocks"),
    ("facebook", "browser", "search profile"),
    ("instagram", "browser", "search profile posts"),
    ("xiaoyuzhou", "linkget", "transcribe"),
]:
    for action in actions.split():
        key = f"{source}.{action}"
        ROUTES[key] = (native, key)


def inspect_reach(action):
    try:
        def read(command):
            out = subprocess.run(["agent-reach", command], capture_output=True,
                                 check=True, timeout=6)
            return json.loads(out.stdout)

        channel, verb = action.split(".")
        info = read("doctor")["result"]
        status = next(c["status"] for c in info["channels"] if c["channel"] == channel)
        result = {"version": info["version"], "status": status}
        if status in ("ready", "unverified") or (status == "search_ready" and verb == "search"):
            spec = next(a for c in read("channels")["channels"] if c["name"] == channel
                        for a in c["actions"] if a["name"] == verb)
            result["usage"] = spec["usage"]
            result["backends"] = spec["backends"]
        return result
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, StopIteration):
        return {"status": "unavailable"}


def compare(pair):
    """Use only like-for-like observations. Missing measurements never count as zero."""
    a, b = pair["native"], pair["reach"]
    if a.keys() != b.keys() or not {"coverage", "accuracy"} <= a.keys() <= WEIGHTS.keys():
        raise ValueError("unpaired metrics")
    for row in (a, b):
        if any(type(v) not in (int, float) or not 0 <= v <= 1 for v in row.values()):
            raise ValueError("expected normalized measurements")
    complete = [row["coverage"] == row["accuracy"] == 1 and row.get("success", 1) > 0
                for row in (a, b)]
    if not all(complete):
        if not any(complete):
            return "partial"
        return "native" if complete[0] else "reach"
    # Compare efficiency only once both routes have demonstrated repeatability.
    if "success" not in a:
        return "reach" if len(a) == 2 else "inconclusive"
    delta = sum(WEIGHTS[k] * (a[k] - b[k]) for k in a)
    return "native" if delta > 0 else "reach"


def choose(task, ready, reach, total=None, pair=None, private=False, remote_asr=False):
    native, action = ROUTES[task]
    options = [native]
    if private and not task.startswith(("github.", "wechat.", "onenote.", "notion.")):
        return {"stop": "use_authorized_private_connector"}
    if action and not private and (not action.endswith(".transcribe") or remote_asr):
        options.append("reach")
    if not private and (task.startswith("x.") or task == "youtube.subtitle") and native != "browser":
        options.append("browser")
    options = [o for o in options if o in ready]
    basis = "candidate"
    # A cached Exa/Jina quota does not describe an independent native web tool.
    if "reach" in options and "web" in options and reach["status"] == "cooldown":
        options.remove("reach")
        basis = "reach_cooldown"
    if "reach" in options:
        if reach["status"] in ("cooldown", "needs_user_action"):
            return {"stop": reach["status"]}
        if reach["status"] == "needs_login" and len(options) == 1:
            return {"stop": "needs_login"}
        if task.startswith("bilibili.") and reach.get("version") in UNSAFE_BILI_VERSIONS:
            options.remove("reach")
            basis = "upgrade_required"
        elif reach["status"] == "needs_login" or "usage" not in reach:
            options.remove("reach")
        elif (task.startswith(("reddit.", "xiaohongshu.")) and "browser" in options
              and reach["status"] == "unverified"):
            # Expired checks cannot establish access in OpenCLI's separate browser.
            options.remove("reach")
            basis = "reach_unverified"
        elif task == "github.comments" and (total is None or total > 50):
            options.remove("reach")
            basis = "pagination_required"
        elif pair and pair.get("version") == reach["version"]:
            basis = compare(pair)
            if basis == "partial":
                return {"stop": "no_complete_route"}
            if basis == "reach":
                options.remove("reach")
                options.insert(0, "reach")
            if basis == "native" and native not in options:
                basis = "candidate"
        elif native == "browser" or task in ("youtube.read", "bilibili.read", "v2ex.hot"):
            options.remove("reach")
            options.insert(0, "reach")
    if "browser" in options and task == "youtube.subtitle":
        options.remove("browser")
        options.insert(0, "browser")
        basis = "rendered_transcript"
    elif "reach" in options and native in options and (
        native in reach["backends"] or native in {"bili", "github"}
    ):
        options = options[:1]
    if not options:
        return {"stop": "no_authorized_route", "basis": basis}
    result = {"use": options[0], "basis": basis}
    if "reach" in options[:2]:
        result["reach"] = reach
    if len(options) > 1:
        result["alternate"] = options[1]
    return result


def finish(plan, outcome, received, total, used=None):
    if "stop" in plan:
        return plan
    if used is not None and used != plan["use"]:
        if used != plan.get("alternate"):
            return {"stop": "route_changed"}
        plan = {"use": used}  # The alternate can complete the read, never start a third attempt.
    if outcome == "OK":
        if received == total:
            return {"done": True}
        outcome = "PARTIAL"
    if outcome in {"TIMEOUT", "UPSTREAM_BROKEN", "PARTIAL"} and "alternate" in plan:
        result = {"use": plan["alternate"], "basis": outcome}
        if result["use"] == "reach":
            result["reach"] = plan["reach"]
        return result
    return {"stop": outcome}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=sorted(ROUTES))
    parser.add_argument("--ready", nargs="*", default=[])
    parser.add_argument("--total", type=int)
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--remote-asr", action="store_true",
                        help="Include external transcription only with prior audio and cost approval")
    parser.add_argument("--after", help="Outcome of the completed call. Only transient failures or gaps allow a second route.")
    parser.add_argument("--used", help="Tool that produced this outcome")
    parser.add_argument("--received", type=int, help="Unique verified units for the requested scope")
    args = parser.parse_args()
    if args.total is not None and args.total < 0:
        parser.error("invalid total")
    if args.received is not None and (args.received < 0 or args.total is None):
        parser.error("provide --total and a nonnegative --received")
    action = ROUTES[args.task][1]
    info = {}
    if action and not args.private and "reach" in args.ready:
        info = inspect_reach(action)
    key = args.task
    if key == "github.comments":
        key += ".short" if args.total is not None and args.total <= 50 else ".paged"
    try:
        pair = json.loads(PROFILE.read_text()).get(key) if info and PROFILE.exists() else None
        result = choose(args.task, args.ready, info, args.total, pair, args.private, args.remote_asr)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        parser.error("check local comparisons.json")
    if args.after:
        if not args.used:
            parser.error("--after requires --used")
        result = finish(result, args.after, args.received, args.total, args.used)
    if info:
        result["reach_status"] = info["status"]
    print(json.dumps(result))


if __name__ == "__main__":
    main()
