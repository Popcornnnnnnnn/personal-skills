#!/usr/bin/env python3
"""Fetch one SocialData search page, log local usage, or inspect balance/stats."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

PROFILE_DIR = Path('.config/personal-skills/profiles/x-search')
ESTIMATED_USD_PER_POST = 0.0002
USER_AGENT = 'x-search/1.1'


def profile_dir():
    return Path.home() / PROFILE_DIR


def usage_log_path():
    override = os.environ.get('X_SEARCH_USAGE_LOG', '').strip()
    if override:
        return Path(override).expanduser()
    return profile_dir() / 'usage.jsonl'


def credential():
    key = os.environ.get('SOCIALDATA_API_KEY', '').strip()
    if key:
        return key
    profile = profile_dir() / 'keychain.json'
    try:
        config = json.loads(profile.read_text(encoding='utf-8'))
        result = subprocess.run(
            ['security', 'find-generic-password', '-s', config['service'],
             '-a', config['account'], '-w'],
            capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        raise ValueError('Set SOCIALDATA_API_KEY or configure the private Keychain profile.') from None


def fetch_balance(key, timeout=15):
    request = urllib.request.Request(
        'https://api.socialdata.tools/user/balance',
        headers={
            'Authorization': 'Bearer ' + key,
            'Accept': 'application/json',
            'User-Agent': USER_AGENT,
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    value = data.get('balance_usd')
    if not isinstance(value, (int, float)):
        raise ValueError('Unexpected SocialData balance response: missing balance_usd.')
    return round(float(value), 6)


def fetch_balance_safe(key):
    try:
        return fetch_balance(key, timeout=10)
    except Exception:
        return None


def append_usage_record(record):
    path = usage_log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(path.parent, 0o700)
        except OSError:
            pass
        created = not path.exists()
        with path.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
        if created:
            try:
                os.chmod(path, 0o600)
            except OSError:
                pass
    except OSError:
        # Usage logging is best-effort and must never break a search result.
        pass


def load_usage_records():
    path = usage_log_path()
    if not path.exists():
        return []
    records = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
            if isinstance(item, dict):
                records.append(item)
        except ValueError:
            continue
    return records


def record_cost(rec):
    exact = rec.get('cost_usd')
    if isinstance(exact, (int, float)) and exact >= 0:
        return float(exact), True
    est = rec.get('estimated_cost_usd')
    if isinstance(est, (int, float)) and est >= 0:
        return float(est), False
    return 0.0, True


def build_stats(records, days=7, live_balance=None):
    local_now = datetime.now().astimezone()
    today_str = local_now.strftime('%Y-%m-%d')
    window_dates = [
        (local_now - timedelta(days=offset)).strftime('%Y-%m-%d')
        for offset in range(max(1, days))
    ]
    window_set = set(window_dates)

    def summarize(items):
        calls = len(items)
        ok_calls = sum(1 for r in items if r.get('status') == 200)
        err_calls = calls - ok_calls
        posts = sum(int(r.get('posts_count') or 0) for r in items)
        cost = 0.0
        has_estimated = False
        by_caller = {}
        for r in items:
            c, is_exact = record_cost(r)
            cost += c
            if not is_exact:
                has_estimated = True
            caller = str(r.get('caller') or 'manual')
            slot = by_caller.setdefault(caller, {'calls': 0, 'posts': 0, 'cost_usd': 0.0})
            slot['calls'] += 1
            slot['posts'] += int(r.get('posts_count') or 0)
            slot['cost_usd'] = round(slot['cost_usd'] + c, 6)
        return {
            'calls': calls,
            'ok_calls': ok_calls,
            'err_calls': err_calls,
            'posts': posts,
            'cost_usd': round(cost, 6),
            'cost_exact': not has_estimated,
            'by_caller': by_caller,
        }

    today_items = [r for r in records if r.get('local_date') == today_str]
    window_items = [r for r in records if r.get('local_date') in window_set]

    daily = []
    for day in window_dates:
        day_items = [r for r in window_items if r.get('local_date') == day]
        if day_items or day == today_str:
            entry = summarize(day_items)
            entry['date'] = day
            daily.append(entry)

    last_logged_balance = None
    for r in reversed(records):
        val = r.get('balance_after_usd')
        if isinstance(val, (int, float)):
            last_logged_balance = round(float(val), 6)
            break

    effective_balance = live_balance if live_balance is not None else last_logged_balance
    window_summary = summarize(window_items)
    avg_daily_cost = round(window_summary['cost_usd'] / max(1, days), 6) if window_summary['cost_usd'] > 0 else 0.0
    est_days_left = (
        round(effective_balance / avg_daily_cost, 1)
        if effective_balance is not None and avg_daily_cost > 0
        else None
    )

    return {
        'checked_at': local_now.isoformat(timespec='seconds'),
        'balance_usd': effective_balance,
        'balance_live': live_balance is not None,
        'usage_log': str(usage_log_path()),
        'today': {'date': today_str, **summarize(today_items)},
        'window': {'days': max(1, days), **window_summary, 'avg_daily_cost_usd': avg_daily_cost, 'est_days_left': est_days_left},
        'daily': daily,
        'all_time': summarize(records),
    }


def format_stats_text(stats):
    lines = []
    bal = stats['balance_usd']
    bal_tag = 'live' if stats['balance_live'] else 'cached'
    bal_str = f'${bal:.4f} ({bal_tag})' if bal is not None else 'unavailable'
    lines.append(f'SocialData balance: {bal_str}')

    today = stats['today']
    approx = '' if today['cost_exact'] else '~'
    lines.append(
        f"Today ({today['date']}): {today['calls']} calls ({today['ok_calls']} ok, {today['err_calls']} err) | "
        f"{today['posts']} posts | {approx}${today['cost_usd']:.4f}"
    )
    if today['by_caller']:
        parts = [
            f"{name}={info['calls']}c/{info['posts']}p/${info['cost_usd']:.4f}"
            for name, info in sorted(today['by_caller'].items())
        ]
        lines.append('  by caller: ' + ', '.join(parts))

    win = stats['window']
    win_approx = '' if win['cost_exact'] else '~'
    tail = f" | ~{win['est_days_left']}d left" if win['est_days_left'] is not None else ''
    lines.append(
        f"Last {win['days']}d: {win['calls']} calls | {win['posts']} posts | "
        f"{win_approx}${win['cost_usd']:.4f} (avg ${win['avg_daily_cost_usd']:.4f}/d{tail})"
    )
    for row in stats['daily']:
        if row['date'] == today['date'] and row['calls'] == 0:
            continue
        callers = ', '.join(sorted(row['by_caller'].keys())) or '-'
        lines.append(
            f"  {row['date']}: {row['calls']} calls, {row['posts']} posts, ${row['cost_usd']:.4f} [{callers}]"
        )
    return '\n'.join(lines)


def normalize(tweet):
    user = tweet.get('user') or {}
    ident = tweet.get('id_str') or str(tweet.get('id', ''))
    username = user.get('screen_name')
    return {
        'id': ident,
        'url': f'https://x.com/{username}/status/{ident}' if username and ident else None,
        'author': {'username': username, 'name': user.get('name')},
        'created_at': tweet.get('tweet_created_at'),
        'text': tweet.get('full_text') or tweet.get('text'),
        'metrics': {name: tweet.get(source) for name, source in (
            ('likes', 'favorite_count'), ('reposts', 'retweet_count'),
            ('replies', 'reply_count'), ('quotes', 'quote_count'),
            ('views', 'views_count'), ('bookmarks', 'bookmark_count'))},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?')
    parser.add_argument('--cursor')
    parser.add_argument('--type', choices=('Latest', 'Top'), default='Latest')
    parser.add_argument('--caller', default=os.environ.get('X_SEARCH_CALLER', '').strip() or 'manual')
    parser.add_argument('--no-log', action='store_true')
    parser.add_argument('--balance', action='store_true', help='Print live SocialData USD balance (free endpoint)')
    parser.add_argument('--stats', action='store_true', help='Print balance and local usage breakdown')
    parser.add_argument('--days', type=int, default=7, help='Window size in days for --stats (default: 7)')
    parser.add_argument('--no-live', action='store_true', help='Skip live /user/balance lookup in --stats')
    parser.add_argument('--json', action='store_true', help='Emit JSON for --balance or --stats')
    args = parser.parse_args(argv)

    if args.balance:
        try:
            key = credential()
            if not key:
                raise ValueError('SocialData API key is empty.')
            bal = fetch_balance(key)
        except urllib.error.HTTPError as exc:
            print(f'SocialData balance check returned HTTP {exc.code}.', file=sys.stderr)
            return 1
        except (ValueError, OSError, urllib.error.URLError) as exc:
            print(f'Balance check failed: {exc}', file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps({
                'balance_usd': bal,
                'checked_at': datetime.now().astimezone().isoformat(timespec='seconds'),
            }, ensure_ascii=False))
        else:
            print(f'${bal:.4f}')
        return 0

    if args.stats:
        live_balance = None
        if not args.no_live:
            try:
                key = credential()
                if key:
                    live_balance = fetch_balance_safe(key)
            except ValueError:
                live_balance = None
        stats = build_stats(load_usage_records(), days=args.days, live_balance=live_balance)
        if args.json:
            print(json.dumps(stats, ensure_ascii=False, indent=2))
        else:
            print(format_stats_text(stats))
        return 0

    if not args.query or not args.query.strip():
        parser.error('query must not be empty (or pass --balance / --stats)')

    params = {'query': args.query, 'type': args.type}
    if args.cursor:
        params['cursor'] = args.cursor
    now_utc = datetime.now(timezone.utc)
    local_date = datetime.now().astimezone().strftime('%Y-%m-%d')

    try:
        key = credential()
        if not key:
            raise ValueError('SocialData API key is empty.')
        balance_before = None if args.no_log else fetch_balance_safe(key)
        request = urllib.request.Request(
            'https://api.socialdata.tools/twitter/search?' + urllib.parse.urlencode(params),
            headers={
                'Authorization': 'Bearer ' + key,
                'Accept': 'application/json',
                'User-Agent': USER_AGENT,
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        if not isinstance(data.get('tweets'), list):
            raise ValueError('Unexpected SocialData response: missing tweets list.')
        posts = [normalize(t) for t in data['tweets']]
        if not args.no_log:
            balance_after = fetch_balance_safe(key)
            exact_cost = (
                round(balance_before - balance_after, 6)
                if balance_before is not None and balance_after is not None and balance_before >= balance_after
                else None
            )
            append_usage_record({
                'ts': now_utc.isoformat(timespec='seconds'),
                'local_date': local_date,
                'caller': args.caller,
                'query': args.query,
                'type': args.type,
                'has_cursor': bool(args.cursor),
                'status': 200,
                'posts_count': len(posts),
                'balance_before_usd': balance_before,
                'balance_after_usd': balance_after,
                'cost_usd': exact_cost,
                'estimated_cost_usd': round(len(posts) * ESTIMATED_USD_PER_POST, 6),
            })
        print(json.dumps({'posts': posts, 'next_cursor': data.get('next_cursor')}, ensure_ascii=False))
    except urllib.error.HTTPError as exc:
        if not args.no_log:
            append_usage_record({
                'ts': now_utc.isoformat(timespec='seconds'),
                'local_date': local_date,
                'caller': args.caller,
                'query': args.query,
                'type': args.type,
                'has_cursor': bool(args.cursor),
                'status': exc.code,
                'posts_count': 0,
                'balance_before_usd': None,
                'balance_after_usd': None,
                'cost_usd': 0.0,
                'estimated_cost_usd': 0.0,
            })
        message = {402: 'SocialData balance is insufficient.',
                   429: 'SocialData rate limit reached; retry later.'}.get(exc.code, f'SocialData returned HTTP {exc.code}.')
        print(message, file=sys.stderr)
        return 1
    except (ValueError, OSError, urllib.error.URLError) as exc:
        print(f'Search failed: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
