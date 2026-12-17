# ستوري "عرض لونش" مقاس 1080x1920: نفس بيانات بوست الساعة 3 (social/offers.json) بتصميم طولي للستوري
# بيشتغل على GitHub Actions: python3 social/render_story.py <offer-id>
# البيانات في social/offers.json. من غير "all" بيرسم الصورة المختارة (pick) بس، ومع "all" بيرسم كل الصور المرشحة للمراجعة.
import json, os, sys, html, base64, urllib.request, mimetypes, io
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
oid = sys.argv[1]; every = False
O = {o['id']: o for o in json.load(open(os.path.join(d, 'offers.json'), encoding='utf-8'))}
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
o = O[oid]; e = html.escape

def fetch(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': u.split('/')[0] + '//' + u.split('/')[2] + '/'}), timeout=40)
        data = r.read(); mime = r.headers.get_content_type() or ''
        print('got', u[:90], r.status, len(data), mime)
        if len(data) > 8000:
            from PIL import Image
            im = Image.open(io.BytesIO(data)).convert('RGB'); bf = io.BytesIO(); im.save(bf, 'JPEG', quality=92)
            return bf.getvalue(), im.size
    except Exception as ex: print('skip', u[:90], ex)
    return None, None

imgs = o['images']
want = range(len(imgs)) if every else [o.get('pick', 0)]
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))
logo = b64(os.path.join(root, 'assets', 'IMOO-horizontal-white-transparent.svg'))
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']

