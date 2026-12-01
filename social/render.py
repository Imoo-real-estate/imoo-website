# يعمل صورة البوست اليومي 1080x1350 بهوية IMOO (اللوجو + رقم التواصل)
# التشغيل: python3 social/render.py <project-id>   → social/posts/<date>-<id>.png
import json, os, sys, html, datetime, subprocess, time, base64
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
pid = sys.argv[1]
P = {p['id']: p for p in json.load(open(os.path.join(root, 'projects.json'), encoding='utf-8'))}
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
p = P[pid]; e = html.escape
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))
logo = b64(os.path.join(root, 'assets', 'IMOO-horizontal-white-transparent.svg'))
pattern = b64(os.path.join(root, 'assets', 'IMOO-pattern-tile-navy.svg'))
facts = []
if not p.get('sample'):
    if p.get('areaFrom'): facts.append(('المساحات', 'من %s م²' % p['areaFrom']))
    if p.get('downAmount'): facts.append(('المقدم', 'من %s جنيه' % format(int(p['downAmount']), ',')))
    elif p.get('downPct') is not None: facts.append(('المقدم', '%g%%' % p['downPct'] if p['downPct'] else 'بدون مقدم'))
    if p.get('years'): facts.append(('التقسيط', 'لحد %s سنين' % p['years']))
    if p.get('ppm'): facts.append(('سعر المتر', 'من %s جنيه' % format(int(p['ppm']), ',')))
    elif p.get('delivery'): facts.append(('التسليم', str(p['delivery'])))
facts = facts[:4]
hl = p.get('highlights', [])[: (4 - len(facts)) if len(facts) < 4 else 0] if len(facts) < 3 else []
types = '، '.join(p['types'])
doc = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:500;src:%s}@font-face{font-family:T;font-weight:500;src:%s;unicode-range:U+0000-00FF}
@font-face{font-family:T;font-weight:800;src:%s}@font-face{font-family:T;font-weight:800;src:%s;unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:700;src:%s}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:T;background:#0F2340 url(data:image/svg+xml;base64,%s);background-size:300px;color:#F5F1EA;display:flex;flex-direction:column;overflow:hidden}
.top{display:flex;justify-content:space-between;align-items:center;padding:60px 70px 0}.top img{height:84px}.tag{border:2px solid #D8C3A5;color:#D8C3A5;border-radius:999px;padding:10px 28px;font-size:30px;font-weight:500}
.main{flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 70px}
.city{color:#D8C3A5;font-size:40px;font-weight:500}h1{font-size:118px;line-height:1.05;font-weight:800;color:#fff;margin:14px 0 6px}.en{font-family:M;font-size:54px;color:#D8C3A5;direction:ltr;text-align:right}
.types{font-size:34px;color:#C9D0DC;margin-top:18px}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:46px}.f{background:#ffffff10;border:1.5px solid #D8C3A566;border-radius:26px;padding:22px 28px}.f span{display:block;color:#D8C3A5;font-size:28px}.f b{font-size:46px;font-weight:800;color:#fff}
ul{margin-top:40px;padding:0;list-style:none}li{font-size:40px;margin:14px 0;padding-right:44px;position:relative}li:before{content:"";position:absolute;right:0;top:20px;width:18px;height:18px;border-radius:50%%;background:#D8C3A5}
.bar{background:#D8C3A5;color:#0F2340;display:flex;align-items:center;justify-content:space-between;padding:40px 70px}.bar .l{font-size:34px;font-weight:800}.bar .ph{font-family:M;font-size:64px;font-weight:700;direction:ltr;display:flex;align-items:center;gap:18px}
.bar svg{width:58px;height:58px}
</style></head><body>
<div class="top"><img src="data:image/svg+xml;base64,%s"><span class="tag">%s</span></div>
<div class="main"><div class="city">📍 %s</div><h1>%s</h1><div class="en">%s</div><div class="types">%s</div>%s%s</div>
<div class="bar"><div class="l">للحجز والاستفسار<br>كلمنا دلوقتي</div><div class="ph"><svg viewBox="0 0 24 24"><path fill="#0F2340" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm0 18.15c-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 4.54 0 8.24 3.7 8.24 8.24 0 4.55-3.7 8.24-8.24 8.24Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.17.24-.64.8-.78.97-.15.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.28Z"/></svg>%s</div></div>
</body></html>''' % (font('tajawal-arabic-500-normal.woff2'), font('tajawal-latin-500-normal.woff2'), font('tajawal-arabic-800-normal.woff2'), font('tajawal-latin-800-normal.woff2'), font('montserrat-latin-700-normal.woff2'),
    pattern, logo, e('مشروع جديد'), e(p['city']), e(p['name']), e(p.get('nameEn', '')), e(types),
    ('<div class="facts">%s</div>' % ''.join('<div class="f"><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in facts)) if facts else '',
    ('<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in (hl or p.get('highlights', [])[:3] if not facts else hl))) if (hl or not facts) else '', e(phone))
tmp = os.path.join(d, '_post.html'); open(tmp, 'w', encoding='utf-8').write(doc)
out = os.path.join(d, 'posts', '%s-%s.png' % (datetime.date.today().isoformat(), pid))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    pg.goto('file://' + tmp); pg.wait_for_timeout(600); pg.screenshot(path=out); b.close()
os.remove(tmp)
print(out)
print(C['SITE_URL'].rstrip('/') + '/social/posts/' + os.path.basename(out))
