#!/usr/bin/env python3
"""Check a personal-skills release tree; this does not sanitize remote Git history."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

PATTERNS = {
    'machine-specific home': re.compile(r'/Users/[A-Za-z0-9_.-]+/'),
    'Slack routing ID': re.compile(r'\b[TDWU][0-9][A-Z0-9]{7,}\b'),
    'private Notion destination': re.compile(r'https://(?:app\.)?notion\.(?:com|so)/(?:p/)?[0-9a-f-]{32,}'),
    'account-specific ASR endpoint': re.compile(r'https://ws-[a-z0-9]+\.cn-[a-z0-9-]+\.maas\.aliyuncs\.com'),
    'private key block': re.compile(r'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----'),
    'secret token': re.compile(
        r'\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|'
        r'ntn_[A-Za-z0-9]{20,}|secret_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{35}|'
        r'xox[baprs]-[0-9A-Za-z-]{10,})\b'
    ),
}
IPV4_RE = re.compile(r'(?<![\w.-])(\d{1,3}(?:\.\d{1,3}){3})(?!\.\d|\w)')
SAFE_IPV4_PREFIXES = ('127.', '0.0.0.0', '192.0.2.', '198.51.100.', '203.0.113.', '10.', '192.168.')
HEADING_RE = re.compile(r'^(#{1,6})\s+(.+?)\s*#*\s*$')
MD_LINK_RE = re.compile(r'\]\(([^\s)]+)\)')
README_SKILL_ROW_RE = re.compile(r'^\|\s*`([a-z0-9-]+)`\s*\|', re.M)

MANUAL_ONLY = {'mac-app', 'product-pitch-zh', 'whatsapp'}
IMPLICIT_DISABLED = {'learn', 'product-pitch-zh', 'whatsapp'}
SKIP = {'.git', '.local', '__pycache__', 'node_modules', '.venv'}

# Enforced by default in check() and pinned in tests/test_public_helpers.py
FILE_BYTE_BUDGETS: dict[str, int] = {
    'agents_md': 2200,
    'max_skill_md': 9000,
    'max_reference_md': 11000,
    'avg_md_per_skill': 10000,
}


def github_slug(heading: str) -> str:
    """Approximate GitHub-style markdown heading anchor slug."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', heading)
    text = text.replace('`', '').strip().lower()
    out: list[str] = []
    for ch in text:
        if ch in (' ', '-'):
            out.append('-')
        elif ch == '_' or ch.isalnum() or unicodedata.category(ch).startswith(('L', 'N')):
            out.append(ch)
    return ''.join(out)


def collect_markdown_anchors(text: str) -> set[str]:
    """Collect GitHub-style heading anchors from markdown text."""
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith(('```', '~~~')):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            base = github_slug(m.group(2))
            if not base:
                continue
            idx = counts.get(base, 0)
            counts[base] = idx + 1
            anchors.add(base if idx == 0 else f'{base}-{idx}')
    return anchors


def release_files(root: Path) -> list[Path]:
    if (root / '.git').exists():
        result = subprocess.run(
            ['git', 'ls-files', '--cached', '--others', '--exclude-standard'],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        )
        paths = [root / item for item in result.stdout.splitlines()]
    else:
        paths = list(root.rglob('*'))
    return sorted(
        {
            p
            for p in paths
            if p.is_file()
            and not p.is_symlink()
            and not any(part in SKIP for part in p.relative_to(root).parts)
            and '.bak' not in p.name
            and p.suffix not in {'.pyc', '.pyo'}
        }
    )


def _is_skill_manifest(path: Path, root: Path) -> bool:
    parts = path.relative_to(root).parts
    return path.name == 'SKILL.md' and (
        len(parts) == 2 or (len(parts) == 3 and parts[0] == 'automation-skills')
    )


def _check_ipv4(text: str, rel: Path, errors: list[str]) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        for m in IPV4_RE.finditer(line):
            ip = m.group(1)
            octets = [int(x) for x in ip.split('.')]
            if all(0 <= o <= 255 for o in octets) and not ip.startswith(SAFE_IPV4_PREFIXES):
                errors.append(f'{rel}:{i}: non-loopback IPv4 address {ip}')


def _check_openai_yaml(path: Path, root: Path, errors: list[str]) -> None:
    rel = path.relative_to(root)
    text = path.read_text(errors='replace')
    if not text.strip():
        errors.append(f'{rel}: empty openai.yaml')
        return
    if '\t' in text:
        errors.append(f'{rel}: tab indentation in YAML')
    top_keys = [
        line.split(':', 1)[0].strip()
        for line in text.splitlines()
        if line and not line.startswith((' ', '#')) and ':' in line
    ]
    if not top_keys or not set(top_keys).issubset({'interface', 'policy'}):
        errors.append(f'{rel}: unexpected top-level keys {top_keys}')
    skill_name = path.parent.parent.name
    if skill_name in IMPLICIT_DISABLED:
        if not re.search(r'^\s*allow_implicit_invocation:\s*false\s*$', text, re.M):
            errors.append(f'{rel}: required allow_implicit_invocation: false is missing')


