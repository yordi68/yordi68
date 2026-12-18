# -*- coding: utf-8 -*-
# Draws every card of the profile README into src/: the hand-made ones (hero, buttons,
# daily stack, terminal, products) and the ones from live GitHub data (stats, heatmap, months).
# Run: GH_TOKEN=... python draw.py && python build.py   (build.py embeds the fonts)
# A GitHub Action runs both every night, so the numbers stay current.
import datetime as dt
import html
import json
import os
import re
import subprocess
import urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
os.makedirs('src', exist_ok=True)

LOGIN = 'yordi68'
SITE = 'yordanosyirgu.com'
UPWORK = 'https://www.upwork.com/freelancers/~010a9ff1b9f5ac92a6'

BG = '#0e0e11'
TILE = '#15151a'
TERM = '#121217'
LINE = '#26262d'
LINE2 = '#2c2c34'
CREAM = '#f1f1ec'
BODY = '#b9b9c0'
SOFT = '#d9d9d4'
MUTED = '#9d9da5'
DIM = '#7f7f88'
ACCENT = '#2E9CDF'  # sampled from the blue background of the headshot
ACCENT_DARK = '#08283F'  # secondary text on accent tiles
ACCENT_L = ['#12324A', '#1D5C86', '#2880B8', ACCENT]  # heatmap ramp, dark to accent

E = lambda s: html.escape(str(s), quote=False)
A = lambda s: html.escape(str(s), quote=True)

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
DOTS = '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>'


def card(w, h, rx=22):
    return (f'<rect width="{w}" height="{h}" rx="{rx}" fill="{BG}"/>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#g)"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" stroke="{LINE}"/>')


def head(w, h, label, css=''):
    return HEAD.format(w=w, h=h, a=A(label), css=css)


def w(name, s):
    open(f'src/{name}.svg', 'w', encoding='utf-8').write(s)


def chip(t, x, y, size=12.5, h=28, hot=False, delay=None, pad=12):
    cw = len(t) * size * 0.6 + pad * 2
    style = f' style="animation-delay:{delay}s"' if delay is not None else ''
    return (f'<g class="up"{style}><rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{h}" rx="{h / 2:.1f}" '
            f'fill="{TILE}" stroke="{ACCENT if hot else LINE2}"/>'
            f'<text x="{x + pad:.1f}" y="{y + h / 2 + size * 0.35:.1f}" class="m" font-size="{size}" '
            f'fill="{CREAM}">{E(t)}</text></g>')


def chips_row(items, x, y, size=12.5, h=28, pad=12, gap=8):
    out, cx = [], x
    for i, t in enumerate(items):
        out.append(chip(t, cx, y, size=size, h=h, pad=pad, delay=.3 + i * .06))
        cx += len(t) * size * 0.6 + pad * 2 + gap
    return ''.join(out)


def pill(x, y, label, w=104, h=34, size=14, delay=.42):
    return (f'<g class="up" style="animation-delay:{delay}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{ACCENT}"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + size * 0.35:.1f}" class="m" font-size="{size}" font-weight="700" '
            f'fill="{BG}" text-anchor="middle">{E(label)}</text></g>')


def logo(slug, x, y, size=38):
    s = open(f'logos/{slug}.svg', encoding='utf-8').read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    body = re.sub(r'^\s*<svg[^>]*>', '', s)
    body = re.sub(r'</svg>\s*$', '', body).strip()
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" viewBox="{vb}">{body}</svg>'


