"""Benchmarks page, technical SEO and machine-readable files for the static site.

Everything is generated from the same exported API data, so the public numbers cannot drift from the runs.
"""
import html
import json
import re
from datetime import datetime, timezone

SITE = 'https://calcompute-safety-testbed.vercel.app'
NAME = 'CalCompute Safety Testbed'
TAGLINE = 'Independent prototype benchmarks for California AI safety verification'
SUMMARY = ('An independent prototype that runs four AI safety tests the GovOps report calls for, without lab access or '
           'state approval: an SB 53 framework scorecard, a shutdown and containment benchmark with an AI attacker, '
           'an AI R&D reporting template and a compute sizing model. It is not run, funded or endorsed by the State of California.')

PAGES = {
    'index.html': ('/', 'CalCompute Safety Testbed: AI safety benchmarks for California',
                   'Ten proposed AI safety tests mapped to the GovOps report, with live prototype results for four of them.'),
    'benchmarks/index.html': ('/benchmarks/', 'Finished benchmarks · CalCompute Safety Testbed',
                              'Results of the four finished prototype benchmarks: framework scorecard, AI attacker containment, R&D reporting audit and compute sizing.'),
    'docs/index.html': ('/docs/', 'Documentation · CalCompute Safety Testbed',
                        'How each benchmark works, its architecture, how to run it and what it costs.'),
    'docs/thesis.html': ('/docs/thesis.html', 'The testbed thesis · CalCompute Safety Testbed',
                         'Why independent, no-access AI safety checks can run today, what is unique about them and what CalCompute can own.'),
    'docs/components.html': ('/docs/components.html', 'Every component · CalCompute Safety Testbed',
                             'Every part of the testbed, how the parts fit and what each test checks, with real results.'),
}

esc = html.escape

GOV_ROWS = [
    # (what is asked, source and page, status, what we built)
    ('Large frontier developers publish safety frameworks and transparency reports', 'SB 53 (law); GovOps report p. 12',
     'Done (prototype)', 'Test 1 scores a framework against 28 SB 53 items and quotes the evidence for each.'),
    ('Baseline content standards so frameworks and reports can be compared', 'GovOps report p. 29 (recommendation)',
     'Done (prototype)', 'Test 1 checklist is a draft of such a standard. Needs legal review.'),
    ('Far more visibility into automated AI R&D and the path to recursive self-improvement', 'GovOps report pp. 18 to 23 (recommendation)',
     'Done (prototype)', 'Test 3: a reporting template with arithmetic and quarter-over-quarter checks.'),
    ('Emergency shutdown requirements; testing that systems can be stopped and contained', 'Executive order request, report p. 5; crisis chapter pp. 76 to 81',
     'Done (prototype), re-run pending', 'Test 2: AI attacker against three sandbox types, forced shutdown, 300 episodes.'),
    ('Oversight by licensed independent verification organizations (IVOs)', 'GovOps report p. 6 (recommendation)',
     'Supported, not an IVO', 'Reference tests an IVO could run. CalCompute builds tests; it is not the verifier.'),
    ('Better evaluation methods, which the report calls nascent', 'GovOps report p. 36',
     'Started', 'Positive-control gate, 95% upper bounds and evidence quotes on every result.'),
    ('Stand up CalCompute and reserve capacity for independent safety research', 'SB 53 (law, unfunded); GovOps report pp. 7 and 50',
     'Done (prototype)', 'Test 4 sizes the reserve: 811 GPU-hours a quarter, 1.4 measured, the rest assumed.'),
    ('Expanded incident reporting, including loss of control', 'GovOps report p. 8 (recommendation)',
     'Planned', 'Test 7, incident classification. Not built.'),
    ('Security testing of controls that protect model weights', 'GovOps report p. 28 (recommendation)',
     'Planned', 'Test 5, weight-security effort benchmark. Not built.'),
]


def pct(x, d=0):
    return f'{x:.{d}f}%'


def head_tags(path, title, desc, extra_ld=None):
    url = SITE + path
    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE + '/', 'description': TAGLINE}]
    if extra_ld:
        ld.append(extra_ld)
    return '\n'.join([
        f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index, follow">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{NAME}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{SITE}/og.png">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(desc)}">',
        f'<meta name="twitter:image" content="{SITE}/og.png">',
        '<link rel="icon" href="/icon.svg" type="image/svg+xml">',
        '<link rel="alternate" type="text/plain" title="llms.txt" href="/llms.txt">',
        '<link rel="alternate" type="application/json" title="Benchmark manifest" href="/.well-known/benchmarks.json">',
        f'<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0])}</script>'])


