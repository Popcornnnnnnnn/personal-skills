#!/usr/bin/env python3
"""Read-only Notion REST fallback helper (get, children, query) with strict credential and origin safety."""
import argparse
import getpass
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import uuid

TOKEN_FILE = Path.home() / '.config/notion-api/token'
API_ORIGIN = 'https://api.notion.com/v1/'
API_VERSION = '2026-03-11'
TIMEOUT_SECONDS = 20
DEFAULT_PAGE_SIZE = 100
DEFAULT_MAX_PAGES = 10


class Failure(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message
        super().__init__(message)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def notion_id(value):
    if not isinstance(value, str) or not value.strip():
        raise Failure('invalid_target', 'Supply a Notion HTTPS URL or UUID.')
    value = value.strip()
    try:
        return str(uuid.UUID(value))
    except ValueError:
        try:
            parsed = urlsplit(value)
            port = parsed.port
        except ValueError:
            raise Failure('invalid_target', 'Supply a valid Notion HTTPS URL or UUID.')
        if (
            parsed.scheme != 'https'
            or not parsed.hostname
            or not (
                parsed.hostname in ('notion.so', 'www.notion.so', 'notion.com', 'www.notion.com', 'app.notion.com')
                or parsed.hostname.endswith('.notion.site')
            )
            or parsed.username
            or parsed.password
            or port not in (None, 443)
        ):
            raise Failure('invalid_target', 'Supply a Notion HTTPS URL or UUID.')
        match = re.search(r'([0-9a-fA-F]{32}|[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})/?$', parsed.path)
        if not match:
            raise Failure('invalid_target', 'No Notion UUID was found in the URL path.')
        return str(uuid.UUID(match.group(1)))


def credential():
    try:
        fd = os.open(TOKEN_FILE, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, encoding='utf-8') as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
                raise Failure('unsafe_credential_file', 'The token file must be owned by you with mode 600.')
            token = handle.read(4097).strip()
    except FileNotFoundError:
        raise Failure('setup_required', 'Run notion_api.py setup in your own terminal. Do not paste a token into chat.')
    except OSError:
        raise Failure('unsafe_credential_file', 'Could not safely open the token file. Run setup again.')
    if not token or len(token) > 4096 or any(c.isspace() for c in token):
        raise Failure('invalid_credential', 'Run setup again with a valid Notion API token.')
    return token


def api(method, path, body=None, token=None):
    if method not in ('GET', 'POST'):
        raise Failure('read_only_violation', 'This helper only allows read-only GET and query POST requests.')
    if path.startswith(('http://', 'https://', '/')) or '..' in path:
        raise Failure('invalid_path', 'Relative Notion API path required.')
    token = token if token is not None else credential()
    headers = {
        'Authorization': 'Bearer ' + token,
        'Notion-Version': API_VERSION,
    }
    data = None
    if body is not None:
        headers['Content-Type'] = 'application/json'
        data = json.dumps(body).encode('utf-8')
    request = Request(API_ORIGIN + path, data=data, headers=headers, method=method)
    try:
        with build_opener(NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
            result = json.loads(response.read().decode('utf-8'))
            if not isinstance(result, dict):
                raise ValueError('Unexpected response')
            return result
    except HTTPError as error:
        if 300 <= error.code < 400:
            raise Failure('redirect_rejected', 'Notion API redirects are rejected for credential safety.')
        messages = {
            401: 'Notion API token was rejected, expired, or revoked. Run setup again.',
            403: 'The token or its owner lacks permission. Check Notion API capability and account access.',
            404: 'Target unavailable. Check the UUID, resource type, workspace, and token owner permissions.',
            429: 'Notion rate limit reached. Wait before retrying.',
        }
        raise Failure('http_' + str(error.code), messages.get(error.code, f'Notion rejected the request (HTTP {error.code}).'))
    except (URLError, TimeoutError, ValueError, OSError):
        raise Failure('read_failed', 'Could not read Notion. Check connectivity and try again.')


def validate_page_limits(page_size, max_pages):
    if page_size < 1 or page_size > 100:
        raise Failure('invalid_arguments', '--page-size must be between 1 and 100.')
    if max_pages < 1 or max_pages > 100:
        raise Failure('invalid_arguments', '--max-pages must be between 1 and 100.')


def get_resource(target, kind='page'):
    endpoints = {
        'page': 'pages/',
        'database': 'databases/',
        'data-source': 'data_sources/',
    }
    if kind not in endpoints:
        raise Failure('invalid_arguments', 'kind must be page, database, or data-source.')
    identifier = notion_id(target)
    return api('GET', endpoints[kind] + identifier)


def list_children(target, page_size=DEFAULT_PAGE_SIZE, max_pages=DEFAULT_MAX_PAGES, start_cursor=None):
    validate_page_limits(page_size, max_pages)
    identifier = notion_id(target)
    results = []
    cursor = start_cursor
    has_more = False
    pages_fetched = 0
    for _ in range(max_pages):
        params = {'page_size': page_size}
        if cursor:
            params['start_cursor'] = cursor
        payload = api('GET', f'blocks/{identifier}/children?{urlencode(params)}')
        batch = payload.get('results')
        if not isinstance(batch, list):
            raise Failure('unexpected_response', 'Notion did not return a child block list.')
        results.extend(batch)
        pages_fetched += 1
        has_more = bool(payload.get('has_more'))
        cursor = payload.get('next_cursor')
        if not has_more or not cursor:
            break
    return {
        'block_id': identifier,
        'results': results,
        'count': len(results),
        'pages_fetched': pages_fetched,
        'has_more': has_more,
        'next_cursor': cursor if has_more else None,
    }


def query_collection(
    target,
    kind='data-source',
    filter_obj=None,
    sorts_list=None,
    page_size=DEFAULT_PAGE_SIZE,
    max_pages=DEFAULT_MAX_PAGES,
    start_cursor=None,
):
    validate_page_limits(page_size, max_pages)
    if kind not in ('data-source', 'database'):
        raise Failure('invalid_arguments', 'kind must be data-source or database.')
    if filter_obj is not None and not isinstance(filter_obj, dict):
        raise Failure('invalid_arguments', '--filter-json must decode to a JSON object.')
    if sorts_list is not None and not isinstance(sorts_list, list):
        raise Failure('invalid_arguments', '--sorts-json must decode to a JSON array.')
    identifier = notion_id(target)
    endpoint = f'data_sources/{identifier}/query' if kind == 'data-source' else f'databases/{identifier}/query'
    results = []
    cursor = start_cursor
    has_more = False
    pages_fetched = 0
    for _ in range(max_pages):
        body = {'page_size': page_size}
        if filter_obj is not None:
            body['filter'] = filter_obj
        if sorts_list is not None:
            body['sorts'] = sorts_list
        if cursor:
            body['start_cursor'] = cursor
        payload = api('POST', endpoint, body=body)
        batch = payload.get('results')
        if not isinstance(batch, list):
            raise Failure('unexpected_response', 'Notion did not return query results.')
        results.extend(batch)
        pages_fetched += 1
        has_more = bool(payload.get('has_more'))
        cursor = payload.get('next_cursor')
        if not has_more or not cursor:
            break
    return {
        'target_id': identifier,
        'kind': kind,
        'results': results,
        'count': len(results),
        'pages_fetched': pages_fetched,
        'has_more': has_more,
        'next_cursor': cursor if has_more else None,
    }


def setup():
    if not sys.stdin.isatty():
        raise Failure('terminal_required', 'Run setup in your own interactive terminal; input is hidden.')
    print('Provide a read-authorized Notion API token (separate from notion-trash credentials).')
    token = getpass.getpass('Notion API token (hidden): ').strip()
    if not token or len(token) > 4096 or any(c.isspace() for c in token):
        raise Failure('invalid_credential', 'The token is empty or malformed. Nothing was saved.')
    api('GET', 'users/me', token=token)
    directory = TOKEN_FILE.parent
    if directory.is_symlink():
        raise Failure('unsafe_credential_directory', 'The credential directory must not be a symbolic link.')
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if directory.stat().st_uid != os.getuid():
        raise Failure('unsafe_credential_directory', 'The credential directory must be owned by you.')
    directory.chmod(0o700)
    fd, temporary = tempfile.mkstemp(dir=directory, prefix='.token-')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(token + '\n')
        os.replace(temporary, TOKEN_FILE)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {'credential_validated': True, 'saved': True, 'next_step': 'Run get, children, or query on an authorized target.'}


def parse_json_arg(raw, label):
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        raise Failure('invalid_arguments', f'{label} must be valid JSON.')


def build_parser():
    parser = argparse.ArgumentParser(
        description='Read-only Notion REST fallback helper (get, children, query). Does not perform writes.',
        epilog='Token file: ~/.config/notion-api/token (mode 600, separate from notion-trash). Fixed origin: https://api.notion.com/v1/.',
    )
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('setup', help='Validate and save a Notion API token from a hidden terminal prompt.')

    p_get = sub.add_parser('get', help='Fetch metadata/properties for one Notion page, database, or data source.')
    p_get.add_argument('target', help='Explicit Notion HTTPS URL or UUID.')
    p_get.add_argument('--kind', choices=('page', 'database', 'data-source'), default='page')

    p_children = sub.add_parser('children', help='List child blocks of a Notion page or block with bounded pagination.')
    p_children.add_argument('target', help='Explicit Notion page/block HTTPS URL or UUID.')
    p_children.add_argument('--page-size', type=int, default=DEFAULT_PAGE_SIZE)
    p_children.add_argument('--max-pages', type=int, default=DEFAULT_MAX_PAGES)
    p_children.add_argument('--start-cursor', default=None)

    p_query = sub.add_parser('query', help='Query a Notion data source or database with bounded pagination.')
    p_query.add_argument('target', help='Explicit Notion data source or database HTTPS URL or UUID.')
    p_query.add_argument('--kind', choices=('data-source', 'database'), default='data-source')
    p_query.add_argument('--filter-json', default=None, help='Optional Notion filter JSON object.')
    p_query.add_argument('--sorts-json', default=None, help='Optional Notion sorts JSON array.')
    p_query.add_argument('--page-size', type=int, default=DEFAULT_PAGE_SIZE)
    p_query.add_argument('--max-pages', type=int, default=DEFAULT_MAX_PAGES)
    p_query.add_argument('--start-cursor', default=None)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == 'setup':
            result = setup()
        elif args.command == 'get':
            result = get_resource(args.target, kind=args.kind)
        elif args.command == 'children':
            result = list_children(
                args.target,
                page_size=args.page_size,
                max_pages=args.max_pages,
                start_cursor=args.start_cursor,
            )
        else:
            result = query_collection(
                args.target,
                kind=args.kind,
                filter_obj=parse_json_arg(args.filter_json, '--filter-json'),
                sorts_list=parse_json_arg(args.sorts_json, '--sorts-json'),
                page_size=args.page_size,
                max_pages=args.max_pages,
                start_cursor=args.start_cursor,
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (Failure, KeyboardInterrupt) as error:
        value = {'error': error.code, 'message': error.message} if isinstance(error, Failure) else {'error': 'cancelled', 'message': 'Cancelled.'}
        print(json.dumps(value), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