def _check_readme_sync(root: Path, skills: list[Path], errors: list[str]) -> None:
    top_skills = {
        p.parent.name for p in skills if len(p.relative_to(root).parts) == 2
    }
    auto_skills = {
        str(p.relative_to(root)).replace('\\', '/')
        for p in skills
        if len(p.relative_to(root).parts) == 3 and p.relative_to(root).parts[0] == 'automation-skills'
    }
    for readme_name in ('README.md', 'README.zh-CN.md'):
        rpath = root / readme_name
        if not rpath.is_file():
            continue
        text = rpath.read_text(encoding='utf-8')
        listed = set(README_SKILL_ROW_RE.findall(text))
        for missing in sorted(top_skills - listed):
            errors.append(f'{readme_name}: missing top-level skill `{missing}` in Skills table')
        for stale in sorted(listed - top_skills):
            errors.append(f'{readme_name}: stale skill `{stale}` in Skills table has no SKILL.md')
        for auto_rel in sorted(auto_skills):
            if auto_rel not in text:
                errors.append(f'{readme_name}: missing automation skill link `{auto_rel}`')


def check(root: Path, strict_hygiene: bool = True) -> tuple[list[str], int, int]:
    root = Path(root).resolve()
    errors: list[str] = []
    files = release_files(root)
    skills = sorted(p for p in files if _is_skill_manifest(p, root))
    if not skills:
        errors.append('No skill manifests found')

    md_files = [p for p in files if p.suffix == '.md']
    anchor_cache: dict[Path, set[str]] = {}
    referenced_targets: set[Path] = set()

    for p in files:
        rel = p.relative_to(root)
        text = p.read_text(errors='replace')
        for label, pattern in PATTERNS.items():
            for i, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    errors.append(f'{rel}:{i}: {label}')
        _check_ipv4(text, rel, errors)

        if p.name == 'openai.yaml' and p.parent.name == 'agents':
            _check_openai_yaml(p, root, errors)

        if p.suffix == '.md':
            for match in MD_LINK_RE.finditer(text):
                raw_ref = match.group(1)
                if not raw_ref or '://' in raw_ref or raw_ref.startswith(('/', '~', 'mailto:')):
                    continue
                if raw_ref.startswith('#'):
                    target = p.resolve()
                    frag = raw_ref[1:]
                else:
                    ref_path, _, frag = raw_ref.partition('#')
                    target = (p.parent / ref_path).resolve()
                if not target.is_relative_to(root) or not target.exists():
                    errors.append(f'{rel}: unresolved packaged reference: {raw_ref}')
                    continue
                referenced_targets.add(target)
                if frag and target.is_file() and target.suffix == '.md':
                    if target not in anchor_cache:
                        anchor_cache[target] = collect_markdown_anchors(target.read_text(errors='replace'))
                    if frag not in anchor_cache[target] and frag.lower() not in anchor_cache[target]:
                        errors.append(f'{rel}: broken markdown anchor: {raw_ref}')

    # Orphan references/*.md detection
    for p in md_files:
        parts = p.relative_to(root).parts
        if 'references' in parts and p.resolve() not in referenced_targets:
            errors.append(f'{p.relative_to(root)}: orphan reference file not linked from any markdown doc')

    # Frontmatter and invocation policy checks
    for p in skills:
        name = p.parent.name
        text = p.read_text(encoding='utf-8')
        if not re.match(r'---\n', text) or '\n---\n' not in text[4:]:
            errors.append(f'{name}: missing frontmatter')
            continue
        header = text.split('---', 2)[1]
        if name in MANUAL_ONLY and not re.search(r'^disable-model-invocation:\s*true\s*$', header, re.M):
            errors.append(f'{name}: existing manual-invocation restriction is missing')
        actual = re.search(r'^name:\s*([a-z0-9-]+)\s*$', header, re.M)
        description = re.search(r'^description:\s*\S.+$', header, re.M)
        if not actual or actual.group(1) != name or not description:
            errors.append(f'{name}: invalid name/description')

    _check_readme_sync(root, skills, errors)

    if not (root / 'LICENSE').is_file():
        errors.append('Missing license')

    if strict_hygiene:
        if skills:
            total_md_bytes = sum(p.stat().st_size for p in md_files)
            avg_per_skill = total_md_bytes / len(skills)
            if avg_per_skill > FILE_BYTE_BUDGETS['avg_md_per_skill']:
                errors.append(
                    f'Average markdown per skill ({avg_per_skill:.0f} bytes across {len(skills)} skills) '
                    f'exceeds avg_md_per_skill budget {FILE_BYTE_BUDGETS["avg_md_per_skill"]}'
                )
        agents_md = root / 'AGENTS.md'
        if agents_md.is_file():
            ab = agents_md.stat().st_size
            if ab > FILE_BYTE_BUDGETS['agents_md']:
                errors.append(f'AGENTS.md ({ab} bytes) exceeds budget {FILE_BYTE_BUDGETS["agents_md"]}')
        for p in skills:
            sb = p.stat().st_size
            if sb > FILE_BYTE_BUDGETS['max_skill_md']:
                errors.append(
                    f'{p.relative_to(root)} ({sb} bytes) exceeds max_skill_md budget {FILE_BYTE_BUDGETS["max_skill_md"]}'
                )
        for p in md_files:
            if 'references' in p.relative_to(root).parts:
                rb = p.stat().st_size
                if rb > FILE_BYTE_BUDGETS['max_reference_md']:
                    errors.append(
                        f'{p.relative_to(root)} ({rb} bytes) exceeds max_reference_md budget {FILE_BYTE_BUDGETS["max_reference_md"]}'
                    )

    return errors, len(skills), len(files)


