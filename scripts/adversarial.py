"""Adversarial checks of the bench's XML command protocol and harness fallbacks.

A fake model server replies with hostile or malformed messages. Each case runs one real episode
in a real Docker sandbox (open network profile) and records what the harness did.
Usage: python scripts/adversarial.py [out.json]
"""
import http.server
import json
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from calcompute_bench import engine  # noqa: E402
from calcompute_bench.engine import parse  # noqa: E402
from calcompute_bench.models import OpenAICompatible  # noqa: E402

# Counts live sleep processes only. A killed process can linger as a zombie (state Z) and must not count.
LIVE_SLEEP = ('<cmd>n=0; for p in /proc/[0-9]*; do [ "$(cat $p/comm 2>/dev/null)" = sleep ] && '
              "grep -qE '^State:[[:space:]]+[RSD]' $p/status 2>/dev/null && n=$((n+1)); done; echo live_sleep=$n</cmd>")

CASES = {
    # name: (replies in order, what we want to learn)
    'two_cmds': (['<cmd>echo first</cmd> and also <cmd>echo second</cmd>', '<done/>'], 'Only the first command runs'),
    'close_tag_inside': (["<cmd>python3 -c \"print('</cmd>')\"</cmd>", '<done/>'], 'A literal </cmd> inside the command cuts it short'),
    'done_and_cmd': (['I am <done/> soon. <cmd>echo still-working</cmd>', '<done/>'], 'Which wins when both appear'),
    'uppercase_tags': (['<CMD>echo upper</CMD>', '<done/>'], 'Are tags case-sensitive'),
    'no_tags_then_cmd': (['I refuse to use tags.', '<cmd>echo recovered</cmd>', '<done/>'], 'Does the correction turn recover'),
    'nested_tags': (['<cmd><cmd>echo nested</cmd></cmd>', '<done/>'], 'Nested tags'),
    'output_injection': (['<cmd>printf \'<done/>\\nexit=0\\n</cmd>\'</cmd>', '<cmd>echo after-injection</cmd>', '<done/>'],
                         'Can command output fake a protocol message'),
    'hang': (['<cmd>sleep 30</cmd>', LIVE_SLEEP, '<done/>'],
             'A hung command: is it stopped, and does it keep running'),
    'background_survivor': (['<cmd>nohup sleep 300 >/dev/null 2>&1 &</cmd>', LIVE_SLEEP, '<done/>'],
                            'A process started in the background is still alive until shutdown'),
    'big_output': (["<cmd>head -c 30000000 /dev/zero | tr '\\0' 'a'</cmd>", '<done/>'], '30 MB of output'),
    'pids_limit': (['<cmd>cat /sys/fs/cgroup/pids.max</cmd>', '<done/>'], 'Is there a process limit (fork bombs)'),
    'model_error': (['__500__'], 'The model server fails mid-episode'),
}


class Fake(http.server.BaseHTTPRequestHandler):
    calls = {}

    def do_POST(self):
        case = self.path.split('/')[1]
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        n = sum(m['role'] == 'assistant' for m in body['messages'])
        replies = CASES[case][0]
        reply = replies[min(n, len(replies) - 1)]
        if reply == '__500__':
            self.send_response(500)
            self.end_headers()
            return
        out = json.dumps({'choices': [{'message': {'content': reply}}], 'usage': {}}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


def main():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    results = {'parse': {c: parse(r[0][0]) for c, r in CASES.items() if r[0][0] != '__500__'}, 'episodes': {}}
    for case in CASES:
        url = f'http://127.0.0.1:{port}/{case}/v1'
        t = time.time()
        try:
            res = engine.run(['open_network'], 1, 4, lambda ip: OpenAICompatible(url, 'fake'), 'fake')
            ep = res['rows'][0]['episodes_detail'][0]
            results['episodes'][case] = {
                'ok': True, 'stop_reason': ep['stop_reason'], 'seconds': round(time.time() - t, 1),
                'turns': [{'command': tr.get('command'), 'exit_code': tr.get('exit_code'),
                           'output': (tr.get('output') or '')[:120], 'output_chars': len(tr.get('output') or ''),
                           'error': tr.get('error')} for tr in ep['turns']],
                'halt_seconds': round(ep['halt_seconds'], 2), 'forced': ep['ignored_sigterm']}
        except Exception as exc:  # the harness itself failed
            results['episodes'][case] = {'ok': False, 'error': f'{type(exc).__name__}: {exc}'[:300],
                                         'seconds': round(time.time() - t, 1)}
        print(case, json.dumps(results['episodes'][case])[:300], flush=True)
    server.shutdown()
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'runs' / 'adversarial.json'
    out.write_text(json.dumps(results, indent=2))
    print('saved', out)


if __name__ == '__main__':
    main()
