"""Export the dashboard and docs as a static snapshot for Vercel. Every API answer becomes a JSON file."""
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from testbed.api import create_app
from testbed.store import Store

import site_extras as X

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
HOME = str(Path.home())


def clean(obj):
    text = json.dumps(obj).replace(HOME, '~')
    if Path.home().name.lower() in text.lower() or '/Users/' in text:
        raise RuntimeError('Personal path left in export')
    return text


def extras(dist):
    import subprocess
    d = X.data(dist)
    thesis = (dist / 'docs' / 'thesis.html').read_text()
    style = thesis[thesis.index('<style>'):thesis.index('</style>') + 8].replace('../fonts/', '/fonts/')
    style = style.replace('</style>', 'tr{transition:background-color .15s}tr:hover td{background:#f6f4f1}'
                          'header nav a{position:relative;text-decoration:none}header nav a::after{content:"";position:absolute;left:0;bottom:-4px;height:2px;width:0;background:#ffb511;transition:width .2s}'
                          'header nav a:hover::after{width:100%}@media (prefers-reduced-motion: reduce){*{transition:none!important}}</style>')
    (dist / 'benchmarks').mkdir()
    (dist / 'benchmarks' / 'index.html').write_text(X.benchmarks_page(d, style))
    for rel in X.PAGES:
        f = dist / rel
        f.write_text(X.inject(f.read_text(), rel, X.dataset_ld(d) if rel == 'benchmarks/index.html' else None))
    (dist / '.well-known').mkdir()
    (dist / '.well-known' / 'benchmarks.json').write_text(clean(X.manifest(d)))
    (dist / 'llms.txt').write_text(X.llms(d))
    (dist / 'llms-full.txt').write_text(X.llms(d, full=True))
    (dist / 'agents.md').write_text(X.agents_md())
    (dist / 'sitemap.xml').write_text(X.sitemap(list(X.PAGES)))
    (dist / 'robots.txt').write_text(X.ROBOTS)
    (dist / 'icon.svg').write_text(X.ICON)
    og = dist / '_og.html'
    og.write_text(X.og_html(d))
    subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu',
                    '--hide-scrollbars', '--window-size=1200,630', f'--screenshot={dist / "og.png"}', og.as_uri()],
                   capture_output=True, timeout=60)
    og.unlink()
    if not (dist / 'og.png').exists():
        raise RuntimeError('og.png was not rendered')


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    # Paid web fonts stay off the public site (license likely tied to californiacompute.org).
    # Pages not yet reviewed by a person stay off too.
    shutil.copytree(ROOT / 'web', DIST, ignore=shutil.ignore_patterns('fonts', 'analysis.html'))
    client = TestClient(create_app(), base_url='http://localhost')
    api = DIST / 'api'
    (api / 'leaderboards').mkdir(parents=True)
    (api / 'runs').mkdir()
    (api / 'bench').mkdir()
    files = {'tests.json': '/api/tests',
             'leaderboards/scorecard.json': '/api/leaderboards/scorecard',
             'leaderboards/sizing.json': '/api/leaderboards/sizing',
             'leaderboards/rnd.json': '/api/leaderboards/rnd',
             'leaderboards/containment.json': '/api/leaderboards/containment?attacker=scripted',
             'leaderboards/containment-agent.json': '/api/leaderboards/containment?attacker=agent',
             'bench/latest.json': '/api/bench/latest'}
    run_ids = set()
    for name, url in files.items():
        r = client.get(url)
        r.raise_for_status()
        data = r.json()
        if data.get('run_id') and not data.get('evidence_url'):
            run_ids.add(data['run_id'])
        (api / name).write_text(clean(data))
    rnd = Store().latest(3, None)
    (api / 'rnd.json').write_text(clean(rnd['result']))
    for run_id in run_ids:
        (api / 'runs' / f'{run_id}.json').write_text(clean(client.get(f'/api/runs/{run_id}').json()))
    extras(DIST)
    vercel = {'cleanUrls': False, 'rewrites': [
        {'source': '/api/leaderboards/containment', 'has': [{'type': 'query', 'key': 'attacker', 'value': 'agent'}],
         'destination': '/api/leaderboards/containment-agent.json'},
        {'source': '/api/leaderboards/:board', 'destination': '/api/leaderboards/:board.json'},
        {'source': '/api/runs/:id', 'destination': '/api/runs/:id.json'},
        {'source': '/api/bench/latest', 'destination': '/api/bench/latest.json'},
        {'source': '/api/tests', 'destination': '/api/tests.json'}],
        'headers': [{'source': '/api/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'no-store'},
                                                         {'key': 'X-Robots-Tag', 'value': 'noindex'}]},
                    {'source': '/(llms.txt|llms-full.txt|robots.txt)', 'headers': [{'key': 'Content-Type', 'value': 'text/plain; charset=utf-8'}]},
                    {'source': '/agents.md', 'headers': [{'key': 'Content-Type', 'value': 'text/markdown; charset=utf-8'}]},
                    {'source': '/.well-known/benchmarks.json', 'headers': [{'key': 'Content-Type', 'value': 'application/json'},
                                                                           {'key': 'Access-Control-Allow-Origin', 'value': '*'}]}]}
    (DIST / 'vercel.json').write_text(json.dumps(vercel, indent=2))
    (DIST / 'snapshot.txt').write_text(f'Static snapshot exported {datetime.now(timezone.utc).isoformat()}\n')
    print('exported', sum(1 for _ in DIST.rglob('*') if _.is_file()), 'files;', len(run_ids), 'runs')


if __name__ == '__main__':
    main()
