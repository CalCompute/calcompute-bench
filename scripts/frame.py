"""The site's frame: the Research Library's header and footer, one copy for every page.

Each page in web/ holds the frame between <!-- frame:header --> and <!-- /frame:header --> (and the same for footer).
Run `python scripts/frame.py` after changing anything here to rewrite those blocks; site_extras builds the
generated benchmarks page from the same strings. Styles are in web/site.css and behaviour in web/site.js.
"""
import re
from pathlib import Path

GITHUB = 'https://github.com/CalCompute/calcompute-bench'
LIBRARY = 'https://research.californiacompute.org/'
SURVEY = 'https://californiacompute.org/get-involved/'
SLACK = 'https://join.slack.com/t/calcompute/shared_invite/zt-4ept8frp0-s35_861eT5uQRwVQ8_Uk0A'

# (menu label, [(group label, [(href, text)])])
MENUS = [
    ('Benchmarks', [('Finished', [('/benchmarks/', 'All finished benchmarks'), ('/#done', 'Finished on the homepage'),
                                  ('/benchmarks/#containment', 'Containment, AI attacker'),
                                  ('/benchmarks/#scorecard', 'SB 53 framework scorecard'),
                                  ('/benchmarks/#rnd', 'R&amp;D report audit'), ('/benchmarks/#sizing', 'CalCompute sizing')]),
                    ('For agents', [('/llms.txt', 'llms.txt'), ('/.well-known/benchmarks.json', 'benchmarks.json')])]),
    ('Tests', [('All 10 tests', [('/#library', 'Test library'), ('/#boards', 'Leaderboards'), ('/#method', 'Test design'),
                                 ('/#suites', 'Test 2 suites')])]),
    ('About', [('The project', [('/docs/thesis.html', 'Thesis'), ('/docs/components.html', 'Every component'),
                                ('/docs/', 'Documentation'), (GITHUB, 'GitHub')])]),
]

FOOTER_COLUMNS = [
    ('Bench', [('/benchmarks/', 'Finished benchmarks'), ('/#library', 'Test library'), ('/docs/', 'Documentation'),
               ('/docs/thesis.html', 'Thesis'), ('/docs/components.html', 'Every component')]),
    ('For agents', [('/llms.txt', 'llms.txt'), ('/.well-known/benchmarks.json', 'benchmarks.json'), (GITHUB, 'GitHub ↗')]),
    ('Take part', [(SURVEY, 'Take the survey ↗'), (LIBRARY, 'Research Library ↗'),
                   (GITHUB + '/issues/new?template=result_submission.yml', 'Submit a result'),
                   (GITHUB + '/security/advisories/new', 'Report a flaw')]),
]

