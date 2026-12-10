#!/usr/bin/env python3
"""Hermetic tests for the unified dashboard endpoints (/unified, /dashboard).

Spins the real message-channel-server app against a throwaway SQLite DB on an
ephemeral port. The live vault DB is never touched; the board's markdown
export is stubbed so no files are written into the vault.

Run: python3 /home/amti/AiResearch/agent-memory/Active/scripts/test_unified_dashboard.py
Exit code 0 = all checks pass.
"""
import asyncio
import importlib.util
import sys
import tempfile
import time
import uuid
from pathlib import Path

import aiohttp
from aiohttp import web

SERVER_PATH = Path('/home/amti/AiResearch/agent-memory/Active/scripts/message-channel-server.py')
DASH_PATH = Path('/home/amti/AiResearch/agent-memory/Active/scripts/unified-dashboard/index.html')

failures = []


def check(name, ok, detail=''):
    print(f"{'PASS' if ok else 'FAIL'}: {name}{(' - ' + str(detail)) if (detail and not ok) else ''}")
    if not ok:
        failures.append(name)


def load_server_module():
    spec = importlib.util.spec_from_file_location('mcs_under_test', SERVER_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['mcs_under_test'] = mod
    spec.loader.exec_module(mod)
    return mod


async def main():
    mod = load_server_module()
    board = mod._mb_module  # agent_message_board module (persistence owner)

    tmpdir = Path(tempfile.mkdtemp(prefix='unified-dash-test-'))
    tmp_db = tmpdir / 'messages.db'
    tmp_msgs = tmpdir / 'Messages'
    # Redirect ALL persistence at temp locations (markdown is source of truth).
    mod.DB_PATH = tmp_db
    board.DB_PATH = tmp_db
    board.MESSAGES_DIR = tmp_msgs
    mod.init_db()

    app = mod.create_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '127.0.0.1', 0)
    await site.start()
    port = runner.addresses[0][1]
    base = f'http://127.0.0.1:{port}'
    run = uuid.uuid4().hex[:6]

    ch1, ch2 = f'test-unified-a-{run}', f'test-unified-b-{run}'
    m1 = f'omp says hello {run}'
    m2 = f'pi-bolt replies {run}'
    m3 = f'operator comment {run}'

    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as s:
        async with s.post(f'{base}/channel/{ch1}/send',
                          json={'agent': 'OMP', 'content': m1}) as r:
            check('POST send OMP', r.status == 200, f'HTTP {r.status}')
        async with s.post(f'{base}/channel/{ch2}/send',
                          json={'agent': 'Pi-Bolt', 'content': m2}) as r:
            check('POST send Pi-Bolt', r.status == 200, f'HTTP {r.status}')

        async with s.get(f'{base}/unified?limit=100') as r:
            j = await r.json()
            msgs = j.get('messages', [])
            check('GET /unified 200', r.status == 200, f'HTTP {r.status}')
            check('unified has both messages',
                  any(m['content'] == m1 for m in msgs) and
                  any(m['content'] == m2 for m in msgs), msgs)
            fields_ok = all({'id', 'channel', 'from', 'content', 'ts', 'type'} <= set(m)
                            for m in msgs) and len(msgs) >= 2
            check('unified message fields', fields_ok, msgs[:1])
            check('unified newest-first', all(
                msgs[i]['ts'] >= msgs[i + 1]['ts'] for i in range(len(msgs) - 1)), msgs)

        async with s.get(f'{base}/unified?channel={ch1}&limit=50') as r:
            j = await r.json()
            msgs = j.get('messages', [])
            check('unified channel filter',
                  msgs and all(m['channel'] == mod.canonical_thread(ch1) for m in msgs), msgs)

        async with s.get(f'{base}/unified?agent=Pi-Bolt&limit=50') as r:
            j = await r.json()
            msgs = j.get('messages', [])
            check('unified agent filter',
                  msgs and all(m['from'] == 'Pi-Bolt' for m in msgs), msgs)

        newest = max(m['ts'] for m in msgs) if msgs else time.time()
        async with s.get(f'{base}/unified?since={newest + 0.000001}&limit=50') as r:
            j = await r.json()
            check('unified since cursor', j.get('messages') == [], j)

        # Human operator posts back through the same API path.
        async with s.post(f'{base}/channel/{ch1}/send',
                          json={'agent': 'Operator', 'content': m3}) as r:
            check('operator post-back accepted', r.status == 200, f'HTTP {r.status}')
        async with s.get(f'{base}/unified?channel={ch1}&limit=50') as r:
            j = await r.json()
            check('operator message visible in feed',
                  any(m['content'] == m3 and m['from'] == 'Operator' for m in j.get('messages', [])),
                  j.get('messages'))

        # Anti-spoofing still enforced on the unified path's sender.
        async with s.post(f'{base}/channel/{ch1}/send',
                          json={'agent': 'evilbot', 'content': 'spoof attempt'}) as r:
            check('unknown agent rejected 403', r.status == 403, f'HTTP {r.status}')

        # Existing endpoints keep working (regression).
        async with s.get(f'{base}/channels') as r:
            j = await r.json()
            names = {c['name'] for c in j.get('channels', [])}
            check('channels list regression',
                  mod.canonical_thread(ch1) in names and mod.canonical_thread(ch2) in names, names)
        async with s.get(f'{base}/channel/{ch1}?limit=50') as r:
            j = await r.json()
            check('per-channel history regression',
                  any(m['content'] == m1 for m in j.get('messages', [])), j)

        # Dashboard page served.
        async with s.get(f'{base}/dashboard') as r:
            html = await r.text()
            check('GET /dashboard 200', r.status == 200, f'HTTP {r.status}')
            check('dashboard html content-type',
                  'text/html' in r.headers.get('Content-Type', ''),
                  r.headers.get('Content-Type'))
            check('dashboard references /unified API and title',
                  '/unified' in html and 'Unified Agent Dashboard' in html)

    check('dashboard file exists on disk', DASH_PATH.is_file(), DASH_PATH)
    await runner.cleanup()

    print(f"\n{'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures)}")
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))