# ---------------------------------------------------------------- hero
def draw_hero():
    css = ('.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}'
           '@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}')
    hero_chips = [('AI automation engineer', 1), ('Top Rated on Upwork', 0), ('Addis Ababa · remote', 0)]
    x, cs = 214, []
    for i, (t, hot) in enumerate(hero_chips):
        cw = len(t) * 8.4 + 30
        cs.append(f'<g class="up" style="animation-delay:{.45 + i * .08:.2f}s"><rect x="{x:.1f}" y="214" width="{cw:.0f}" height="36" rx="18" '
                  f'fill="{TILE}" stroke="{ACCENT if hot else LINE2}"/><text x="{x + 15:.1f}" y="237" class="m" font-size="14" fill="{CREAM}">{E(t)}</text></g>')
        x += cw + 12
    label = "Hi, I'm Yordanos. AI automation engineer at Brownmine AI. I turn manual work into automated systems."
    w('hero', head(1200, 300, label, css) + DOTS + card(1200, 300) + f'''
<g class="up" transform="translate(54,72)">
  <rect x="7" y="7" width="128" height="128" rx="32" fill="{ACCENT}" opacity=".16"/>
  <rect width="128" height="128" rx="32" fill="{ACCENT}"/>
  <text x="64" y="90" class="s" font-size="76" font-weight="800" letter-spacing="-5" fill="{BG}" text-anchor="middle">YY</text>
</g>
<text x="214" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{CREAM}" style="animation-delay:.1s">Hi, I'm</text>
<rect x="422" y="60" width="338" height="76" rx="12" fill="{ACCENT}" class="up" style="animation-delay:.2s"/>
<text x="435" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{BG}" style="animation-delay:.2s">Yordanos</text>
<text x="216" y="176" class="s up" font-size="23" fill="{BODY}" style="animation-delay:.3s">AI automation engineer at Brownmine AI. I turn manual work into automated systems.</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 1040 69)"><rect x="930" y="44" width="222" height="50" rx="10" fill="{ACCENT}"/><text x="1041" y="75" class="m" font-size="18" font-weight="700" fill="{BG}" text-anchor="middle">{SITE}</text></g></g>
</svg>''')


# ---------------------------------------------------------------- link buttons
def draw_buttons():
    defs = [('btn-site', SITE, '', 1), ('btn-linkedin', 'LinkedIn', '', 0), ('btn-upwork', 'Upwork', '', 0),
            ('btn-x', 'X', '@yordi_codes', 0), ('btn-email', 'Email', '', 0)]
    for name, label, sub, hot in defs:
        bw = int(len(label) * 10.2 + (len(sub) * 8.4 + 14 if sub else 0) + 44)
        fg, bg, bd = (BG, ACCENT, ACCENT) if hot else (CREAM, TILE, LINE2)
        tspan = f'<tspan font-weight="400" fill="{MUTED}" font-size="14" dx="14">{E(sub)}</tspan>' if sub else ''
        w(name, head(bw, 46, label) + f'''<rect x="1" y="1" width="{bw - 2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{E(label)}{tspan}</text>
</svg>''')


# ---------------------------------------------------------------- live GitHub data
def fetch_calendar():
    token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
    q = ('{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN)
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(),
                                 {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
    data = json.load(urllib.request.urlopen(req))
    if 'errors' in data:
        raise SystemExit(data['errors'])
    cal = data['data']['user']['contributionsCollection']['contributionCalendar']
    weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in wk['contributionDays']] for wk in cal['weeks']]
    return cal, weeks