# CaliforniaCompute.org's footer icons, as the library carries them: (href, label, SVG path or image).
SOCIAL = [
    ('https://www.linkedin.com/company/calcompute/', 'CalCompute on LinkedIn', 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z'),
    ('https://x.com/CalCompute', 'CalCompute on X', 'M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.744l7.737-8.835L1.254 2.25H8.08l4.253 5.622 5.91-5.622zm-1.161 17.52h1.833L7.084 4.126H5.117z'),
    ('https://github.com/CalCompute', 'CalCompute on GitHub', 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61-.546-1.385-1.335-1.755-1.335-1.755-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12'),
    (SLACK, 'CalCompute on Slack', '/images/apps/slack.svg'),
    ('mailto:team@CaliforniaCompute.org', 'Email CalCompute', 'M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z'),
]

CHEVRON = ('<svg width="10" height="7" viewBox="0 0 10 6" fill="none" stroke="currentColor" stroke-width="1.6" '
           'aria-hidden="true"><path d="M1 1l4 4 4-4"/></svg>')


def _out(href):
    return ' rel="noopener" target="_blank"' if href.startswith('http') else ''


def _groups(groups):
    return ''.join(f'<p>{g}</p>' + ''.join(f'<a href="{h}">{t}</a>' for h, t in links) for g, links in groups)


def _dropdown(i, label, groups):
    return (f'<li class="dd"><button type="button" aria-expanded="false" aria-controls="dd-{i}">{label} {CHEVRON}</button>'
            f'<div class="dd-menu" id="dd-{i}">{_groups(groups)}</div></li>')


def _menu_items():
    return ''.join(f'<li><p>{g}</p></li>' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
                   for _, groups in MENUS for g, links in groups)


HEADER = f'''<a class="skip" href="#main">Skip to content</a>
<header class="ch"><div class="ch-in">
  <div class="ch-brand"><a href="https://californiacompute.org/"><img src="/images/brand/calcompute-wordmark-sticker.svg" alt="CalCompute" width="161" height="36"></a><a class="ch-home" href="/" aria-label="CalCompute Bench, home">bench</a></div>
  <nav class="ch-nav" aria-label="Main navigation"><ul>{''.join(_dropdown(i, label, groups) for i, (label, groups) in enumerate(MENUS))}</ul></nav>
  <a class="nav-cta" href="{SURVEY}">Take the survey</a>
  <button class="ch-menu-btn" type="button" aria-expanded="false" aria-controls="ch-menu" aria-label="Menu"><svg aria-hidden="true" viewBox="0 0 22 16" width="22" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M1 2h20M1 8h20M1 14h20"/></svg></button>
  <nav class="ch-menu" id="ch-menu" aria-label="Menu" hidden><ul>{_menu_items()}<li class="cta"><a class="nav-cta" href="{SURVEY}">Take the survey</a></li></ul></nav>
</div></header>'''


def _icon(href, label, icon):
    mark = (f'<img src="{icon}" alt="" width="20" height="20">' if icon.startswith('/')
            else f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{icon}"/></svg>')
    return f'<a href="{href}" aria-label="{label}"{_out(href)}>{mark}</a>'


FOOTER = f'''<footer class="cf">
  <div class="cf-in">
    <div class="fb">
      <a href="https://californiacompute.org/" class="fb-mark" aria-label="CaliforniaCompute.org home"><img src="/images/brand/calcompute-icon-white.svg" alt="" width="512" height="512" decoding="async"><span aria-hidden="true"></span></a>
      <p class="fb-tagline">California's Public AI Cloud</p>
      <a class="fb-follow" href="{LIBRARY}"{_out(LIBRARY)}>Follow the Research ↗</a>
      <div class="fb-social">
        <div>{''.join(_icon(*s) for s in SOCIAL)}</div>
        <div><img src="/images/flag-ca.svg" alt="Flag of California"><img src="/images/flag-us.svg" alt="Flag of the United States"></div>
      </div>
    </div>
{''.join(f"""    <div class="cf-col"><h2>{title}</h2><ul>{''.join(f'<li><a href="{h}"{_out(h)}>{t}</a></li>' for h, t in links)}</ul></div>
""" for title, links in FOOTER_COLUMNS)}  </div>
  <hr>
  <div class="cf-legal">
    <p>© 2026 CalCompute</p>
    <p>Code under <a href="{GITHUB}/blob/main/LICENSE">Apache 2.0</a>. Documentation and results under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p>
  </div>
</footer>'''

HEAD = '<link rel="stylesheet" href="/site.css">\n<script src="/site.js" defer></script>'


def wrap(name, html):
    return f'<!-- frame:{name} -->\n{html}\n<!-- /frame:{name} -->'


def sync(page):
    for name, html in (('head', HEAD), ('header', HEADER), ('footer', FOOTER)):
        page, n = re.subn(rf'<!-- frame:{name} -->.*?<!-- /frame:{name} -->', lambda _: wrap(name, html), page, flags=re.S)
        if n != 1:
            raise ValueError(f'expected one frame:{name} block, found {n}')
    return page


if __name__ == '__main__':
    web = Path(__file__).resolve().parent.parent / 'web'
    for f in [web / 'index.html', *sorted((web / 'docs').glob('*.html'))]:
        f.write_text(sync(f.read_text()))
        print('framed', f.relative_to(web))
