# بوست تهنئة موسمي بروح المناسبة (ألوان ورموز كل مناسبة) + لوجو IMOO صغير
# python3 social/render_greeting.py <season-key> [out.jpg]  ->  social/posts/<date>-greet-<key>.jpg
import json, os, sys, html, datetime, base64, random, math
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
key = sys.argv[1]
S = {s['key']: s for s in json.load(open(os.path.join(d, 'seasons.json'), encoding='utf-8'))['seasons']}[key]
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
e = html.escape
W, H = 1080, 1350
rnd = random.Random(key)
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))

# ---------- رموز SVG ----------
def lantern(x, y, s=1.0, body='#E9C46A', glass='#FFE8A3', rope=260):
    return f'''<g transform="translate({x},{y}) scale({s})">
<line x1="0" y1="{-rope}" x2="0" y2="0" stroke="{body}" stroke-width="3"/>
<circle cx="0" cy="6" r="9" fill="none" stroke="{body}" stroke-width="5"/>
<path d="M-34 40 L34 40 L22 18 L-22 18 Z" fill="{body}"/>
<path d="M-40 40 L40 40 L46 150 L-46 150 Z" fill="{glass}" opacity=".9"/>
<path d="M-40 40 L40 40 L46 150 L-46 150 Z" fill="none" stroke="{body}" stroke-width="6"/>
<line x1="0" y1="40" x2="0" y2="150" stroke="{body}" stroke-width="4"/><line x1="-22" y1="40" x2="-24" y2="150" stroke="{body}" stroke-width="3"/><line x1="22" y1="40" x2="24" y2="150" stroke="{body}" stroke-width="3"/>
<path d="M-50 150 L50 150 L30 178 L-30 178 Z" fill="{body}"/>
<path d="M-10 178 L10 178 L0 205 Z" fill="{body}"/>
<ellipse cx="0" cy="95" rx="70" ry="80" fill="{glass}" opacity=".18"/></g>'''

def crescent(x, y, r, color='#E9C46A', bg='#0b1a33'):
    return f'<g><circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/><circle cx="{x + r * .42}" cy="{y - r * .18}" r="{r * .86}" fill="{bg}"/></g>'

def stars(n, color='#FFE8A3', y0=0, y1=700):
    out = []
    for _ in range(n):
        x, y, r = rnd.randint(40, W - 40), rnd.randint(y0, y1), rnd.uniform(1.5, 4.5)
        if 520 < y < 900 and 120 < x < 960: continue
        out.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{color}" opacity="{rnd.uniform(.4, 1):.2f}"/>')
    for _ in range(6):
        x, y, s = rnd.randint(60, W - 60), rnd.randint(y0, y1), rnd.uniform(8, 16)
        out.append(f'<path d="M{x} {y - s} L{x + s * .25} {y - s * .25} L{x + s} {y} L{x + s * .25} {y + s * .25} L{x} {y + s} L{x - s * .25} {y + s * .25} L{x - s} {y} L{x - s * .25} {y - s * .25} Z" fill="{color}"/>')
    return ''.join(out)

def confetti(n, colors, y0=0, y1=H):
    out = []
    for _ in range(n):
        x, y, c = rnd.randint(0, W), rnd.randint(y0, y1), rnd.choice(colors)
        if 470 < y < 960 and 90 < x < 990: continue
        k = rnd.random()
        if k < .4: out.append(f'<rect x="{x}" y="{y}" width="{rnd.randint(10, 22)}" height="{rnd.randint(6, 10)}" fill="{c}" transform="rotate({rnd.randint(0, 180)} {x} {y})"/>')
        elif k < .7: out.append(f'<circle cx="{x}" cy="{y}" r="{rnd.randint(5, 10)}" fill="{c}"/>')
        else: out.append(f'<path d="M{x} {y} q 15 -20 30 0 t 30 0" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round" transform="rotate({rnd.randint(0, 180)} {x} {y})"/>')
    return ''.join(out)