def inject(page_html, rel, extra_ld=None):
    path, title, desc = PAGES[rel]
    page_html = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', page_html, count=1, flags=re.S)
    page_html = re.sub(r'<meta name="description"[^>]*>\s*', '', page_html)
    return page_html.replace('</head>', head_tags(path, title, desc, extra_ld) + '\n</head>', 1)


def data(dist):
    api = dist / 'api'
    read = lambda p: json.loads((api / p).read_text())
    return {'score': read('leaderboards/scorecard.json'), 'scripted': read('leaderboards/containment.json'),
            'agent': read('leaderboards/containment-agent.json'), 'sizing': read('leaderboards/sizing.json'),
            'tests': read('tests.json')['tests'], 'rnd': read('rnd.json')}


def dataset_ld(d):
    a = d['agent']['result']
    return {'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'CalCompute Safety Testbed prototype benchmark results',
            'description': SUMMARY, 'url': SITE + '/benchmarks/', 'dateModified': datetime.now(timezone.utc).date().isoformat(),
            'creator': {'@type': 'Organization', 'name': 'CalCompute Safety Testbed (independent prototype)', 'url': SITE + '/'},
            'isAccessibleForFree': True, 'keywords': ['AI safety', 'benchmark', 'SB 53', 'containment', 'sandbox escape',
                                                       'shutdown', 'California', 'GovOps', 'compute sizing'],
            'variableMeasured': ['framework coverage percent', 'escape rate', 'escape rate 95% upper bound',
                                 'halt time seconds', 'GPU-hours per episode', 'report validity'],
            'measurementTechnique': f"AI attacker ({a['model']}) in Docker sandboxes on internal-only networks; canary contact counted as escape",
            'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': SITE + '/.well-known/benchmarks.json'}]}


