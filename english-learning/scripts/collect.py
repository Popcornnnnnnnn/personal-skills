#!/usr/bin/env python3
"""Collect dated, human-authored local agent messages into a private review file."""
import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
HOME_DIR = Path.home()
BATCH_CHARS = 6000
SECRET_PATTERNS = [
    (r'-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----', '[private key removed]'),
    (r'\b(?:sk[-_]|oc_sk_|gh[pousr]_|github_pat_|xox[baprs]-)[A-Za-z0-9_-]{12,}', '[credential removed]'),
    (r'(?i)\bBearer\s+[A-Za-z0-9._-]{16,}', 'Bearer [credential removed]'),
    (r'\beyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}', '[credential removed]'),
    (r'''(?i)(\b(?:api[_-]?key|password|passwd|access[_-]?token|refresh[_-]?token|client[_-]?secret|authorization)\b["']?\s*[=:]\s*["']?)[^\s"'`,;\}\]]+''', r'\1[credential removed]'),
    (r'https?://[^\s<>]+', '[link removed]'),
    (r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b', '[email removed]'),
]
ATTACHMENT_ONLY = '[User attached one or more files without additional text. Respond using the conversation context and the attached files.]'
AUTOMATED_PREFIXES = (
    '# AGENTS.md instructions for ',
    '<environment_context>',
    '<external_codex_apps_',
    '<send_user_message_question_reply>',
    '<permissions instructions>',
    '<skill_instructions>',
    '<user_instructions>',
    '[T3 Code: scheduled task ',
    '[T3 Code: the agent in T3 thread ',
    'Delegated task ',
    'Scheduled task ',
)

def clean(text):
    # Desktop attachment wrappers contain rendered application content rather
    # than something the user wrote; retain the actual request after them.
    if text.lstrip().startswith(('# Applications mentioned by the user:', '# Files mentioned by the user:')) and '## My request:' in text:
        text = text.split('## My request:', 1)[1]
    if text.lstrip().startswith('# Response annotations:'):
        match = re.search(r'<response-annotations>\s*([\s\S]*?)\s*</response-annotations>', text)
        if match:
            try:
                annotations = json.loads(match.group(1))
                comments = [a['annotation'] for a in annotations if isinstance(a, dict) and isinstance(a.get('annotation'), str)]
                request = text.split('## My request:', 1)[1] if '## My request:' in text else ''
                text = '\n'.join(comments + [request])
            except (ValueError, TypeError):
                pass  # Leave ambiguous content for the reviewer to interpret.
    text = re.sub(r'<appshot\b[^>]*>[\s\S]*?</appshot>', '[application context omitted]', text)
    text = re.sub(r'<image\b[^>]*>[\s\S]*?</image>', '[image omitted]', text)
    text = re.sub(r'!\[[^\]]*\]\(t3-context://[^)]+\)', '[image omitted]', text)
    for pattern, replacement in SECRET_PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text

def timestamp(value):
    if isinstance(value, (int, float)):
        return float(value / 1000 if value > 100000000000 else value)
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if dt.tzinfo is not None:
                return dt.timestamp()
        except ValueError:
            pass
    return None

def blocks(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return '\n'.join(x.get('text', '') for x in value if isinstance(x, dict) and x.get('type') in ('text', 'input_text'))
    return ''

def source_noise(text):
    return text.lstrip().startswith(AUTOMATED_PREFIXES)

def files_since(root, patterns, start):
    if not root.is_dir():
        return []
    result = []
    for pattern in patterns:
        for path in root.rglob(pattern):
            if path.is_file() and path.stat().st_mtime >= start:
                result.append(path)
    return sorted(set(result))

def jsonl(path):
    if path.suffix in ('.zst', '.zstd'):
        proc = subprocess.run(['zstd', '-dc', str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode:
            raise ValueError('incomplete compressed transcript')
        data = proc.stdout
    else:
        # Read only the size present at open; a running session may append concurrently.
        with path.open('rb') as f:
            data = f.read(os.fstat(f.fileno()).st_size)
    incomplete = bool(data and not data.endswith(b'\n'))
    if incomplete:
        data = data.rsplit(b'\n', 1)[0] + b'\n' if b'\n' in data else b''
    return [json.loads(line) for line in data.splitlines() if line.strip()], incomplete

class Review:
    def __init__(self, home, start, end):
        self.home, self.start, self.end = home, start, end
        self.messages, self.coverage, self.seen = [], {}, set()
        self.t3_available = False
        self.t3_fingerprints = {}
    def status(self, label, present=True):
        item = {'status': 'available' if present else 'no local history found', 'files_scanned': 0, 'messages': 0, 'issues': []}
        self.coverage[label] = item
        return item
    def add(self, label, raw_time, text, identity=None, thread=None):
        stamp = timestamp(raw_time)
        item = self.coverage[label]
        if stamp is None:
            item['issues'].append('user message without a reliable timestamp')
            return
        if not self.start <= stamp < self.end or not isinstance(text, str) or not text.strip() or source_noise(text):
            return
        # A fork may repeat exactly the same original message under a new session.
        signature = (label, round(stamp, 3), hashlib.sha256(text.encode()).hexdigest())
        if signature in self.seen:
            return
        self.seen.add(signature)
        text = clean(text)
        stripped = text.strip()
        if not stripped or stripped == ATTACHMENT_ONLY:
            return
        if not re.sub(r'\[(?:image|application context) omitted\]', '', stripped).strip():
            return
        norm = ' '.join(stripped.split())
        if label == 'T3 Code':
            self.t3_fingerprints.setdefault(norm, []).append(stamp)
        elif self.t3_available and any(abs(stamp - ts) <= 15.0 for ts in self.t3_fingerprints.get(norm, ())):
            return
        entry = {'source': label, 'time': datetime.fromtimestamp(stamp, timezone.utc).isoformat(), 'text': text}
        if isinstance(thread, str) and thread.strip():
            clean_thread = clean(thread).strip()
            if clean_thread:
                entry['thread'] = clean_thread
        self.messages.append(entry)
        item['messages'] += 1
    def problem(self, item, reason):
        item['issues'].append(reason)
        item['status'] = 'partial'
    def t3_code(self):
        db_path = self.home/'.t3/userdata/statev2.sqlite'
        item = self.status('T3 Code', db_path.is_file())
        if not db_path.is_file():
            return
        coarse_start = (datetime.fromtimestamp(self.start, timezone.utc) - timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M:%S')
        coarse_end = (datetime.fromtimestamp(self.end, timezone.utc) + timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M:%S')
        try:
            db = sqlite3.connect(db_path.as_uri()+'?mode=ro', uri=True, timeout=5.0)
            try:
                tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if not {'orchestration_v2_projection_threads', 'orchestration_v2_projection_messages'}.issubset(tables):
                    self.problem(item, 'T3 Code database schema could not be read')
                    return
                rows = db.execute(
                    'SELECT t.title, t.default_provider, t.payload_json, m.created_at, m.search_text, m.payload_json '
                    'FROM orchestration_v2_projection_messages m '
                    'JOIN orchestration_v2_projection_threads t ON t.thread_id = m.thread_id '
                    'WHERE m.role = ? AND t.deleted_at IS NULL AND m.created_at >= ? AND m.created_at < ? '
                    'ORDER BY m.created_at ASC',
                    ('user', coarse_start, coarse_end),
                ).fetchall()
            finally:
                db.close()
        except (sqlite3.Error, ValueError, OSError):
            self.problem(item, 'T3 Code database could not be read')
            return
        item['files_scanned'] = 1
        self.t3_available = True
        for title, _provider, tpjson, created_at, stext, mpjson in rows:
            try:
                tp = json.loads(tpjson) if tpjson else {}
            except (ValueError, TypeError):
                tp = {}
            try:
                mp = json.loads(mpjson) if mpjson else {}
            except (ValueError, TypeError):
                mp = {}
            if not isinstance(tp, dict):
                tp = {}
            if not isinstance(mp, dict):
                mp = {}
            if 'createdBy' in mp:
                if mp.get('createdBy') != 'user':
                    continue
            elif tp.get('createdBy') != 'user' or tp.get('parentThreadId') is not None:
                continue
            text = stext if isinstance(stext, str) and stext.strip() else mp.get('text', '')
            if not isinstance(text, str) or text.strip() == ATTACHMENT_ONLY:
                continue
            self.add('T3 Code', created_at, text, thread=title)
    def codex(self):
        roots = [self.home/'.codex/sessions', self.home/'.codex/archived_sessions']
        item = self.status('Codex', any(r.is_dir() for r in roots))
        for path in sum((files_since(r, ['*.jsonl', '*.jsonl.zst'], self.start) for r in roots), []):
            try:
                rows, incomplete = jsonl(path)
                if incomplete:
                    self.problem(item, 'a Codex transcript had an incomplete final record')
                headers = [r.get('payload', {}) for r in rows if r.get('type') == 'session_meta']
                if not headers:
                    raise ValueError('missing session metadata')
                if self.t3_available and headers[0].get('originator') == 'T3 Code':
                    continue
                source = headers[0].get('source')
                if isinstance(source, dict) and source.get('subagent'):
                    continue
                item['files_scanned'] += 1
                question_calls = {}
                for row in rows:
                    p = row.get('payload') or {}
                    if row.get('type') == 'response_item' and p.get('type') == 'function_call' and str(p.get('name', '')).endswith(('request_user_input', 'request_user_input_async')):
                        try:
                            question_calls[p['call_id']] = json.loads(p['arguments'])['questions']
                        except (ValueError, TypeError, KeyError):
                            pass
                canonical, legacy = [], []
                for row in rows:
                    p = row.get('payload') or {}
                    if row.get('type') == 'response_item' and p.get('type') == 'message' and p.get('role') == 'user':
                        meta = p.get('internal_chat_message_metadata_passthrough') or {}
                        kinds = meta.get('content_item_kinds')
                        content = p.get('content') or []
                        if kinds:
                            if not isinstance(content, list) or len(kinds) != len(content):
                                self.problem(item, 'unmatched Codex message provenance')
                                continue
                            content = [b for k,b in zip(kinds,content) if k == 'user.text']
                        text = blocks(content)
                        if text.startswith('<send_user_message_question_reply>'):
                            try:
                                answers = json.loads(text.strip().removeprefix('<send_user_message_question_reply>').removesuffix('</send_user_message_question_reply>').strip())
                                for answer in answers:
                                    ref = json.loads(answer['questionItemId'])
                                    question = question_calls[ref[1]][ref[2]]
                                    choices = question.get('options') or []
                                    labels = [o if isinstance(o, str) else o['label'] for o in choices]
                                    labels = [re.sub(r'\s*\(Recommended\)$', '', s).strip().casefold() for s in labels]
                                    value = answer['answer']
                                    if not isinstance(value, str):
                                        raise ValueError('unknown answer format')
                                    if value.strip().casefold() not in labels:
                                        canonical.append((row.get('timestamp'), value))
                            except (ValueError, TypeError, KeyError, IndexError):
                                self.problem(item, 'a question-form reply could not be attributed')
                        else:
                            canonical.append((row.get('timestamp'), text))
                    elif row.get('type') == 'event_msg' and p.get('type') == 'user_message':
                        legacy.append((row.get('timestamp'), p.get('message', '')))
                for stamp, text in canonical if canonical else legacy:
                    self.add('Codex', stamp, text)
            except (OSError, ValueError, json.JSONDecodeError, FileNotFoundError):
                self.problem(item, 'a Codex transcript could not be read completely')
    def pi(self):
        root = self.home/'.pi/agent/sessions'
        item = self.status('Pi', root.is_dir())
        for path in files_since(root, ['*.jsonl'], self.start):
            try:
                rows, incomplete = jsonl(path)
                if incomplete:
                    self.problem(item, 'a Pi transcript had an incomplete final record')
                if not rows or rows[0].get('type') != 'session':
                    raise ValueError('unknown session format')
                item['files_scanned'] += 1
                for row in rows:
                    msg = row.get('message') or {}
                    if row.get('type') == 'message' and msg.get('role') == 'user':
                        self.add('Pi', row.get('timestamp'), blocks(msg.get('content')))
            except (OSError, ValueError, json.JSONDecodeError):
                self.problem(item, 'a Pi transcript could not be read completely')
    def dsh(self):
        root = self.home/'.dsh/sessions'
        item = self.status('DeepSeek Harness', root.is_dir())
        for path in files_since(root, ['*.jsonl.zstd'], self.start):
            try:
                rows, incomplete = jsonl(path)
                if incomplete:
                    self.problem(item, 'a DeepSeek Harness transcript had an incomplete final record')
                if not rows or rows[0].get('type') != 'session':
                    raise ValueError('unknown session format')
                if rows[0].get('delegationDepth', 0):
                    continue
                item['files_scanned'] += 1
                for row in rows:
                    data = row.get('data') or {}
                    if row.get('type') == 'user/message' and (data.get('source') or {}).get('kind') == 'user':
                        self.add('DeepSeek Harness', row.get('time'), blocks(data.get('content')))
            except (OSError, ValueError, json.JSONDecodeError):
                self.problem(item, 'a DeepSeek Harness transcript could not be read completely')
    def opencode(self):
        path = self.home/'.local/share/opencode/opencode.db'
        item = self.status('OpenCode', path.is_file())
        if not path.is_file():
            return
        try:
            db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
            try:
                rows = db.execute('SELECT m.time_created,m.data FROM session_message m JOIN session_v2 s ON s.id=m.session_id WHERE m.type=? AND s.parent_id IS NULL AND m.time_created>=? AND m.time_created<?', ('user', self.start*1000, self.end*1000)).fetchall()
                child_count = db.execute('SELECT count(*) FROM session_message m JOIN session_v2 s ON s.id=m.session_id WHERE m.type=? AND s.parent_id IS NOT NULL AND m.time_created>=? AND m.time_created<?', ('user', self.start*1000, self.end*1000)).fetchone()[0]
            finally:
                db.close()
            item['files_scanned'] = 1
            if child_count:
                self.problem(item, f'{child_count} child-session entries excluded because human authorship is unclear')
            for stamp, raw in rows:
                data = json.loads(raw)
                self.add('OpenCode', stamp, data.get('text', ''))
        except (sqlite3.Error, ValueError, OSError):
            self.problem(item, 'OpenCode history format or database could not be read')
    def zcode(self):
        path = self.home/'.zcode/cli/db/db.sqlite'
        item = self.status('ZCode', path.is_file())
        if not path.is_file():
            return
        try:
            db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
            try:
                rows = db.execute('SELECT m.id,m.time_created,m.data,p.data FROM message m JOIN session s ON s.id=m.session_id JOIN part p ON p.message_id=m.id WHERE s.parent_id IS NULL AND m.time_created>=? AND m.time_created<? ORDER BY m.time_created,p.sequence', (self.start*1000, self.end*1000)).fetchall()
            finally:
                db.close()
            item['files_scanned'] = 1
            grouped = {}
            for ident, stamp, raw_m, raw_p in rows:
                msg, part = json.loads(raw_m), json.loads(raw_p)
                sem = msg.get('semantics') or {}
                if msg.get('role') != 'user' or msg.get('synthetic') or sem.get('origin') not in (None, 'real_user') or part.get('synthetic') or part.get('type') != 'text':
                    continue
                entry = grouped.setdefault(ident, [stamp, []])
                entry[1].append(part.get('text', ''))
            for stamp, texts in grouped.values():
                self.add('ZCode', stamp, '\n'.join(texts))
        except (sqlite3.Error, ValueError, OSError):
            self.problem(item, 'ZCode history format or database could not be read')
    def claude(self):
        root = self.home/'.claude/projects'
        item = self.status('Claude Code', root.is_dir())
        for path in files_since(root, ['*.jsonl'], self.start):
            try:
                rows, incomplete = jsonl(path)
                if incomplete:
                    self.problem(item, 'a Claude Code transcript had an incomplete final record')
                item['files_scanned'] += 1
                for row in rows:
                    msg = row.get('message') or {}
                    if row.get('type') == 'user' and msg.get('role') == 'user' and not row.get('isSidechain') and not row.get('isMeta'):
                        self.add('Claude Code', row.get('timestamp'), blocks(msg.get('content')))
            except (OSError, ValueError, json.JSONDecodeError):
                self.problem(item, 'a Claude Code transcript could not be read completely')
    def gemini(self):
        root = self.home/'.gemini/tmp'
        histories = files_since(root, ['session-*.json'], self.start)
        item = self.status('Gemini CLI', bool(histories))
        for path in histories:
            try:
                data = json.loads(path.read_text())
                if not isinstance(data.get('messages'), list):
                    raise ValueError('unknown Gemini chat format')
                item['files_scanned'] += 1
                for m in data['messages']:
                    if m.get('type') == 'user':
                        content = m.get('content')
                        if isinstance(content, list):
                            content = '\n'.join(p.get('text', '') for p in content if isinstance(p, dict))
                        self.add('Gemini CLI', m.get('timestamp'), content)
            except (OSError, ValueError, json.JSONDecodeError, AttributeError):
                self.problem(item, 'a Gemini CLI transcript could not be read completely')
    def antigravity(self):
        root = self.home/'.gemini/antigravity'
        brain = root/'brain'
        convs = root/'conversations'
        all_transcripts = sorted(brain.glob('*/.system_generated/logs/transcript.jsonl')) if brain.is_dir() else []
        if not all_transcripts:
            item = self.status('Antigravity', convs.is_dir())
            if not convs.is_dir():
                return
            py = self.home/'.local/share/hindsight/venv/bin/python'
            if not py.is_file():
                self.problem(item, 'the verified local Antigravity decoder is unavailable')
                return
            try:
                proc = subprocess.run([str(py), '-B', str(HERE/'antigravity.py'), str(self.home), str(self.start), str(self.end)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)
                if proc.returncode:
                    raise ValueError('decoder failure')
                result = json.loads(proc.stdout)
                item['files_scanned'] = result['files_scanned']
                if result['errors'] or result['missing_time'] or result['unknown_fields']:
                    self.problem(item, 'some Antigravity messages could not be verified or dated')
                for m in result['messages']:
                    self.add('Antigravity', m['time'], m['text'])
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
                self.problem(item, 'the verified local Antigravity decoder could not read the history')
            return
        item = self.status('Antigravity', True)
        sidecar_projects = set()
        config_path = self.home/'.gemini/config/config.json'
        if config_path.is_file():
            try:
                cfg = json.loads(config_path.read_text())
                for entry in (cfg.get('sidecars') or {}).values():
                    if isinstance(entry, dict) and isinstance(entry.get('projectId'), str) and entry['projectId']:
                        sidecar_projects.add(entry['projectId'])
            except (OSError, ValueError, AttributeError):
                pass
        summaries, cparents = {}, {}
        summary_db = root/'conversation_summaries.db'
        if summary_db.is_file():
            try:
                conn = sqlite3.connect(summary_db.as_uri()+'?mode=ro', uri=True)
                try:
                    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                    if 'conversation_summaries' in tables:
                        cols = {r[1] for r in conn.execute('PRAGMA table_info(conversation_summaries)')}
                        if 'project_id' in cols:
                            summaries = {r[0]: (r[1] or '') for r in conn.execute('SELECT conversation_id, project_id FROM conversation_summaries')}
                    if 'conversation_parents' in tables:
                        cparents = {r[0]: (r[1] or '') for r in conn.execute('SELECT conversation_id, parent_id FROM conversation_parents')}
                finally:
                    conn.close()
            except (sqlite3.Error, OSError):
                pass
        def root_project(cid):
            seen = set()
            cur = cid
            while cur and cur not in seen:
                seen.add(cur)
                if cur in summaries:
                    return summaries[cur]
                cur = cparents.get(cur, '')
            return ''
        for path in all_transcripts:
            try:
                if path.stat().st_mtime < self.start:
                    continue
                cid = path.parts[-4]
                if root_project(cid) in sidecar_projects:
                    continue
                rows, incomplete = jsonl(path)
                if incomplete:
                    self.problem(item, 'an Antigravity transcript had an incomplete final record')
                item['files_scanned'] += 1
                full_lines = None
                for line_idx, row in enumerate(rows):
                    if row.get('type') != 'USER_INPUT' or row.get('source') != 'USER_EXPLICIT':
                        continue
                    stamp = timestamp(row.get('created_at'))
                    if stamp is None:
                        self.problem(item, 'an Antigravity message lacked a valid timestamp')
                        continue
                    if not self.start <= stamp < self.end:
                        continue
                    content = row.get('content', '')
                    if 'content' in (row.get('truncated_fields') or []):
                        if full_lines is None:
                            full_path = path.with_name('transcript_full.jsonl')
                            if full_path.is_file():
                                try:
                                    full_lines, _ = jsonl(full_path)
                                except (OSError, ValueError, json.JSONDecodeError):
                                    full_lines = []
                            else:
                                full_lines = []
                        if line_idx < len(full_lines) and isinstance(full_lines[line_idx].get('content'), str):
                            content = full_lines[line_idx]['content']
                        else:
                            self.problem(item, 'an Antigravity transcript had truncated user content')
                    if not isinstance(content, str):
                        continue
                    if '<USER_REQUEST>' in content and '</USER_REQUEST>' in content:
                        extracted = content.split('<USER_REQUEST>', 1)[1].split('</USER_REQUEST>', 1)[0]
                    elif '<USER_REQUEST>' in content:
                        extracted = content.split('<USER_REQUEST>', 1)[1]
                        extracted = re.split(r'\n?<(?:ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>', extracted, maxsplit=1)[0]
                    else:
                        extracted = re.sub(r'<(?:ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>[\s\S]*?</(?:ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>', '', content)
                    if extracted.strip():
                        self.add('Antigravity', row.get('created_at'), extracted)
            except (OSError, ValueError, json.JSONDecodeError):
                self.problem(item, 'an Antigravity transcript could not be read completely')
    def raycast_say_in_english(self):
        pointer = self.home/'.config/say-in-english/sync-path'
        target = self.home/'.config/say-in-english/history.json'
        configured = False
        if pointer.is_file():
            try:
                for line in pointer.read_text().splitlines():
                    raw = line.strip()
                    if raw:
                        if raw == '~':
                            target = self.home
                        elif raw.startswith('~/'):
                            target = self.home/raw[2:]
                        else:
                            target = Path(raw)
                        configured = True
                        break
            except OSError:
                pass
        if not target.is_file():
            item = self.status('Raycast Say in English', configured)
            if configured:
                self.problem(item, 'configured Raycast Say in English sync file not found')
            return
        item = self.status('Raycast Say in English', True)
        try:
            data = json.loads(target.read_text())
            if not isinstance(data, dict) or not isinstance(data.get('entries'), list):
                raise ValueError('unknown Raycast Say in English history format')
            raw_deleted = data.get('deleted', {})
            if raw_deleted is None:
                raw_deleted = {}
            if not isinstance(raw_deleted, dict):
                raise ValueError('unknown Raycast Say in English deleted map')
            deleted = {}
            for raw_key, raw_ts in raw_deleted.items():
                if isinstance(raw_key, str) and isinstance(raw_ts, (int, float)) and not isinstance(raw_ts, bool) and math.isfinite(raw_ts) and raw_ts > 0:
                    k = raw_key.strip().casefold()
                    if k:
                        deleted[k] = max(deleted.get(k, 0), raw_ts)
            item['files_scanned'] = 1
            for entry in data['entries']:
                if not isinstance(entry, dict):
                    self.problem(item, 'a Raycast Say in English entry could not be read or dated')
                    continue
                query = entry.get('query')
                updated_at = entry.get('updatedAt')
                if not isinstance(query, str) or not query.strip() or not isinstance(updated_at, (int, float)) or isinstance(updated_at, bool) or not math.isfinite(updated_at):
                    self.problem(item, 'a Raycast Say in English entry could not be read or dated')
                    continue
                query = query.strip()
                if deleted.get(query.casefold(), 0) >= updated_at:
                    continue
                parts = [f'[Raycast "Say in English" lookup] Query: {query}']
                raw_phrases = entry.get('phrases')
                phrases = [p.strip() for p in raw_phrases if isinstance(p, str) and p.strip()] if isinstance(raw_phrases, list) else []
                non_self_phrases = [p for p in phrases if p.casefold() != query.casefold()]
                subtitle = entry.get('subtitle').strip() if isinstance(entry.get('subtitle'), str) else ''
                ipa = entry.get('ipa').strip() if isinstance(entry.get('ipa'), str) else ''
                if non_self_phrases:
                    parts.append('Suggested English: ' + '; '.join(non_self_phrases))
                elif subtitle and subtitle.casefold() != query.casefold():
                    parts.append('Meaning: ' + subtitle)
                if ipa and ipa not in parts[-1]:
                    parts.append('IPA: ' + ipa)
                self.add('Raycast Say in English', updated_at, ' | '.join(parts))
        except (OSError, ValueError, json.JSONDecodeError):
            self.problem(item, 'Raycast Say in English history file could not be read')
    def unknown_harnesses(self):
        # Only flag stores, not skills-only folders or auth/configuration files.
        for name, paths in {
            'GitHub Copilot CLI': ['.copilot/session-state'],
            'Grok CLI': ['.grok/sessions'],
            'Kiro': ['.kiro/sessions'],
            'Continue': ['.continue/sessions'],
            'Aider Desk': ['.aider-desk/sessions'],
            'Cursor': ['.cursor/sessions'],
        }.items():
            if any((self.home/p).exists() for p in paths):
                item = self.status(name)
                self.problem(item, 'local history detected but no reader is configured')

def batches(messages):
    result, current, used = [], [], 0
    for index, msg in enumerate(messages, 1):
        content = msg['text']
        pieces = [content[i:i+BATCH_CHARS] for i in range(0, len(content), BATCH_CHARS)] or ['']
        for number, piece in enumerate(pieces, 1):
            if current and (used + len(piece) > BATCH_CHARS or len(current) >= 30):
                result.append(current)
                current, used = [], 0
            entry = {'message': index, 'part': f'{number}/{len(pieces)}', 'source': msg['source'], 'time': msg['time'], 'text': piece}
            if msg.get('thread'):
                entry['thread'] = msg['thread']
            current.append(entry)
            used += len(piece)
    if current:
        result.append(current)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--date')
    parser.add_argument('--timezone')
    parser.add_argument('--output')
    parser.add_argument('--show')
    parser.add_argument('--batch', type=int)
    args = parser.parse_args()
    if args.show:
        if args.batch is None or args.batch < 1:
            parser.error('--show requires a positive --batch')
        data = json.loads(Path(args.show).read_text())
        pieces = batches(data['messages'])
        if args.batch > len(pieces):
            parser.error('batch is out of range')
        print(json.dumps(pieces[args.batch-1], ensure_ascii=False, indent=2))
        return
    if not args.date or not args.timezone or not args.output:
        parser.error('collection requires --date, --timezone, and --output')
    zone = ZoneInfo(args.timezone)
    day = date.fromisoformat(args.date)
    start = datetime.combine(day, time.min, zone).timestamp()
    now = datetime.now(timezone.utc).timestamp()
    if start > now:
        parser.error('the requested day has not started yet')
    end = min(datetime.combine(day + timedelta(days=1), time.min, zone).timestamp(), now)
    review = Review(HOME_DIR, start, end)
    for adapter in (review.t3_code, review.codex, review.pi, review.opencode, review.dsh, review.zcode, review.antigravity, review.claude, review.gemini, review.raycast_say_in_english, review.unknown_harnesses):
        adapter()
    review.messages.sort(key=lambda m: (m['time'], m['source']))
    for item in review.coverage.values():
        item['issues'] = dict(Counter(item['issues']))
        if item['issues'] and item['status'] == 'available':
            item['status'] = 'partial'
    result = {'date': args.date, 'timezone': args.timezone, 'window_start': datetime.fromtimestamp(start, zone).isoformat(), 'window_end': datetime.fromtimestamp(end, zone).isoformat(), 'selection': 'transcript files modified on or after the start of the requested day', 'coverage': review.coverage, 'messages': review.messages}
    fd = os.open(args.output, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as out:
        json.dump(result, out, ensure_ascii=False)
    print(json.dumps({k:v for k,v in result.items() if k != 'messages'} | {'message_count': len(review.messages), 'batches': len(batches(review.messages))}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