def flag_wave(y, h=300, op=1):
    # علم مصر متموج: أحمر/أبيض/أسود
    def band(off, color):
        p = f'M0 {y + off} ' + ' '.join(f'Q {i * 270 + 135} {y + off + (40 if i % 2 else -40)} {(i + 1) * 270} {y + off}' for i in range(4))
        p += f' L{W} {y + off + h / 3 + 2} ' + ' '.join(f'Q {W - i * 270 - 135} {y + off + h / 3 + (40 if (3 - i) % 2 else -40)} {W - (i + 1) * 270} {y + off + h / 3}' for i in range(4)) + ' Z'
        return f'<path d="{p}" fill="{color}"/>'
    eagle = f'<g transform="translate({W / 2},{y + h / 2 - 4})"><path d="M0 -38 C 14 -38 18 -24 12 -14 L 40 -26 L 30 6 L 14 0 L 18 30 L 0 40 L -18 30 L -14 0 L -30 6 L -40 -26 L -12 -14 C -18 -24 -14 -38 0 -38 Z" fill="#C09300"/></g>'
    return f'<g opacity="{op}">' + band(0, '#CE1126') + band(h / 3, '#FFFFFF') + band(2 * h / 3, '#000000') + eagle + '</g>'

def fireworks(cx, cy, r, color, rays=18):
    out = []
    for i in range(rays):
        a = 2 * math.pi * i / rays
        x1, y1 = cx + math.cos(a) * r * .25, cy + math.sin(a) * r * .25
        x2, y2 = cx + math.cos(a) * r, cy + math.sin(a) * r
        out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="4" stroke-linecap="round"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="5" fill="{color}"/>')
    return ''.join(out)

def flower(x, y, s, petal, center='#F4D35E'):
    ps = ''.join(f'<ellipse cx="0" cy="-{30 * s:.0f}" rx="{17 * s:.0f}" ry="{30 * s:.0f}" fill="{petal}" transform="rotate({a})"/>' for a in range(0, 360, 60))
    return f'<g transform="translate({x},{y})">{ps}<circle r="{14 * s:.0f}" fill="{center}"/></g>'

def egg(x, y, s, c1, c2):
    return f'<g transform="translate({x},{y}) scale({s})"><ellipse rx="38" ry="50" fill="{c1}"/><path d="M-36 -6 Q -18 -18 0 -6 T 36 -6" stroke="{c2}" stroke-width="8" fill="none"/><path d="M-30 18 Q -15 8 0 18 T 30 18" stroke="#fff" stroke-width="6" fill="none"/></g>'

def mountains(y, c1, c2):
    return (f'<path d="M0 {y} L180 {y - 220} L330 {y - 90} L520 {y - 330} L720 {y - 120} L880 {y - 250} L{W} {y - 60} L{W} {H} L0 {H} Z" fill="{c1}"/>'
            f'<path d="M0 {y + 70} L260 {y - 60} L460 {y + 30} L700 {y - 110} L{W} {y + 40} L{W} {H} L0 {H} Z" fill="{c2}"/>')

def helmet(x, y, s=1):
    return f'''<g transform="translate({x},{y}) scale({s})"><path d="M-150 40 C -150 -110 150 -110 150 40 Z" fill="#F7C531"/>
<path d="M-30 -96 L30 -96 L24 40 L-24 40 Z" fill="#E5B21E"/><rect x="-190" y="30" width="380" height="34" rx="17" fill="#F2B705"/>
<path d="M-150 40 C -150 -110 150 -110 150 40" fill="none" stroke="#D49D00" stroke-width="6"/></g>'''

def mosque(y, color, op=.25):
    return (f'<g fill="{color}" opacity="{op}"><path d="M300 {y} L300 {y - 160} Q 540 {y - 420} 780 {y - 160} L780 {y} Z"/>'
            f'<rect x="150" y="{y - 330}" width="44" height="330"/><path d="M146 {y - 330} L172 {y - 400} L198 {y - 330} Z"/>'
            f'<rect x="886" y="{y - 330}" width="44" height="330"/><path d="M882 {y - 330} L908 {y - 400} L934 {y - 330} Z"/>'
            f'<rect x="0" y="{y}" width="{W}" height="{H - y}"/></g>')

