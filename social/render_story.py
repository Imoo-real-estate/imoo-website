# ستوري "عرض لونش" مقاس 1080x1920 بنفس بيانات بوست الساعة 3 (social/offers.json)
# التصميم: كلام فوق على خلفية فاتحة (امتلك وحدتك + المكان + السعر الكبير + التقسيط والمقدم) والصورة تحت
# بيشتغل على GitHub Actions: python3 social/render_story.py <offer-id>
import json, os, sys, html, base64, urllib.request, io
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
oid = sys.argv[1]
O = {o['id']: o for o in json.load(open(os.path.join(d, 'offers.json'), encoding='utf-8'))}
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
o = O[oid]; e = html.escape

def fetch(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': u.split('/')[0] + '//' + u.split('/')[2] + '/'}), timeout=40)
        data = r.read()
        from PIL import Image
        im = Image.open(io.BytesIO(data)).convert('RGB'); bf = io.BytesIO(); im.save(bf, 'JPEG', quality=92)
        return bf.getvalue()
    except Exception as ex: print('skip', u[:90], ex)

b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))
logo = b64(os.path.join(root, 'assets', 'IMOO-horizontal-navy-transparent.svg'))
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']
name = o['name']; latin = not any('\u0600' <= ch <= '\u06FF' for ch in name)
if o.get('hero'):
    hero = '<div class="hl">%s</div><div class="hero"><span class="hn">%s</span></div><div class="hu">%s</div>' % tuple(o['hero'])
elif o.get('price'):
    hero = '<div class="hl">أسعار تبدأ من</div><div class="hero"><span class="hn">{:,}</span></div><div class="hu">جنيه</div>'.format(o['price'])
else:
    hero = '<div class="hl">مساحات تبدأ من</div><div class="hero"><span class="hn">%s</span></div><div class="hu">متر مربع</div>' % o.get('areaFrom', '')
dp = o['dp']; yrs = o['years']
stats = ('<div class="st"><div class="sl">مقدم يبدأ من</div><div class="sn">%s<small>%%</small></div><div class="su">من قيمة الوحدة</div></div><div class="vs"></div>'
         '<div class="st"><div class="sl">تقسيط حتى</div><div class="sn">%s</div><div class="su">%s</div></div>') % (dp, yrs, 'سنوات' if yrs <= 10 else 'سنة')
if dp is None: stats = stats.split('<div class="vs"></div>')[1]
wa = '<path fill="#0F2340" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm0 18.15c-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 4.54 0 8.24 3.7 8.24 8.24 0 4.55-3.7 8.24-8.24 8.24Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.17.24-.64.8-.78.97-.15.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.28Z"/>'
W, H = 1080, 1920
doc = '''<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:800;src:%s}@font-face{font-family:T;font-weight:500;src:%s}
@font-face{font-family:M;font-weight:700;src:%s}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;position:relative;direction:rtl;font-family:T;background:linear-gradient(#E9EFF5 0,#F6F2EC 1000px,#F6F2EC 1100px)}
.ph{position:absolute;left:0;right:0;bottom:0;height:820px;background:url(@@IMG@@) center/cover no-repeat}
.fd{position:absolute;left:0;right:0;top:1100px;height:220px;background:linear-gradient(#F6F2EC,#F6F2EC00)}
.bt{position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(#0F234000,#0F2340e0 70%%,#0F2340)}
.hdr{position:absolute;top:270px;left:70px;right:70px;display:flex;justify-content:space-between;align-items:center;direction:ltr}
.hdr img{height:66px}.ph1{display:flex;align-items:center;gap:10px;font-family:M;font-weight:700;font-size:38px;color:#0F2340}.ph1 svg{width:38px;height:38px}
.ttl{position:absolute;top:380px;left:0;right:0;text-align:center}
.t1{font-weight:800;font-size:76px;color:#0F2340;letter-spacing:1px}
.band{display:inline-block;margin-top:14px;background:#0F2340;color:#F3E9DC;font-weight:800;font-size:44px;padding:10px 46px;border-radius:14px;border:3px solid #D8C3A5}
.hw{position:absolute;top:610px;left:0;right:0;text-align:center}
.hl{font-weight:800;font-size:44px;color:#0F2340}
.hero{line-height:1;margin-top:4px}.hn{font-family:M;font-weight:700;font-size:150px;color:#0F2340;letter-spacing:-2px}
.hu{font-weight:800;font-size:42px;color:#B8925E;margin-top:2px}
.stats{position:absolute;top:930px;left:120px;right:120px;display:flex;justify-content:center;align-items:center;gap:0}
.st{flex:1;text-align:center}.vs{width:4px;height:190px;background:#0F2340;border-radius:2px}
.sl{font-weight:800;font-size:40px;color:#0F2340}.sn{font-family:M;font-weight:700;font-size:120px;color:#0F2340;line-height:1.05}
.sn small{font-size:70px;margin-right:4px}.su{font-weight:800;font-size:36px;color:#B8925E}
.nmw{position:absolute;bottom:250px;left:0;right:0;text-align:center}
.tag{display:inline-block;background:#D8C3A5;color:#0F2340;font-weight:800;font-size:34px;padding:6px 30px;border-radius:999px;margin-bottom:16px}
.nm{text-wrap:balance;padding:0 90px;color:#fff;text-shadow:0 4px 20px #000c;line-height:1.05}.nm.lat{font-family:M;font-weight:700;font-size:96px;letter-spacing:5px;text-transform:uppercase;direction:ltr}.nm.ar{font-weight:800;font-size:100px}
.cta{font-weight:800;font-size:40px;color:#F3E9DC;margin-top:16px}
</style></head><body><div class="ph"></div><div class="fd"></div><div class="bt"></div>
<div class="hdr"><img src="data:image/svg+xml;base64,%s"><span class="ph1"><svg viewBox="0 0 24 24">%s</svg>%s</span></div>
<div class="ttl"><div class="t1">امتلك وحدتك</div><div class="band">في %s</div></div>
<div class="hw">%s</div>
<div class="stats">%s</div>
<div class="nmw"><div class="nm %s">%s</div><div class="cta">تواصل معنا الآن لمعرفة التفاصيل</div></div>
</body></html>''' % (font('tajawal-arabic-800-normal.woff2'), font('tajawal-arabic-500-normal.woff2'), font('montserrat-latin-700-normal.woff2'),
    logo, wa, e(phone), e(o['city']), hero, stats, ('lat" style="font-size:78px;letter-spacing:3px' if len(name)>12 else 'lat') if latin else 'ar', e(name))
dt = fetch(o['images'][o.get('pick', 0)])
if not dt: sys.exit(0)
tmp = os.path.join(d, '_story.html'); os.makedirs(os.path.join(d, 'posts'), exist_ok=True)
open(tmp, 'w', encoding='utf-8').write(doc.replace('@@IMG@@', 'data:image/jpeg;base64,' + base64.b64encode(dt).decode()).replace('center/cover', 'center bottom/auto %d%%' % o['zoom'] if o.get('zoom') else 'center/cover'))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    out = os.path.join(d, 'posts', 'story-%s.jpg' % oid)
    pg.goto('file://' + tmp); pg.wait_for_timeout(700); pg.screenshot(path=out, type='jpeg', quality=90); print(out)
    b.close()
os.remove(tmp)