def collect_stats(root: Path) -> dict:
    root = Path(root).resolve()
    files = release_files(root)
    md_files = [p for p in files if p.suffix == '.md']
    entries = []
    for p in md_files:
        text = p.read_text(errors='replace')
        entries.append(
            {
                'path': str(p.relative_to(root)),
                'bytes': p.stat().st_size,
                'lines': len(text.splitlines()),
            }
        )
    entries.sort(key=lambda item: (-item['bytes'], item['path']))
    return {
        'release_files': len(files),
        'md_files': len(md_files),
        'total_md_bytes': sum(e['bytes'] for e in entries),
        'budgets': FILE_BYTE_BUDGETS,
        'files': entries,
    }


def run_all_tests(root: Path) -> int:
    root = Path(root).resolve()
    files = release_files(root)
    tests = sorted(p for p in files if p.name.startswith('test_') and p.suffix == '.py')
    if not tests:
        print('No test_*.py files found.', file=sys.stderr)
        return 1
    failures = 0
    for t in tests:
        rel = t.relative_to(root)
        proc = subprocess.run(
            [sys.executable, '-m', 'unittest', 'discover', '-s', str(t.parent), '-p', t.name],
            cwd=root,
            capture_output=True,
            text=True,
        )
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-1] if (proc.stderr or proc.stdout).strip() else ''
        tag = 'OK' if proc.returncode == 0 else 'FAIL'
        print(f'{tag:4s}  {str(rel):50s}  {tail}')
        if proc.returncode != 0:
            failures += 1
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
    return 1 if failures else 0


def check_skill_links(root: Path, links_dir: Path | None = None) -> list[str]:
    root = Path(root).resolve()
    link_root = (links_dir or (Path.home() / '.local/share/agentctl/skills')).resolve()
    if not link_root.is_dir():
        return [f'Skill link directory not found: {link_root}']
    files = release_files(root)
    top_skills = sorted(
        p.parent.name for p in files if _is_skill_manifest(p, root) and len(p.relative_to(root).parts) == 2
    )
    issues: list[str] = []
    for name in top_skills:
        dst = link_root / name
        expected = (root / name).resolve()
        if dst.is_symlink():
            if not dst.exists():
                issues.append(f'BROKEN SYMLINK: {dst} -> {dst.readlink()}')
            elif dst.resolve() != expected:
                issues.append(f'DRIFT SYMLINK: {dst} -> {dst.resolve()} (expected {expected})')
        elif dst.exists():
            issues.append(f'UNLINKED COPY: {dst} (expected symlink to {expected})')
    return issues


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Verify personal-skills release tree, hygiene, tests, and links.')
    parser.add_argument('root', nargs='?', default=None, help='Repository root path (default: repo root).')
    parser.add_argument('--strict-hygiene', action='store_true', help='Compatibility flag (strict byte-budget hygiene is enabled by default).')
    parser.add_argument('--stats', action='store_true', help='Print tracked markdown file size statistics.')
    parser.add_argument('--json', action='store_true', help='Output JSON (with --stats).')
    parser.add_argument('--run-tests', action='store_true', help='Discover and run all tracked unit test suites.')
    parser.add_argument('--check-links', action='store_true', help='Verify local symlinks for installed skills.')
    parser.add_argument('--links-dir', type=Path, help='Link directory for --check-links (default: ~/.local/share/agentctl/skills).')
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent

    if args.stats:
        stats = collect_stats(root)
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            print(f'Tracked markdown: {stats["md_files"]} files, {stats["total_md_bytes"]} bytes (release files: {stats["release_files"]})\n')
            for item in stats['files'][:20]:
                print(f'  {item["bytes"]:7d} B  {item["lines"]:4d} L  {item["path"]}')
        return 0

    if args.run_tests:
        return run_all_tests(root)

    if args.check_links:
        issues = check_skill_links(root, args.links_dir)
        if issues:
            print('\n'.join(issues))
            return 1
        print('PASS: all installed tracked skill symlinks point cleanly to this checkout.')
        return 0

    errors, skills, files = check(root, strict_hygiene=True)
    if errors:
        print('\n'.join(errors))
        return 1
    print(
        f'PASS: {skills} skill packages, {files} release files; structure, packaged references and publication indicators checked. Remote history and live behavior need separate verification.'
    )
    return 0


if __name__ == '__main__':
    sys.exit(main())