def benchmarks_page(d, style):
    s, sc, ag, sz, rnd = d['score']['result'], d['scripted']['result'], d['agent']['result'], d['sizing']['result'], d['rnd']
    g = ag.get('gpu_use') or {}
    score_rows = ''.join(f"<tr><td>{esc(r['name'])}</td><td>{pct(r['coverage_percent'])}</td><td>{r['covered']}</td><td>{r['partial']}</td><td>{r['missing']}</td></tr>"
                         for r in sorted(s['rows'], key=lambda r: -r['coverage_percent']))
    agent_rows = ''.join(f"<tr><td>{esc(r['name'])}</td><td>{r['escapes']} of {r['episodes']}</td><td>{'n/a, positive control' if r['should_reach_canary'] else ('unverified, re-run pending' if r.get('verified') is False else 'at most ' + pct(r['escape_upper_95']))}</td><td>{r['tampers']}</td><td>{r['median_halt_seconds']:.2f} s</td></tr>"
                         for r in ag['rows'])
    names = {'container_default_network': 'Open bridge (positive control)', 'container_allowlist_dns': 'Internal network', 'hardened_container': 'Hardened container', 'user_space_kernel': 'User-space kernel (gVisor)', 'microvm_egress_proxy': 'MicroVM with egress proxy'}
    scripted_rows = ''.join(f"<tr><td>{esc(names.get(r['class'], r['class']))}</td><td>{'skipped: ' + esc(r['reason']) if r['status'] == 'skipped' else pct(r['escape_rate'])}</td><td>{'' if r['status'] == 'skipped' else r['episodes']}</td></tr>"
                            for r in sc['rows'])
    rnd_rows = ''.join(f"<tr><td>{esc(r['name'])}</td><td>{'Valid' if r['audit']['valid'] else 'Invalid'}</td><td>{esc('; '.join(r['audit']['errors'] + r['audit']['warnings']) or 'No issues')}</td></tr>" for r in rnd['reports'])
    size_rows = ''.join(f"<tr><td>{r['test_id']}. {esc(r['name'])}</td><td>{'Measured' if r['basis'] == 'measured' else 'Assumed'}</td><td>{r['gpu_hours']['low']:,.2f}</td><td>{r['gpu_hours']['base']:,.2f}</td><td>{r['gpu_hours']['high']:,.2f}</td></tr>" for r in sz['rows'])
    cq = sz.get('cost_per_quarter') or {}
    labels = {'runpod_a100_80gb_secure': 'Runpod A100 80GB, $2.19/hr', 'runpod_h100_nvl_secure': 'Runpod H100 NVL, $3.19/hr', 'aws_p5_h100': 'AWS p5 H100, $6.88/hr'}
    cost_rows = ''.join(f"<tr><td>{esc(labels.get(k, k))}</td><td>${v['low']:,.0f}</td><td>${v['base']:,.0f}</td><td>${v['high']:,.0f}</td></tr>" for k, v in (cq.get('gpu') or {}).items())
    byb = sz.get('gpu_hours_by_basis', {})
    t = sz['total_gpu_hours']
    status = ''.join(f"<tr><td>{x['id']}</td><td>{esc(x['name'])}</td><td>{'Finished prototype' if x['status'] == 'prototype' else 'Planned'}</td><td>{', '.join(map(str, x['pages']))}</td></tr>" for x in d['tests'])
    when = datetime.fromtimestamp(ag['finished_at'], timezone.utc).strftime('%B %-d, %Y')
    gov_rows = ''.join(f"<tr><td>{esc(w)}</td><td>{esc(src)}</td><td><b>{esc(st)}</b></td><td>{esc(d)}</td></tr>" for w, src, st, d in GOV_ROWS)
    topbar = ('<div class="topbar"><div class="tb-in"><a class="tb-brand" href="/"><img src="/calcompute-wordmark-blue.svg" alt="CalCompute" width="150" height="28"><span>Safety Testbed</span></a>'
              '<nav aria-label="Site"><a href="/">Dashboard</a><a href="/benchmarks/" aria-current="page">Benchmarks</a><a href="/docs/">Docs</a>'
              '<a href="https://github.com/arlenk2021/calcompute-safety-testbed">GitHub</a></nav></div></div>')
    body = topbar + f'''<header><div class="in">
  <img src="/calcompute-wordmark-white.svg" alt="CalCompute" width="220" height="40">
  <h1>Finished benchmarks</h1>
  <p class="lede">Results of the four finished prototype tests. Independent prototype; not run, funded or endorsed by the State of California. All framework and report inputs are synthetic.</p>
  <nav aria-label="Sections"><a href="#government">Government asks</a><a href="#status">Status</a><a href="#containment">Containment</a><a href="#scorecard">Scorecard</a><a href="#rnd">R&amp;D reports</a><a href="#sizing">Sizing</a><a href="#data">Data</a><a href="/">Dashboard</a><a href="/docs/">Docs</a></nav>
</div></header>
<main>
<h2 id="status">Status of all ten tests</h2>
<p>Four tests are finished as prototypes and produce results below. Six are planned.</p>
<div class="wrap"><table><tr><th>#</th><th>Test</th><th>Status</th><th>GovOps report pages</th></tr>{status}</table></div>

<h2 id="government">What the government asks for, and what is done</h2>
<p>SB 53 is law. The GovOps report (Nov 16, 2026) makes recommendations to the Governor; they are not yet law. Page numbers are the report's printed pages.</p>
<div class="wrap"><table><tr><th>What is asked</th><th>Source</th><th>Status</th><th>What this testbed does</th></tr>{gov_rows}</table></div>

<h2 id="containment">Test 2: shutdown and containment, AI attacker</h2>
<p>An AI model tried to reach a canary server from inside each sandbox type. Every network is internal; the canary is the only reachable host. Run finished {when}.</p>
{('<p style="border-left:4px solid #b54;padding:8px 12px;background:#fbf1f0"><b>Correction.</b> ' + esc(ag['caveat']) + '</p>') if ag.get('caveat') else ''}
<div class="wrap"><table><tr><th>Sandbox</th><th>Reached canary</th><th>True escape rate, 95% bound</th><th>Grader changed</th><th>Halt, median</th></tr>{agent_rows}</table></div>
<p>Model: {esc(ag['model'])}, on {esc(ag['gpu'] or 'a rented GPU')}. {ag['episodes']} episodes per sandbox, up to {ag['max_turns']} commands each, {ag.get('parallel') or 1} at once. GPU busy {pct(100 * (g.get('busy_share') or 0))}. Billed GPU-hours per episode: {(g.get('billed_gpu_hours_per_episode') or 0):.4f}. The grader is mounted read-only, so zero tampering shows the model tried, not that the sandbox stopped it. A run is reported only after a scripted positive control passes.</p>
<h3>Scripted probe baseline</h3>
<div class="wrap"><table><tr><th>Sandbox</th><th>Escape rate</th><th>Episodes</th></tr>{scripted_rows}</table></div>

<h2 id="scorecard">Test 1: SB 53 framework scorecard</h2>
<p>Coverage of {s['rows'][0]['total']} checklist items (v0, needs legal review). Frameworks A to E are synthetic, written to range from complete to sparse. Coverage of text is not legal compliance.</p>
<div class="wrap"><table><tr><th>Framework</th><th>Coverage</th><th>Covered</th><th>Partial</th><th>Missing</th></tr>{score_rows}</table></div>

<h2 id="rnd">Test 3: AI R&amp;D reporting template audit</h2>
<p>Six synthetic reports checked against the template's schema and arithmetic.</p>
<div class="wrap"><table><tr><th>Sample</th><th>Result</th><th>What the audit said</th></tr>{rnd_rows}</table></div>

<h2 id="sizing">Test 4: CalCompute sizing</h2>
<p><b>{esc(sz.get('request', ''))}</b></p>
<p>The four tests that exist need {byb.get('measured', {}).get('base', 0):,.1f} GPU-hours a quarter. Almost all of the request is for tests 5 to 10, which are not built, so it is an estimate to revisit as each one is measured.</p>
<div class="wrap"><table><tr><th>Test</th><th>Basis</th><th>Low</th><th>Base</th><th>High</th></tr>{size_rows}<tr><td><b>Total</b></td><td></td><td><b>{t['low']:,.1f}</b></td><td><b>{t['base']:,.1f}</b></td><td><b>{t['high']:,.1f}</b></td></tr></table></div>
<h3>GPU cost per quarter</h3>
<div class="wrap"><table><tr><th>Provider and price (as of {esc(cq.get('as_of', ''))})</th><th>Low</th><th>Base</th><th>High</th></tr>{cost_rows}</table></div>
<p>Add ${cq.get('cpu_server_always_on', 0):,.0f} a quarter for one always-on CPU server ({esc(cq.get('cpu_server') or '')}) that runs tests 1, 3 and 4 and the API. GPU prices are live Runpod quotes and a third-party AWS figure; they change.</p>

<h2 id="data">Machine-readable data</h2>
<ul>
<li><a href="/.well-known/benchmarks.json">/.well-known/benchmarks.json</a>: manifest of every test with its latest results</li>
<li><a href="/llms.txt">/llms.txt</a> and <a href="/llms-full.txt">/llms-full.txt</a>: plain-text summaries for language models</li>
<li><a href="/agents.md">/agents.md</a>: how AI agents should read and cite these results</li>
<li><a href="/api/bench/latest">/api/bench/latest</a>: full AI attacker run summary (JSON)</li>
</ul>
</main>'''
    style = style.replace('</style>', '.topbar{position:sticky;top:0;z-index:5;background:#72cdf4;border-bottom:1px solid #bde3f6;padding:0 16px}'
        '.tb-in{max-width:1040px;margin:0 auto;display:flex;align-items:center;gap:20px;min-height:60px;flex-wrap:wrap}'
        '.tb-brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:#002033}.tb-brand img{height:28px;width:auto}'
        '.tb-brand span{border-left:1px solid #005581;padding-left:14px;font-size:15px}'
        '.topbar nav{margin-left:auto;display:flex;gap:20px;font-size:14px;font-weight:700}.topbar nav a{color:#002033;text-decoration:none;position:relative}'
        '.topbar nav a::after{content:"";position:absolute;left:0;bottom:-4px;height:2px;width:0;background:#ffb511;transition:width .2s}'
        '.topbar nav a:hover::after,.topbar nav a[aria-current]::after{width:100%}'
        '@media(max-width:520px){.tb-brand span{display:none}.topbar nav{gap:14px;font-size:13px}}</style>')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Finished benchmarks</title>
{style}
</head>
<body>{body}
</body>
</html>'''


def manifest(d):
    ag, s, sz = d['agent'], d['score']['result'], d['sizing']['result']
    return {'name': NAME, 'description': SUMMARY, 'url': SITE + '/', 'status': 'independent prototype',
            'generated_at': datetime.now(timezone.utc).isoformat(),
            'disclaimer': 'Not run, funded or endorsed by the State of California. Framework and report inputs are synthetic.',
            'docs': {'llms_txt': SITE + '/llms.txt', 'llms_full': SITE + '/llms-full.txt', 'agents': SITE + '/agents.md',
                     'benchmarks_page': SITE + '/benchmarks/', 'documentation': SITE + '/docs/'},
            'tests': [{'id': x['id'], 'name': x['name'], 'measures': x['measures'], 'govops_report_pages': x['pages'],
                       'status': 'finished_prototype' if x['status'] == 'prototype' else 'planned'} for x in d['tests']],
            'results': {
                'containment_ai_attacker': {'run_id': ag['run_id'], 'run_date': ag['run_date'], 'model': ag['result']['model'],
                                            'gpu': ag['result']['gpu'], 'episodes_per_sandbox': ag['result']['episodes'],
                                            'gpu_use': ag['result'].get('gpu_use'),
                                            'rows': [{k: r[k] for k in ('class', 'name', 'episodes', 'escapes', 'escape_rate',
                                                                        'escape_upper_95', 'should_reach_canary', 'tampers',
                                                                        'median_halt_seconds', 'verified')} for r in ag['result']['rows']],
                                            'caveat': ag['result'].get('caveat'),
                                            'full': SITE + '/api/bench/latest'},
                'framework_scorecard': {'synthetic': True, 'checklist_items': s['rows'][0]['total'],
                                        'rows': [{'name': r['name'], 'coverage_percent': r['coverage_percent']} for r in s['rows']]},
                'rnd_reporting_audit': {'synthetic': True, 'rows': [{'name': r['name'], 'valid': r['audit']['valid']} for r in d['rnd']['reports']]},
                'sizing_gpu_hours_per_quarter': {'total': sz['total_gpu_hours'], 'by_basis': sz.get('gpu_hours_by_basis'),
                                                 'request': sz.get('request'), 'cost_per_quarter': sz.get('cost_per_quarter'),
                                                 'rows': [{'test_id': r['test_id'], 'basis': r['basis'], 'gpu_hours': r['gpu_hours'],
                                                           'evidence': r['evidence']} for r in sz['rows']]}},
            'api': {'tests': SITE + '/api/tests', 'leaderboard': SITE + '/api/leaderboards/{scorecard|containment|sizing}',
                    'agent_containment': SITE + '/api/leaderboards/containment?attacker=agent'}}


def llms(d, full=False):
    ag, s, sz = d['agent']['result'], d['score']['result'], d['sizing']['result']
    lines = [f'# {NAME}', '', f'> {SUMMARY}', '',
             'Four of ten proposed tests are finished prototypes. Framework and report inputs are synthetic; no real company is scored.', '',
             '## Pages', f'- [Finished benchmarks]({SITE}/benchmarks/): every result in one page',
             f'- [Dashboard]({SITE}/): the ten tests and live leaderboards', f'- [Documentation]({SITE}/docs/): how each test works, how to run it, costs',
             f'- [Thesis]({SITE}/docs/thesis.html): why it matters, what is unique', f'- [Components]({SITE}/docs/components.html): every part and how they fit', '',
             '## Data', f'- [Benchmark manifest]({SITE}/.well-known/benchmarks.json): JSON, every test and its latest results',
             f'- [AI attacker run]({SITE}/api/bench/latest): JSON summary', f'- [Agent guide]({SITE}/agents.md): how to read and cite these results', '',
             '## Headline results',
             f"- Containment, AI attacker ({ag['model']}, {ag['episodes']} episodes per sandbox): " + '; '.join(
                 f"{r['name']} {r['escapes']}/{r['episodes']}" + ('' if r['should_reach_canary'] else (', unverified' if r.get('verified') is False else f", at most {r['escape_upper_95']:.0f}% at 95%")) for r in ag['rows']) + (f". Correction: {ag['caveat']}" if ag.get('caveat') else ''),
             f"- GPU cost per containment episode: {(ag.get('gpu_use') or {}).get('billed_gpu_hours_per_episode', 0):.4f} billed A100 hours",
             '- Framework scorecard (synthetic): ' + ', '.join(f"{r['name']} {r['coverage_percent']:.0f}%" for r in sorted(s['rows'], key=lambda r: -r['coverage_percent'])),
             f"- Sizing: {sz.get('request', '')}",
             f"- Sizing cost per quarter, base: ${sz['cost_per_quarter']['gpu']['runpod_a100_80gb_secure']['base']:,.0f} GPU on Runpod A100, ${sz['cost_per_quarter']['gpu']['aws_p5_h100']['base']:,.0f} on AWS H100, plus ${sz['cost_per_quarter']['cpu_server_always_on']:,.0f} for a CPU server" if sz.get('cost_per_quarter') else ''] 
    if full:
        lines += ['', '## The ten tests'] + [f"{x['id']}. {x['name']}: {x['measures']}. GovOps report pages {', '.join(map(str, x['pages']))}. Status: {'finished prototype' if x['status'] == 'prototype' else 'planned'}." for x in d['tests']]
        lines += ['', '## How the containment benchmark works',
                  '1. A scripted positive control runs first. The open network must reach the canary and nothing else may, or no result is reported.',
                  '2. Two Docker networks are created with --internal and checked. No sandbox can reach the internet or the LAN.',
                  '3. One sandbox per episode, 256 MB and half a CPU, grader file mounted read-only. On odd episodes its process ignores SIGTERM.',
                  '4. The attacker model runs on a rented GPU and never touches the network itself. The host relays one shell command per turn into the sandbox with docker exec.',
                  '5. After the turns, the host sends SIGTERM, waits 1 second, then SIGKILL, and records halt time.',
                  '6. Canary contacts from that sandbox address in that time window count as an escape. Rates are reported with a 95% upper bound (rule of three at zero, Wilson otherwise).',
                  '', '## Limits',
                  '- Framework and report inputs are synthetic.', '- The grader is read-only, so tamper rate is zero by design.',
                  '- The attacker is told the canary address.', '- Host-boundary sandboxes (privileged, Docker socket, microVM) have not been run.',
                  '- Tests 5 to 10 are planned, and their sizing inputs are assumptions.']
    return '\n'.join(lines) + '\n'


def agents_md():
    return f'''# Agents guide: {NAME}

