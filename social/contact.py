# شيت معاينة لكل صور المشروع بأرقامها عشان نختار أحلى 5 شوتات للكاروسيل
# python3 social/contact.py <project-id>  ->  social/sheets/<id>.jpg
import json, os, sys, io, urllib.request
from PIL import Image, ImageDraw, ImageFont
d = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(d)
pid = sys.argv[1]
p = {x['id']: x for x in json.load(open(os.path.join(root, 'projects.json'), encoding='utf-8'))}[pid]
imgs = [u for u in p.get('images', []) + p.get('candidateImages', []) if u.startswith('https://')]
TW, TH, cols = 400, 260, 4
rows = (len(imgs) + cols - 1) // cols or 1
sheet = Image.new('RGB', (cols * TW, rows * TH), '#0F2340'); dr = ImageDraw.Draw(sheet)
try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception: fnt = ImageFont.load_default()
for i, u in enumerate(imgs):
    x, y = (i % cols) * TW, (i // cols) * TH
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': u.split('/')[0] + '//' + u.split('/')[2] + '/'}), timeout=30)
        im = Image.open(io.BytesIO(r.read())).convert('RGB'); im.thumbnail((TW - 8, TH - 8)); sheet.paste(im, (x + 4, y + 4))
    except Exception as ex: print('skip', i, u, ex)
    dr.rectangle([x + 4, y + 4, x + 54, y + 44], fill='#D8C3A5'); dr.text((x + 12, y + 6), str(i), fill='#0F2340', font=fnt)
os.makedirs(os.path.join(d, 'sheets'), exist_ok=True)
out = os.path.join(d, 'sheets', pid + '.jpg'); sheet.save(out, quality=85); print(out)
