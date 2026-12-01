# بوست تهنئة موسمي بهوية IMOO: python3 social/render_greeting.py <season-key>  ->  social/posts/<date>-greet-<key>.jpg
import json, os, sys, html, datetime, base64
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
key = sys.argv[1]
S = {s['key']: s for s in json.load(open(os.path.join(d, 'seasons.json'), encoding='utf-8'))['seasons']}[key]
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
e = html.escape
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))
logo = b64(os.path.join(root, 'assets', 'IMOO-primary-white-transparent.svg'))
pat = b64(os.path.join(root, 'assets', 'IMOO-pattern-tile-navy.svg'))
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']
W, H = 1080, 1350
doc = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:800;src:%s}@font-face{font-family:T;font-weight:500;src:%s}@font-face{font-family:M;font-weight:700;src:%s}
*{box-sizing:border-box;margin:0}html,body{overflow:hidden}body{width:%dpx;height:%dpx;position:relative;background:radial-gradient(ellipse at 50%% 40%%,#1b3560 0,#0F2340 70%%);font-family:T}
.pat{position:absolute;inset:0;background:url(data:image/svg+xml;base64,%s) repeat;background-size:220px;opacity:.07;filter:invert(1)}
.frame{position:absolute;inset:0;border:30px solid #0F2340}.frame:after{content:"";position:absolute;inset:10px;border:2px solid #D8C3A5;border-radius:6px}
.logo{position:absolute;top:110px;left:50%%;transform:translateX(-50%%);height:210px}
.c{position:absolute;left:90px;right:90px;top:520px;text-align:center}
.orn{width:180px;height:2px;background:#D8C3A5;margin:0 auto 46px;position:relative}.orn:after{content:"";position:absolute;left:50%%;top:-7px;width:14px;height:14px;background:#D8C3A5;transform:translateX(-50%%) rotate(45deg)}
h1{font-size:104px;font-weight:800;color:#D8C3A5;line-height:1.2}
p{font-size:44px;font-weight:500;color:#F5F1EA;margin-top:34px;line-height:1.6}
.pill{position:absolute;bottom:90px;left:50%%;transform:translateX(-50%%);display:flex;align-items:center;gap:14px;border:2px solid #D8C3A5;border-radius:999px;padding:12px 34px;direction:ltr}
.pill b{font-family:M;font-size:40px;color:#D8C3A5}
</style></head><body><div class="pat"></div><div class="frame"></div>
<img class="logo" src="data:image/svg+xml;base64,%s">
<div class="c"><div class="orn"></div><h1>%s</h1><p>%s</p></div>
<div class="pill"><b>%s</b></div></body></html>''' % (font('tajawal-arabic-800-normal.woff2'), font('tajawal-arabic-500-normal.woff2'), font('montserrat-latin-700-normal.woff2'),
    W, H, pat, logo, e(S['title']), e(S['sub']), e(phone))
tmp = os.path.join(d, '_greet.html'); open(tmp, 'w', encoding='utf-8').write(doc)
os.makedirs(os.path.join(d, 'posts'), exist_ok=True)
out = os.path.join(d, 'posts', '%s-greet-%s.jpg' % (datetime.date.today().isoformat(), key))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    pg.goto('file://' + tmp); pg.wait_for_timeout(800); pg.screenshot(path=out, type='jpeg', quality=92); b.close()
os.remove(tmp); print(out); print(C['SITE_URL'].rstrip('/') + '/social/posts/' + os.path.basename(out))