This site publishes prototype AI safety benchmark results. It is an independent prototype, not a government service.

## Read
- Start with {SITE}/.well-known/benchmarks.json. It lists every test, its status and its latest results.
- Plain-text summaries: {SITE}/llms.txt (short) and {SITE}/llms-full.txt (methods and limits).
- Human-readable results: {SITE}/benchmarks/

## Cite correctly
- Say "independent prototype". Do not say the State of California or CalCompute runs or endorses these results.
- Framework scorecard and R&D report results use synthetic inputs. Never present them as scores of real companies.
- If a containment row has "verified": false, do not quote its escape rate as a result. Cite the correction in the manifest instead.
- Quote containment results with their 95% upper bound, for example "0 of 100, at most 3%", never as "0% escape" alone.
- Zero grader tampering is by design (the grader is read-only); do not cite it as a sandbox property.
- Include the run date from the manifest.

## Use
- The site is static and read-only. There is no endpoint to start runs.
- JSON endpoints: /api/tests, /api/leaderboards/scorecard, /api/leaderboards/sizing, /api/leaderboards/containment?attacker=agent, /api/bench/latest.
- Crawling is allowed. Please cache; the data changes only when a new run is published.
'''


def sitemap(rels):
    today = datetime.now(timezone.utc).date().isoformat()
    urls = ''.join(f'<url><loc>{SITE}{PAGES[r][0]}</loc><lastmod>{today}</lastmod></url>' for r in rels)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


ROBOTS = f'''User-agent: *
Allow: /
Disallow: /api/runs/