# ---------- ثيمات المناسبات ----------
T = {
 'ramadan':   dict(bg='linear-gradient(180deg,#0b1a33 0%,#12345a 60%,#1d4e6b 100%)', ink='#F1D18A', sub='#F5F1EA', font='ruqaa', logo='white',
                  art=lambda: stars(70, '#FFE8A3', 0, 760) + crescent(820, 230, 110, '#F1D18A', '#0f2440') + lantern(200, 260, 1.1) + lantern(330, 150, .8) + lantern(900, 520, .7, rope=300) + mosque(1350, '#F1D18A', .12)),
 'eid-fitr':  dict(bg='linear-gradient(180deg,#FFF6E5 0%,#FDE8C8 100%)', ink='#0F2340', sub='#7a5a2e', font='ruqaa', logo='navy',
                  art=lambda: confetti(120, ['#E76F51', '#2A9D8F', '#E9C46A', '#F4A261', '#264653', '#D8C3A5']) + lantern(170, 250, 1, '#C9A227', '#FFF1C1') + lantern(910, 230, .9, '#2A9D8F', '#D9F2EE')),
 'eid-adha':  dict(bg='linear-gradient(180deg,#0F3B3A 0%,#155E5A 100%)', ink='#F1D18A', sub='#F5F1EA', font='ruqaa', logo='white',
                  art=lambda: stars(50, '#F1D18A', 0, 600) + lantern(180, 240, 1, '#F1D18A', '#FFF1C1') + lantern(900, 200, .85, '#F1D18A', '#FFF1C1') + crescent(540, 200, 70, '#F1D18A', '#103f3d') + mosque(1350, '#F1D18A', .12)),
 'arafat':    dict(bg='linear-gradient(180deg,#F9D29D 0%,#F6B17A 45%,#E98C5A 100%)', ink='#4a2511', sub='#4a2511', font='ruqaa', logo='white', ftc='#FFE9B8',
                  art=lambda: '<circle cx="540" cy="430" r="160" fill="#FFE9B8" opacity=".9"/>' + mountains(1180, '#B5643A', '#8B4A2A')),
 'hijri-new-year': dict(bg='linear-gradient(180deg,#081428 0%,#173a5e 100%)', ink='#F1D18A', sub='#F5F1EA', font='ruqaa', logo='white',
                  art=lambda: stars(90, '#FFE8A3', 0, 900) + crescent(540, 300, 140, '#F1D18A', '#0c1d37') + mosque(1350, '#F1D18A', .14)),
 'mawlid':    dict(bg='linear-gradient(180deg,#FBF7EF 0%,#F1E8D6 100%)', ink='#1F6F5C', sub='#6b5a3a', font='ruqaa', logo='navy',
                  art=lambda: lantern(220, 240, 1, '#C9A227', '#FFF1C1') + lantern(540, 160, .8, '#1F6F5C', '#D9F2EE') + lantern(860, 240, 1, '#C9A227', '#FFF1C1') + mosque(1350, '#1F6F5C', .10)),
 'mothers-day': dict(bg='linear-gradient(180deg,#FDE2E4 0%,#FAD0D6 100%)', ink='#8E2C48', sub='#8E2C48', font='ruqaa', logo='navy',
                  art=lambda: ''.join(flower(rnd.randint(60, 1020), rnd.choice([rnd.randint(60, 380), rnd.randint(1000, 1180)]), rnd.uniform(.8, 1.6), rnd.choice(['#F28FA6', '#E5677F', '#FFFFFF', '#F7B2C2'])) for _ in range(16))),
 'new-year':  dict(bg='radial-gradient(ellipse at 50% 35%,#1d2f55 0%,#0b1529 75%)', ink='#F1D18A', sub='#F5F1EA', font='ruqaa', logo='white', big='2027',
                  art=lambda: fireworks(220, 260, 140, '#F1D18A') + fireworks(860, 200, 110, '#E76F51') + fireworks(760, 470, 80, '#8EC5FF') + fireworks(300, 560, 70, '#F4A261') + confetti(70, ['#F1D18A', '#D8C3A5', '#ffffff'], 0, 1350)),
 'sham-el-nessim': dict(bg='linear-gradient(180deg,#E8F6EF 0%,#CDEBD8 100%)', ink='#1F6F3F', sub='#2f5a3d', font='messiri', logo='navy',
                  art=lambda: ''.join(egg(x, 1120 + rnd.randint(-30, 30), rnd.uniform(1, 1.4), c1, c2) for x, c1, c2 in [(160, '#F4A261', '#E76F51'), (360, '#8EC5FF', '#3A86FF'), (560, '#F7B2C2', '#E5677F'), (760, '#B9E769', '#2A9D8F'), (940, '#FFD166', '#F4A261')]) + ''.join(flower(rnd.randint(60, 1020), rnd.randint(60, 300), rnd.uniform(.7, 1.2), rnd.choice(['#FFD166', '#F7B2C2', '#ffffff'])) for _ in range(10))),
 'labour-day': dict(bg='linear-gradient(180deg,#D7263D 0%,#B5172B 100%)', ink='#FFFFFF', sub='#FFE8E8', font='kufi', logo='white',
                  art=lambda: helmet(540, 330, 1.3)),
}
for k in ('police-day', 'sinai', 'june-30', 'july-23', 'october-6'):
    T[k] = dict(bg='linear-gradient(180deg,#FFFFFF 0%,#F4F4F4 100%)', ink='#111111', sub='#333333', font='kufi', logo='navy',
                art=(lambda kk: (lambda: flag_wave(90, 330) + (mountains(1350, '#E9D3B0', '#D9BC8C') if kk == 'sinai' else '')))(k))