def draw_stats(cal, weeks, today, fmt, stamp, bk, full, bd_day, bd_n):
    tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
             (fmt(full[bk]), ['my most productive month,', dt.date(bk[0], bk[1], 1).strftime('%B %Y')], 0),
             (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0)]
    ts = []
    for i, (big, small, hot) in enumerate(tiles):
        x = 48 + i * 376
        fg, sub, bg = (BG, ACCENT_DARK, ACCENT) if hot else (CREAM, MUTED, TILE)
        ts.append(f'''<g class="up" style="animation-delay:{.15 + i * .1:.2f}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{ACCENT if hot else LINE}"/>
<text x="{x + 22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>
<text x="{x + 22}" y="220" class="m" font-size="14" fill="{sub}">{E(small[0])}</text><text x="{x + 22}" y="242" class="m" font-size="14" fill="{sub}">{E(small[1])}</text></g>''')
    label = f"On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in my most productive month, {tiles[2][0]} as my record for a single day."
    w('stats', head(1200, 316, label) + DOTS + card(1200, 316) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{CREAM}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')


# ---------------------------------------------------------------- daily stack
def draw_stack():
    items = [
        ('codex', 'Codex', 'coding agent'),
        ('claudecode', 'Claude Code', 'terminal agent'),
        ('langgraph', 'LangGraph', 'agent workflows'),
        ('langchain', 'LangChain', 'LLM plumbing'),
        ('rag', 'RAG', 'answers from docs'),
        ('n8n', 'n8n', 'workflow automation'),
        ('make', 'Make.com', 'no-code automations'),
        ('python', 'Python', 'glue for everything'),
    ]
    W, H = 1200, 386
    tw, th, gx, gy = 264, 110, 16, 16
    tiles = []
    for i, (slug, label, tag) in enumerate(items):
        col, row = i % 4, i // 4
        x, y = 48 + col * (tw + gx), 108 + row * (th + gy)
        bx, by = x + 18, y + 24
        if slug == 'rag':
            mark = (f'<rect x="{bx + 6}" y="{by + 6}" width="50" height="50" rx="13" fill="{ACCENT}"/>'
                    f'<text x="{bx + 31}" y="{by + 37}" class="m" font-size="14" font-weight="800" fill="{BG}" text-anchor="middle">RAG</text>')
        else:
            mark = logo(slug, bx + 12, by + 12, 38)
        tiles.append(f'''<g class="up" style="animation-delay:{.15 + i * .06:.2f}s">
<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="16" fill="{TILE}" stroke="{LINE}"/>
<text x="{x + tw - 16}" y="{y + 32}" class="m" font-size="11" fill="#464650" text-anchor="end">{i + 1:02d}</text>
<rect x="{bx}" y="{by}" width="62" height="62" rx="16" fill="{BG}" stroke="{LINE}"/>
{mark}
<text x="{x + 96}" y="{y + 49}" class="m" font-size="17" font-weight="700" fill="{CREAM}">{E(label)}</text>
<text x="{x + 96}" y="{y + 72}" class="m" font-size="12.5" fill="{DIM}">{E(tag)}</text>
</g>''')
    label = 'My daily stack: ' + ', '.join(it[1] for it in items) + '.'
    w('stack', head(W, H, label) + DOTS + card(W, H) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{CREAM}">My <tspan fill="{ACCENT}">daily stack</tspan></text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">what I reach for every day</text>
{''.join(tiles)}
</svg>''')


# ---------------------------------------------------------------- heatmap (last 26 weeks)
def draw_heatmap(weeks, fmt):
    last = weeks[-26:]
    vals = sorted(n for wk in last for _, n in wk if n)
    cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]

    def shade(n):
        if not n:
            return '#17171c', '#3a3a42'
        lv = sum(n > c for c in cut)
        return [(ACCENT_L[0], '#A9CFE6'), (ACCENT_L[1], CREAM), (ACCENT_L[2], BG), (ACCENT_L[3], BG)][lv]

    cells, labels, seen = [], [], set()
    for ci, wk in enumerate(last):
        x = 48 + ci * 42.4
        for d, n in wk:
            if d.month not in seen and (d.day <= 7 or ci == 0):
                seen.add(d.month)
                labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="{MUTED}">{d.strftime("%b")}</text>')
            y = 128 + ((d.weekday() + 1) % 7) * 42.4
            bg, fg = shade(n)
            num = f'<text x="{x + 19:.1f}" y="{y + 24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>' if n else ''
            cells.append(f'<g class="pop" style="animation-delay:{ci * .025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>{num}</g>')
    six = sum(n for wk in last for _, n in wk)
    legend = ''.join(f'<rect x="{1000 + k * 22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate(['#17171c', ACCENT_L[0], ACCENT_L[1], ACCENT_L[2], ACCENT_L[3]]))
    css = ('.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}'
           '@keyframes pop{from{opacity:0;transform:scale(.4)}}')
    label = f'{fmt(six)} contributions in the last 6 months, shown per day.'
    w('heatmap', head(1200, 490, label, css) + DOTS + card(1200, 490) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{ACCENT}">{fmt(six)}<tspan fill="{CREAM}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{DIM}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{DIM}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{DIM}">more</text>
</svg>''')


# ---------------------------------------------------------------- months (last 12)
def draw_months(months, today, fmt, bk, full):
    keys = sorted(months)[-12:]
    top = max(months[k] for k in keys) or 1
    bars = []
    for i, k in enumerate(keys):
        n = months[k]
        h = max(3, 190 * n / top)
        x = 48 + i * 92.5
        y = 300 - h
        hot = k == bk
        tail = f'<text x="{x + 45:.1f}" y="346" class="m" font-size="12" fill="{DIM}" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''
        bars.append(f'''<rect x="{x + 12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{ACCENT if hot else '#2e2e36'}" class="bar" style="animation-delay:{.1 + i * .06:.2f}s"/>
<text x="{x + 45:.1f}" y="{y - 10:.1f}" class="m up" font-size="14" font-weight="600" fill="{ACCENT if hot else SOFT}" text-anchor="middle" style="animation-delay:{.5 + i * .06:.2f}s">{fmt(n)}</text>
<text x="{x + 45:.1f}" y="326" class="m" font-size="14" fill="{MUTED}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>{tail}''')
    first = next((months[k] for k in keys if months[k]), 0)
    peak = full[bk]
    css = ('.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}'
           '@keyframes gr{from{transform:scaleY(0)}}')
    label = f'Contributions per month over the last 12 months, from {first} to {fmt(peak)}.'
    w('months', head(1200, 370, label, css) + DOTS + card(1200, 370) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{CREAM}">From {first} to <tspan fill="{ACCENT}">{fmt(peak)}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{LINE}"/>
{''.join(bars)}
</svg>''')


# ---------------------------------------------------------------- terminal
def draw_terminal():
    lines = [('$', 'whoami', 'p'),
             ('', 'yordanos  ·  AI automation engineer  ·  Top Rated on Upwork', 'b'),
             ('', 'I turn manual work into automated systems.', 'o'),
             ('$', 'cat now.txt', 'p'),
             ('→', 'building AI automation at Brownmine AI', 'n'),
             ('→', 'Top Rated on Upwork · 16 jobs · 1,290+ hours', 'n'),
             ('→', 'going deeper into LangGraph + agentic workflows', 'n'),
             ('→', 'open to AI engineering roles', 'n')]
    y, out = 112, []
    for i, (p, t, k) in enumerate(lines):
        if k == 'p' and i:
            y += 12
        d = .4 + i * .35
        pc = ACCENT if p == '$' else DIM
        tc = {'p': CREAM, 'b': CREAM, 'o': BODY, 'n': SOFT}[k]
        fw = '700' if k in 'pb' else '400'
        out.append(f'<g class="ty" style="animation-delay:{d:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{E(p)}</text>' if p else '') +
                   f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{E(t)}</text></g>')
        y += 34
    H = y + 52
    out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines) * .35:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{ACCENT}">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="{ACCENT}" class="bl"/></g>')
    css = ('.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}'
           '.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}')
    label = ('whoami: Yordanos, AI automation engineer and Top Rated Upwork freelancer. I turn manual work into automated systems. '
             'Now: building AI automation at Brownmine AI, Top Rated on Upwork with 16 jobs and 1,290+ hours, going deeper into LangGraph and agentic workflows, open to AI engineering roles.')
    w('terminal', head(1200, H + 20, label, css) + DOTS + card(1200, H + 20) + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="{TERM}" stroke="{LINE}"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="{ACCENT}"/>
<text x="600" y="57" class="m" font-size="14" fill="{DIM}" text-anchor="middle">yordanos@yordi68: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{LINE}"/>
{''.join(out)}
</svg>''')


# ---------------------------------------------------------------- products
def draw_work_head():
    W, H = 1200, 132
    label = "Things I've built — open-source products and client systems."
    w('work-head', head(W, H, label) + DOTS + card(W, H) + f'''
<text x="48" y="44" class="m up" font-size="14" font-weight="600" fill="{ACCENT}" letter-spacing=".5">SELECTED WORK · 05 PRODUCTS</text>
<text x="46" y="98" class="s up" font-size="44" font-weight="800" letter-spacing="-1.4" fill="{CREAM}" style="animation-delay:.1s">Things I've built</text>
<text x="1152" y="58" class="m up" font-size="14" fill="{DIM}" text-anchor="end">open source + client work</text>
<text x="1152" y="88" class="m up" font-size="15" font-weight="600" fill="{ACCENT}" text-anchor="end" style="animation-delay:.2s">{SITE} →</text>
</svg>''')


def product_wide(name, idx, eyebrow, title, desc, tags, link_label, label):
    W, H = 580, 244
    w(name, head(W, H, label) + DOTS + card(W, H) + f'''
<text x="48" y="54" class="m up" font-size="13" font-weight="600" fill="{ACCENT}" letter-spacing=".5" style="animation-delay:.05s">{E(eyebrow)}</text>
{pill(428, 36, link_label, w=104, h=34, size=14)}
<text x="48" y="106" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{CREAM}" style="animation-delay:.12s">{E(title)}</text>
<text x="48" y="142" class="s up" font-size="17" fill="{BODY}" style="animation-delay:.2s">{E(desc[0])}</text>
<text x="48" y="166" class="s up" font-size="17" fill="{BODY}" style="animation-delay:.24s">{E(desc[1])}</text>
{chips_row(tags, 48, 190, size=12.5, h=28)}
</svg>''')


def product_narrow(name, eyebrow, title, desc, tags, label, two_line_title=False):
    W, H = 368, 244
    if two_line_title:
        title_svg = (f'<text x="34" y="94" class="s up" font-size="24" font-weight="800" letter-spacing="-.7" fill="{CREAM}" style="animation-delay:.12s">{E(title[0])}</text>'
                     f'<text x="34" y="122" class="s up" font-size="24" font-weight="800" letter-spacing="-.7" fill="{CREAM}" style="animation-delay:.16s">{E(title[1])}</text>')
    else:
        title_svg = f'<text x="34" y="108" class="s up" font-size="25" font-weight="800" letter-spacing="-.7" fill="{CREAM}" style="animation-delay:.12s">{E(title[0])}</text>'
    w(name, head(W, H, label) + DOTS + card(W, H) + f'''
<text x="34" y="52" class="m up" font-size="12.5" font-weight="600" fill="{ACCENT}" letter-spacing=".5" style="animation-delay:.05s">{E(eyebrow)}</text>
{pill(242, 34, 'Upwork →', w=92, h=32, size=13)}
{title_svg}
<text x="34" y="152" class="s up" font-size="15" fill="{BODY}" style="animation-delay:.22s">{E(desc[0])}</text>
<text x="34" y="173" class="s up" font-size="15" fill="{BODY}" style="animation-delay:.26s">{E(desc[1])}</text>
{chips_row(tags, 34, 192, size=12, h=26, pad=11, gap=7)}
</svg>''')


def draw_products():
    draw_work_head()
    product_wide('work-ai-film', '01', '01 · OPEN SOURCE', 'AI Film Pipeline',
                 ['From one storyboard JSON to a 65-second Amharic film:', 'keyframes, voiceover, score, subtitles — one command.'],
                 ['Python', 'FFmpeg', 'Cloudflare Workers AI', 'Gemini'], 'GitHub →',
                 'AI Film Pipeline — open-source pipeline that turns one storyboard JSON into a 65-second Amharic film with keyframes, voiceover, score and subtitles. View on GitHub.')
    product_wide('work-routed-harness', '02', '02 · OPEN SOURCE', 'Routed Harness',
                 ['Model-routing harness: cheap models for routine work,', 'automatic escalation when a task needs more muscle.'],
                 ['Python', 'Node.js', 'LLM routing'], 'GitHub →',
                 'Routed Harness — open-source model-routing harness: cheap models for routine work, automatic escalation when a task needs more muscle. View on GitHub.')
    product_narrow('work-wholesale-po', '03 · CLIENT WORK', ['Wholesale PO & Supply', 'Chain Automation'],
                   ['PO and supply-chain automation for', 'a wholesale client on VC4 inventory.'],
                   ['n8n', 'Make', 'VC4'],
                   'Wholesale PO & Supply Chain Automation — PO and supply-chain automation for a wholesale client on VC4 inventory. View on Upwork.', two_line_title=True)
    product_narrow('work-pets-kitchen', '04 · CLIENT WORK', ["Pet's Kitchen"],
                   ['Pet-meal subscription frontend —', 'Phase 1 shipped; 5.0 client review.'],
                   ['Vue', 'Tailwind', 'Pinia', 'Axios'],
                   "Pet's Kitchen — pet-meal subscription frontend; Phase 1 shipped with a 5.0 client review. View on Upwork.")
    product_narrow('work-adavia', '05 · CLIENT WORK', ['Adavia'],
                   ['Family-tree builder: add family data,', 'render the tree with GSAP + JSON API.'],
                   ['Vue', 'GSAP', 'JSON API'],
                   'Adavia — family-tree builder: add family data and render the tree with GSAP and a JSON API. View on Upwork.')


# ---------------------------------------------------------------- main
def main():
    draw_hero()
    draw_buttons()
    cal, weeks = fetch_calendar()
    days = [d for wk in weeks for d in wk]
    today = days[-1][0]
    fmt = lambda n: f'{n:,}'
    months = defaultdict(int)
    for d, n in days:
        months[(d.year, d.month)] += n
    full = {k: v for k, v in months.items() if k != (today.year, today.month)}
    if not full:
        full = dict(months)
    bk = max(full, key=full.get)
    stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'
    yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
    bd_day, bd_n = max(yr, key=lambda x: x[1])

    draw_stats(cal, weeks, today, fmt, stamp, bk, full, bd_day, bd_n)
    draw_stack()
    draw_heatmap(weeks, fmt)
    draw_months(months, today, fmt, bk, full)
    draw_terminal()
    draw_products()
    print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk], '| record day:', bd_day, bd_n)


if __name__ == '__main__':
    main()