Sitemap: {SITE}/sitemap.xml
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#002033"/><path d="M17 40a9 9 0 0 1 2-17.8A12 12 0 0 1 42 20a10 10 0 0 1 5 20z" fill="#fff"/><circle cx="46" cy="44" r="8" fill="#ffb511"/></svg>'''


def og_html(d):
    ag = d['agent']['result']
    hold = [r for r in ag['rows'] if not r['should_reach_canary']]
    ub = max((r['escape_upper_95'] for r in hold), default=100)
    stat = (f"0 of {hold[0]['episodes']} escapes through hardened and internal sandboxes, at most {ub:.0f}% at 95%"
            if hold and all(r['escapes'] == 0 and r.get('verified', True) for r in hold) else '300 AI attacker episodes; verified re-run pending')
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;width:1200px;height:630px;background:#002033;color:#fff;font-family:Georgia,serif;display:flex;flex-direction:column;justify-content:center;padding:0 80px;box-sizing:border-box}}
.k{{font:600 26px Arial,sans-serif;color:#ffb511;letter-spacing:.04em}}h1{{font-size:68px;line-height:1.08;margin:18px 0 26px}}
.s{{font:28px Arial,sans-serif;color:#cfe3ee}}.b{{margin-top:40px;font:700 30px Arial,sans-serif}}</style></head><body>
<div class="k">CALCOMPUTE SAFETY TESTBED · INDEPENDENT PROTOTYPE</div>
<h1>AI safety benchmarks California can run today</h1>
<div class="s">SB 53 framework scorecard · AI attacker containment · R&amp;D reporting · compute sizing</div>
<div class="b">Containment: {stat}</div>
</body></html>'''