th = T[key]
fonts = {'ruqaa': ('R', 'aref-ruqaa-arabic-700-normal.woff2', 128), 'kufi': ('K', 'reem-kufi-arabic-700-normal.woff2', 112), 'messiri': ('E', 'el-messiri-arabic-700-normal.woff2', 112)}
ff, ffile, fsize = fonts[th['font']]
logo = b64(os.path.join(root, 'assets', 'IMOO-horizontal-%s-transparent.svg' % th['logo']))
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']
big = ('<div class="big">%s</div>' % th['big']) if th.get('big') else ''
top = 560 if key not in ('police-day', 'sinai', 'june-30', 'july-23', 'october-6', 'labour-day') else 600
if key == 'arafat': top = 640
if key == 'new-year': top = 520
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{{font-family:{ff};src:{font(ffile)}}}@font-face{{font-family:T;font-weight:500;src:{font('tajawal-arabic-500-normal.woff2')}}}@font-face{{font-family:M;font-weight:700;src:{font('montserrat-latin-700-normal.woff2')}}}
*{{margin:0;box-sizing:border-box}}html,body{{overflow:hidden}}body{{width:{W}px;height:{H}px;position:relative;background:{th['bg']};font-family:T}}
svg{{position:absolute;inset:0}}
.c{{position:absolute;left:70px;right:70px;top:{top}px;text-align:center}}
.big{{font-family:M;font-size:190px;color:{th['ink']};letter-spacing:6px;line-height:1;margin-bottom:10px;text-shadow:0 4px 30px #0006}}
h1{{font-family:{ff};font-weight:400;font-size:{fsize}px;color:{th['ink']};line-height:1.35}}
p{{font-size:42px;color:{th['sub']};margin-top:22px;line-height:1.6}}
.ft{{position:absolute;bottom:60px;left:70px;right:70px;display:flex;align-items:center;justify-content:space-between;direction:ltr}}
.ft img{{height:74px}}.ft b{{font-family:M;font-size:34px;color:{th.get('ftc', th['ink'])};opacity:.9}}
</style></head><body><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{th['art']()}</svg>
<div class="c">{big}<h1>{e(S['title'])}</h1><p>{e(S['sub'])}</p></div>
<div class="ft"><img src="data:image/svg+xml;base64,{logo}"><b>{e(phone)}</b></div></body></html>'''
tmp = os.path.join(d, '_greet_%s.html' % key); open(tmp, 'w', encoding='utf-8').write(doc)
os.makedirs(os.path.join(d, 'posts'), exist_ok=True)
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, 'posts', '%s-greet-%s.jpg' % (datetime.date.today().isoformat(), key))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    pg.goto('file://' + tmp); pg.wait_for_timeout(700); pg.screenshot(path=out, type='jpeg', quality=92); b.close()
os.remove(tmp); print(out); print(C['SITE_URL'].rstrip('/') + '/social/posts/' + os.path.basename(out))
