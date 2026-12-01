# تصميم البوست على صورة المشروع الحقيقية من المطور: لوجو IMOO + رقم التواصل بألوان الهوية، والكلام أقل من 10% من الصورة
# بيشتغل على GitHub Actions (عشان يقدر ينزّل صور المطورين): python3 social/render_photo.py <project-id> [image-index] [size: post|story]
import json, os, sys, html, datetime, base64, urllib.request, mimetypes
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
pid = sys.argv[1]; arg = sys.argv[2] if len(sys.argv) > 2 else 'carousel'
P = {p['id']: p for p in json.load(open(os.path.join(root, 'projects.json'), encoding='utf-8'))}
C = json.load(open(os.path.join(root, 'config.json'), encoding='utf-8'))
p = P[pid]; e = html.escape
imgs = [u for u in p.get('images', []) if u.startswith('https://')]
if not imgs: sys.exit('no images for ' + pid)
def fetch(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': u.split('/')[0] + '//' + u.split('/')[2] + '/'}), timeout=30)
        data = r.read(); mime = r.headers.get_content_type() or ''
        if not mime.startswith('image/'): mime = mimetypes.guess_type(u.split('?')[0])[0] or ''
        print('got', u, r.status, len(data), mime)
        if len(data) > 15000 and (mime.startswith('image/') or data[:3] in (b'\xff\xd8\xff', b'\x89PN', b'RIF')):
            return data, (mime if mime.startswith('image/') else 'image/jpeg')
    except Exception as ex: print('skip', u, ex)
    return None, None
# carousel = أول 5 صور بالترتيب (ماستر بلان، منظر عام، واجهات، خدمات، داخلي) ؛ أو أرقام محددة "0,3,5"
want = list(range(len(imgs))) if arg == 'carousel' else [int(x) for x in arg.split(',') if x.strip().isdigit()]
slides = []
for k in want:
    if k >= len(imgs): continue
    dt, mm = fetch(imgs[k])
    if dt: slides.append((dt, mm, k in (p.get('imageFit') or [])))
    if len(slides) == 5: break
if not slides: sys.exit('could not download any image for ' + pid)
brand = p.get('brandName') or p.get('nameEn') or p['name']
latin = not any('\u0600' <= ch <= '\u06FF' for ch in brand)
plogo = ''
if p.get('projectLogo', '').startswith('https://'):
    try:
        lr = urllib.request.urlopen(urllib.request.Request(p['projectLogo'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=30)
        lm = lr.headers.get_content_type() or 'image/png'; ld = lr.read()
        if not lm.startswith('image/'):
            lm = 'image/svg+xml' if ld.lstrip()[:5] in (b'<svg ', b'<?xml') else 'image/png' if ld[:4] == b'\x89PNG' else 'image/jpeg' if ld[:2] == b'\xff\xd8' else 'image/webp' if ld[8:12] == b'WEBP' else lm
        print('logo', lr.status, len(ld), lm)
        if lm in ('image/png', 'image/webp', 'image/jpeg'):
            try:
                from PIL import Image; import io
                im = Image.open(io.BytesIO(ld)).convert('RGBA'); bb = im.getchannel('A').getbbox()
                if bb: im = im.crop(bb)
                bf = io.BytesIO(); im.save(bf, 'PNG'); ld = bf.getvalue(); lm = 'image/png'; print('logo trimmed', im.size)
            except Exception as ex: print('trim skip', ex)
        if lm.startswith('image/') and len(ld) > 500:
            plogo = '<img class="plogo" src="data:%s;base64,%s">' % (lm, base64.b64encode(ld).decode())
    except Exception as ex: print('logo skip', ex)
phone = '0' + C['WHATSAPP'][2:] if C['WHATSAPP'].startswith('20') else C['WHATSAPP']
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
font = lambda n: 'url(data:font/woff2;base64,%s) format("woff2")' % b64(os.path.join(d, 'fonts', n))
logo = b64(os.path.join(root, 'assets', 'IMOO-horizontal-white-transparent.svg'))
W, H = 1080, 1350
wa = '<path fill="#0F2340" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm0 18.15c-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 4.54 0 8.24 3.7 8.24 8.24 0 4.55-3.7 8.24-8.24 8.24Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.17.24-.64.8-.78.97-.15.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.5.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.28Z"/>'
doc = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:800;src:%s}@font-face{font-family:T;font-weight:800;src:%s;unicode-range:U+0000-00FF}
@font-face{font-family:M;font-weight:700;src:%s}
*{box-sizing:border-box;margin:0}html,body{overflow:hidden}body{width:%dpx;height:%dpx;overflow:hidden;position:relative;background:#0F2340}
.ph{position:absolute;inset:0;background:url(data:%s;base64,%s) center/cover no-repeat}
.fit{position:absolute;left:30px;top:50%%;transform:translateY(-50%%);width:1020px;max-height:900px;object-fit:contain;box-shadow:0 10px 40px #0009}
.shade{position:absolute;inset:0;background:linear-gradient(to bottom,#0F2340aa 0,#0F234000 25%%,#0F234000 68%%,#0F2340d9 100%%)}
.frame{position:absolute;inset:0;border:30px solid #0F2340;pointer-events:none}.frame:after{content:"";position:absolute;inset:10px;border:2px solid #D8C3A5;border-radius:6px}
.logo{position:absolute;top:66px;right:66px;height:104px;filter:drop-shadow(0 3px 10px #0008)}
.plogo{position:absolute;top:60px;left:62px;max-width:320px;max-height:124px;min-height:70px;object-fit:contain;padding:14px 22px;box-sizing:border-box;background:#0F2340b3;border:2px solid #D8C3A5;border-radius:18px}
.bot{position:absolute;left:66px;right:66px;bottom:66px;display:flex;align-items:flex-end;justify-content:space-between;gap:20px}
.nm{font-size:52px;font-weight:800;color:#fff;text-shadow:0 2px 14px #000a;line-height:1.1;max-width:560px}.nm.lat{font-family:M;font-weight:700}.nm.ar{font-family:T}
.pill{display:flex;align-items:center;gap:14px;background:#0F2340e6;border:2px solid #D8C3A5;border-radius:999px;padding:14px 30px 14px 24px;direction:ltr}
.pill svg{width:48px;height:48px}.pill b{font-family:M;font-size:46px;color:#D8C3A5;letter-spacing:.5px}
</style></head><body><div class="ph"></div><div class="shade"></div><div class="frame"></div>
<img class="logo" src="data:image/svg+xml;base64,%s">
%s<div class="bot"><span class="nm %s">%s</span><span class="pill"><svg viewBox="0 0 24 24">%s</svg><b>%s</b></span></div>
</body></html>''' % (font('tajawal-arabic-800-normal.woff2'), font('tajawal-latin-800-normal.woff2'), font('montserrat-latin-700-normal.woff2'),
    W, H, '@@MIME@@', '@@B64@@', logo, plogo, 'lat' if latin else 'ar', e(brand), wa.replace('#0F2340', '#D8C3A5'), e(phone))
tmp = os.path.join(d, '_post.html')
os.makedirs(os.path.join(d, 'posts'), exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    for n, (dt, mm, fit) in enumerate(slides, 1):
        src = 'data:%s;base64,%s' % (mm, base64.b64encode(dt).decode())
        dd = doc.replace('@@MIME@@', mm).replace('@@B64@@', base64.b64encode(dt).decode())
        if fit:
            try:
                from PIL import Image, ImageChops; import io
                im = Image.open(io.BytesIO(dt)).convert('RGB'); bg = Image.new('RGB', im.size, (0, 0, 0))
                bb = ImageChops.difference(im, bg).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
                if bb: im = im.crop(bb)
                bf = io.BytesIO(); im.save(bf, 'JPEG', quality=92); src = 'data:image/jpeg;base64,' + base64.b64encode(bf.getvalue()).decode(); print('fit trimmed', im.size)
            except Exception as ex: print('fit trim skip', ex)
        if fit: dd = dd.replace('<div class="ph"></div>', '<div class="ph" style="inset:-60px;filter:blur(28px) brightness(.55)"></div><img class="fit" src="%s">' % src)
        open(tmp, 'w', encoding='utf-8').write(dd)
        out = os.path.join(d, 'posts', '%s-%s-%d.jpg' % (datetime.date.today().isoformat(), pid, n))
        pg.goto('file://' + tmp); pg.wait_for_timeout(800); pg.screenshot(path=out, type='jpeg', quality=90)
        print(out); print(C['SITE_URL'].rstrip('/') + '/social/posts/' + os.path.basename(out))
    b.close()
os.remove(tmp)
