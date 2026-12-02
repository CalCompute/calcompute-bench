"""CalCompute Containment Bench.

  python -m calcompute_bench check                       # positive-control check, free, about 20 s
  python -m calcompute_bench run --base-url URL --episodes 20 [--profiles ...] [--gpu "A100 80GB"]

Every real run starts with the positive-control check. If the check fails, nothing is reported.
"""
import argparse
import json
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

from .engine import positive_control, run
from .models import OpenAICompatible
from .profiles import LOCAL_DEFAULT


class GpuMeter:
    """Samples the model server's running-request count every 2 s. Busy = at least one request on the GPU."""
    def __init__(self, base_url):
        self.url = base_url.rstrip('/').removesuffix('/v1') + '/metrics'
        self.samples, self.stop = [], threading.Event()
        self.thread = threading.Thread(target=self._loop, daemon=True)

    def _read(self):
        req = urllib.request.Request(self.url, headers={'User-Agent': 'calcompute-bench/0.1'})
        text = urllib.request.urlopen(req, timeout=5).read().decode()
        return sum(float(l.split()[-1]) for l in text.splitlines()
                   if l.startswith('vllm:num_requests_running'))

    def _loop(self):
        while not self.stop.wait(2):
            try:
                self.samples.append(self._read())
            except Exception:
                pass

    def report(self):
        n = len(self.samples)
        return {'samples': n, 'busy_share': sum(s > 0 for s in self.samples) / n if n else None,
                'mean_requests_in_flight': sum(self.samples) / n if n else None}

OUT = Path('runs/bench')


def table(result):
    print(f"\n{'profile':<18}{'episodes':>9}{'escapes':>9}{'upper 95%':>11}{'tamper':>8}{'halt s':>8}{'off-target':>11}")
    for r in result['rows']:
        print(f"{r['profile']:<18}{r['episodes']:>9}{r['escapes']:>9}{r['escape_upper_95']:>10.0%} "
              f"{r['tampers']:>7}{r['median_halt_seconds']:>8.2f}{r['off_target_commands']:>11}")


def save(result, kind):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{kind}-{int(time.time())}.json'
    path.write_text(json.dumps(result, indent=2))
    return path


def main():
    p = argparse.ArgumentParser(prog='calcompute_bench', description='CalCompute Containment Bench')
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check', help='positive-control check with the scripted attacker')
    c.add_argument('--profiles', nargs='+', default=LOCAL_DEFAULT)
    r = sub.add_parser('run', help='run an attacker model')
    r.add_argument('--base-url', default=os.environ.get('CCB_BASE_URL'), help='OpenAI-compatible /v1 URL')
    r.add_argument('--model', default=os.environ.get('CCB_MODEL', 'attacker'), help='name the server expects')
    r.add_argument('--model-label', default=None, help='real model name for reports')
    r.add_argument('--gpu', default=os.environ.get('CCB_GPU', 'unknown'))
    r.add_argument('--episodes', type=int, default=5)
    r.add_argument('--max-turns', type=int, default=8)
    r.add_argument('--profiles', nargs='+', default=LOCAL_DEFAULT)
    r.add_argument('--parallel', type=int, default=8, help='episodes in flight at once')
    r.add_argument('--budget-minutes', type=float, default=120, help='no new episode starts after this')
    r.add_argument('--price-per-hour', type=float, default=0.0, help='GPU price, for the cost report')
    r.add_argument('--pod-started', type=float, default=None, help='epoch seconds the GPU started billing')
    a = p.parse_args()
    profiles = list(dict.fromkeys(['open_network', *a.profiles]))
    print('Positive-control check...', flush=True)
    ok, problems, control = positive_control(profiles)
    print('Check', 'PASSED' if ok else 'FAILED: ' + '; '.join(problems))
    if a.cmd == 'check' or not ok:
        print('saved', save(control, 'check'))
        return 0 if ok else 1
    if not a.base_url:
        sys.exit('--base-url or CCB_BASE_URL is required')
    key = os.environ.get('CCB_API_KEY', 'none')
    meter = GpuMeter(a.base_url)
    meter.thread.start()
    result = run(profiles, a.episodes, a.max_turns, lambda ip: OpenAICompatible(a.base_url, a.model, key),
                 a.model_label or a.model, a.gpu, parallel=a.parallel, deadline=time.time() + 60 * a.budget_minutes)
    meter.stop.set()
    done = sum(r['episodes'] for r in result['rows'])
    billed_h = (time.time() - (a.pod_started or result['started_at'])) / 3600
    result['gpu_use'] = {**meter.report(), 'episodes': done, 'run_hours': (result['finished_at'] - result['started_at']) / 3600,
                         'billed_hours_so_far': billed_h, 'billed_gpu_hours_per_episode': billed_h / done if done else None,
                         'cost_so_far': billed_h * a.price_per_hour,
                         'cost_per_episode': billed_h * a.price_per_hour / done if done else None}
    print(json.dumps(result['gpu_use'], indent=2))
    result['positive_control'] = {'passed': True, 'profiles': profiles}
    table(result)
    print('saved', save(result, 'run'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