plogo = ''
if o.get('logo'):
    ld, _ = fetch(o['logo'])
    if ld:
        try:
            from PIL import Image
            r = urllib.request.urlopen(urllib.request.Request(o['logo'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
            im = Image.open(io.BytesIO(r)).convert('RGBA'); opaque = im.getchannel('A').getextrema()[0] == 255
            bb = im.getchannel('A').getbbox()
            if bb: im = im.crop(bb)
            bf = io.BytesIO(); im.save(bf, 'PNG')
            plogo = '<img class="plogo%s" src="data:image/png;base64,%s">' % (' card' if opaque else '', base64.b64encode(bf.getvalue()).decode())
        except Exception as ex: print('logo skip', ex)

name = o['name']
latin = not any('\u0600' <= ch <= '\u06FF' for ch in name)
title = plogo or '<div class="nm %s">%s</div>' % ('lat' if latin else 'ar', e(name))
dp = o['dp']; yrs = o['years']
dp_html = '<div class="lbl">%s</div><div class="big"><span class="num">%s</span><span class="pc">%%</span></div>' % ('مقدم يبدأ من', dp)
yr_word = 'سنوات' if yrs <= 10 else 'سنة'
yr_html = '<div class="lbl">تقسيط حتى</div><div class="big"><span class="num">%s</span><span class="unit">%s</span></div>' % (yrs, yr_word)
wa = '<path fill="#D8C3A5" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm0 18.15c-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 4.54 0 8.24 3.7 8.24 8.24 0 4.55-3.7 8.24-8.24 8.24Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.17.24-.64.8-.78.97-.15.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.28Z"/>'
W, H = 1080, 1920
doc = '''<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:800;src:%s}@font-face{font-family:T;font-weight:500;src:%s}
@font-face{font-family:M;font-weight:700;src:%s}@font-face{font-family:M;font-weight:600;src:%s}
*{box-sizing:border-box;margin:0}body{width:%dpx;height:%dpx;overflow:hidden;position:relative;direction:rtl;background:#0F2340;font-family:T}
.bgw{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden}
.bg{position:absolute;left:0;right:0;top:0;height:1400px;transform:scale(1.12);background:url(@@IMG@@) center/cover no-repeat;filter:blur(28px) brightness(.55)}
.ph{position:absolute;left:0;right:0;top:440px;height:840px;background:url(@@IMG@@) center/cover no-repeat;box-shadow:0 10px 40px #0009}
.top{position:absolute;left:0;right:0;top:0;height:470px;background:linear-gradient(#0F2340e6,#0F234000)}
.fade{position:absolute;left:0;right:0;top:1200px;height:140px;background:linear-gradient(#0F234000,#0F2340)}
.head{position:absolute;top:190px;left:0;right:0;text-align:center}
.nm{color:#fff;text-shadow:0 3px 18px #000a;line-height:1.05}.nm.lat{font-family:M;font-weight:700;font-size:92px;letter-spacing:5px;text-transform:uppercase;direction:ltr}.nm.ar{font-weight:800;font-size:90px}
.tag{position:absolute;top:110px;left:50%%;transform:translateX(-50%%);background:#D8C3A5;color:#0F2340;font-weight:800;font-size:34px;padding:6px 30px;border-radius:999px}
.rule{width:120px;height:3px;background:#D8C3A5;margin:22px auto 16px}
.city{font-weight:500;font-size:34px;color:#F3E9DC;text-shadow:0 2px 10px #000a}
.plogo{max-width:520px;max-height:170px;object-fit:contain;filter:drop-shadow(0 3px 14px #000c)}.plogo.card{background:#fff;border-radius:20px;padding:14px 26px;max-height:150px;filter:none;box-shadow:0 6px 24px #0008}
.band{position:absolute;left:0;right:0;bottom:0;height:580px;background:#0F2340}
.band:before{content:"";position:absolute;left:70px;right:70px;top:0;height:2px;background:#D8C3A5}
.offer{position:absolute;top:34px;left:60px;right:60px;display:flex;justify-content:center;align-items:center}
.blk{flex:1;text-align:center}.sep{width:2px;height:150px;background:#D8C3A566}
.lbl{font-weight:800;font-size:40px;color:#fff}
.big{color:#D8C3A5;line-height:1;margin-top:6px;display:flex;justify-content:center;align-items:baseline;gap:10px;direction:rtl}
.big .num{font-family:M;font-weight:700;font-size:136px}.big .pc{font-family:M;font-weight:700;font-size:84px;order:-1}
.big .unit{font-weight:800;font-size:56px}
.cta{position:absolute;left:0;right:0;top:300px;text-align:center;font-weight:800;font-size:44px;color:#fff}
.foot{position:absolute;left:60px;right:60px;bottom:100px;display:flex;justify-content:space-between;align-items:center}
.foot img{height:70px}
.pill{display:flex;align-items:center;gap:12px;border:2px solid #D8C3A5;border-radius:999px;padding:8px 26px 8px 18px;direction:ltr}
.pill svg{width:40px;height:40px}.pill b{font-family:M;font-weight:700;font-size:40px;color:#fff;letter-spacing:.5px}
</style></head><body><div class="bgw"><div class="bg"></div></div><div class="ph"></div><div class="top"></div><div class="fade"></div>
<div class="tag">لونش جديد</div><div class="head">%s<div class="rule"></div><div class="city">%s</div></div>
<div class="band"><div class="offer"><div class="blk">%s</div><div class="sep"></div><div class="blk">%s</div></div>
<div class="cta">تواصل معنا الآن لمعرفة التفاصيل</div><div class="foot"><img src="data:image/svg+xml;base64,%s"><span class="pill"><svg viewBox="0 0 24 24">%s</svg><b>%s</b></span></div></div>
</body></html>''' % (font('tajawal-arabic-800-normal.woff2'), font('tajawal-arabic-500-normal.woff2'), font('montserrat-latin-700-normal.woff2'), font('montserrat-latin-600-normal.woff2'),
    W, H, title, e(o['city']), dp_html, yr_html, logo, wa, e(phone))
tmp = os.path.join(d, '_story.html'); os.makedirs(os.path.join(d, 'posts'), exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    for k in want:
        if k >= len(imgs): continue
        dt, sz = fetch(imgs[k])
        if not dt: continue
        open(tmp, 'w', encoding='utf-8').write(doc.replace('@@IMG@@', 'data:image/jpeg;base64,' + base64.b64encode(dt).decode()))
        out = os.path.join(d, 'posts', 'story-%s.jpg' % oid)
        pg.goto('file://' + tmp); pg.wait_for_timeout(700); pg.screenshot(path=out, type='jpeg', quality=90); print(out, sz)
    b.close()
os.remove(tmp)
