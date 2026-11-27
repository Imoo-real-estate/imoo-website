# يبني index.html و sitemap.xml و robots.txt من template.html + projects.json + config.json
# التشغيل: python3 build.py
import json, os, html, datetime
d = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: open(os.path.join(d, n), encoding='utf-8').read()
t = rd('template.html')
P = json.loads(rd('projects.json'))
C = json.loads(rd('config.json'))
URL = C['SITE_URL'] if C['SITE_URL'].endswith('/') else C['SITE_URL'] + '/'
today = datetime.date.today().isoformat()
e = html.escape

real = [p for p in P if not p.get('sample')]
downs = [p['downPct'] for p in real if isinstance(p.get('downPct'), (int, float))]
years = [p['years'] for p in real if isinstance(p.get('years'), (int, float))]
cities = sorted({p['city'] for p in P})
min_down = ('%g%%' % min(downs)) if downs else None
max_years = max(years) if years else None

faq = [
    ('في أنهي مناطق بتشتغل IMOO؟', 'بنرشّح مشاريع في ' + '، '.join(cities) + '.'),
    ('عندكم محلات ومكاتب إدارية وعيادات للبيع؟', 'أيوه، غير الشقق والفيلات والشاليهات عندنا محلات تجارية ومكاتب إدارية ووحدات طبية وعيادات في مولات ومشاريع تجارية، وتقدر تفلترها من المستشار الذكي باختيار نوع الوحدة.'),
]
if min_down:
    faq.append(('أقل مقدم متاح كام؟', 'المقدم بيختلف من مشروع للتاني، وفيه مشاريع على IMOO بمقدم يبدأ من ' + min_down + '. المستشار الذكي بيرشّحلك حسب المقدم المتاح معاك.'))
if max_years:
    faq.append(('أطول مدة تقسيط متاحة؟', 'أنظمة السداد بتوصل لـ %d سنة في بعض المشاريع، ومدة التقسيط بتقل كل ما المشروع يقرب من الاستلام.' % max_years))
faq += [
    ('إزاي المستشار الذكي بيرشّحلي؟', 'بتختار ميزانيتك والمنطقة ونوع الوحدة والغرض (سكن أو استثمار أو مصيف أو نشاط تجاري) والمقدم المتاح، والذكاء الاصطناعي بيقارن كل المشاريع ويطلّعلك أنسب 3 بنسبة التطابق وسبب الترشيح.'),
    ('إزاي أتواصل مع IMOO؟', 'كلمنا واتساب على +' + C['WHATSAPP'] + ' أو سيب بياناتك في فورم "كلّموني" ومستشار من فريقنا هيكلمك في الوقت اللي يناسبك.'),
]
faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in faq)

seo_list = ''.join('<li>%s (%s) — %s في %s%s</li>' % (
    e(p['name']), e(p['nameEn']), e('، '.join(p['types'])), e(p['city']),
    (' — ' + e(p['developer'])) if p.get('developer') else '') for p in P)

ld = [{
    '@context': 'https://schema.org', '@type': 'RealEstateAgent', 'name': 'IMOO Real Estate',
    'url': URL, 'logo': URL + 'assets/apple-touch-icon.png', 'image': URL + 'assets/og-image_1200x630.png',
    'telephone': '+' + C['WHATSAPP'], 'sameAs': [C['FACEBOOK'], C['INSTAGRAM']],
    'areaServed': [{'@type': 'Place', 'name': c} for c in cities],
    'address': {'@type': 'PostalAddress', 'addressCountry': 'EG'},
    'knowsAbout': ['شقق للبيع', 'فيلات للبيع', 'شاليهات للبيع', 'محلات تجارية للبيع', 'مكاتب إدارية للبيع', 'عيادات للبيع'],
}, {
    '@context': 'https://schema.org', '@type': 'FAQPage',
    'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq],
}, {
    '@context': 'https://schema.org', '@type': 'ItemList', 'name': 'مشاريع عقارية للبيع على IMOO',
    'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {
        '@type': 'Place', 'name': p['nameEn'] + ' — ' + p['name'],
        'address': {'@type': 'PostalAddress', 'addressLocality': p['city'], 'addressCountry': 'EG'},
        **({'image': p['images'][0]} if p.get('images') else {})}} for i, p in enumerate(P)],
}]

t = t.replace('__PROJECTS__', json.dumps(P, ensure_ascii=False).replace('<', '\\u003c'))
t = t.replace('__JSONLD__', json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'))
t = t.replace('__SEO_LIST__', seo_list).replace('__FAQ_HTML__', faq_html).replace('__SITE_URL__', e(URL))
for k in ['WHATSAPP', 'FACEBOOK', 'INSTAGRAM']:
    t = t.replace('__%s__' % k, C[k])
t = t.replace('__WEBHOOK__', C.get('LEADS_WEBHOOK', ''))
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(t)

# ---------- صفحة لكل مشروع وصفحة لكل مطور ----------
import urllib.parse, hashlib, re
D = json.loads(rd('developers.json')) if os.path.exists(os.path.join(d, 'developers.json')) else {}
def dev_info(name):
    if not name: return None
    x = D.get(name, {})
    if 'same' in x: x = D.get(x['same'], {})
    slug = x.get('slug') or 'dev-' + hashlib.md5(name.encode()).hexdigest()[:8]
    return {'name': name, 'en': x.get('en', ''), 'slug': slug, 'logo': x.get('logo', ''), 'about': x.get('about', ''), 'website': x.get('website', '')}
def fmt(n): return ('%g' % n)
def money(n): return format(int(n), ',')
def kind(p):
    ts = p['types']
    if any(x in ts for x in ['تجاري', 'إداري', 'طبي']):
        return 'محلات ومكاتب وعيادات' if len(ts) > 1 else {'تجاري': 'محلات تجارية', 'إداري': 'مكاتب إدارية', 'طبي': 'عيادات'}[ts[0]]
    if p.get('tag') == 'coastal': return 'شاليهات وفيلات'
    return 'شقق وفيلات' if 'فيلا' in ts else 'شقق'
def plan(p):
    if p.get('sample'): return None
    parts = []
    if p.get('downAmount'): parts.append('مقدم يبدأ من %s جنيه' % money(p['downAmount']))
    elif p.get('downPct') is not None: parts.append('مقدم %s%%' % fmt(p['downPct']) if p['downPct'] else 'بدون مقدم')
    if p.get('years'): parts.append('تقسيط لحد %s سنين' % p['years'])
    return ' و'.join(parts) or None
def price_line(p):
    if p.get('sample'): return None
    if p.get('priceFrom'): return 'يبدأ من %s مليون جنيه' % fmt(p['priceFrom'])
    if p.get('ppm'): return 'سعر المتر يبدأ من %s جنيه' % money(p['ppm'])
    return None
FEATS = [('ready', 'استلام فوري', 'استلام فوري|جاهز'), ('finished', 'متشطب', 'متشطب|تشطيب كامل'), ('lagoon', 'لاجون وبحيرات', 'لاجون|بحير'),
         ('sea', 'على البحر', 'البحر|شاطئ'), ('pool', 'حمام سباحة', 'سباحة'), ('club', 'كلوب هاوس ونادي', 'كلوب|نادي صحي|نادي رياضي|Club'), ('green', 'مساحات خضرا', 'خضر|بارك|حديقة|Park')]
def feats(p):
    txt = ' '.join(p.get('highlights', []) + p.get('amenities', []))
    out = [lbl for k, lbl, rx in FEATS if k in p.get('features', []) or re.search(rx, txt) or (k == 'ready' and p.get('delivery') and p['delivery'] <= int(today[:4]))]
    if p.get('downPct') == 0: out.append('بدون مقدم')
    if p.get('tag') == 'commercial': out.append('مناسب للاستثمار والإيجار')
    return out
def gallery_html(name, city, imgs):
    if imgs:
        return '<div class="gal" aria-label="صور %s">%s</div>' % (e(name), ''.join(
            '<img src="%s" alt="%s %s صورة %d" loading="%s" referrerpolicy="no-referrer" onerror="this.remove()">' % (e(u), e(name), e(city), i + 1, 'eager' if i == 0 else 'lazy') for i, u in enumerate(imgs)))
    return '<div class="ph"><div><b>%s</b>%s</div></div>' % (e(name), e(city))
def logo_html(dv, cls='dlogo'):
    ini = e((dv['en'] or dv['name'])[:2].upper())
    if dv['logo']:
        return '<span class="%s"><img src="%s" alt="لوجو %s" referrerpolicy="no-referrer" onerror="this.parentNode.textContent=\'%s\'"></span>' % (cls, e(dv['logo']), e(dv['name']), ini)
    return '<span class="%s">%s</span>' % (cls, ini)
CSS = """:root{color-scheme:light}*{box-sizing:border-box;min-width:0}body{margin:0;font:17px/1.7 Tajawal,sans-serif;background:#F5F1EA;color:#1B1F27}
header{background:#0F2340;padding:12px max(5vw,16px);display:flex;align-items:center;justify-content:space-between;gap:12px}header img{height:38px;display:block}
.wa{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:0 22px;border-radius:999px;background:#1FA855;color:#fff;font-weight:700;text-decoration:none}
.p{background:#D8C3A5;color:#0F2340}.o{background:#fff;border:1px solid #0F2340;color:#0F2340;cursor:pointer;font:700 16px Tajawal}main{max-width:960px;margin:0 auto;padding:24px max(5vw,16px) 60px}
nav.bc{font-size:14px;color:#6b7280}nav.bc a{color:#9C7F57}h1{font-size:clamp(28px,4vw,40px);line-height:1.2;color:#0F2340;margin:10px 0 4px}.sub{color:#6b7280;margin:0}
h2{color:#0F2340;font-size:23px;margin:0 0 10px}.box{background:#fff;border:1px solid #E4DCCF;border-radius:18px;padding:18px 20px;margin:18px 0}
.gal{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px;margin:18px 0}.gal img{flex:0 0 100%;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:16px;scroll-snap-align:center;background:#0F2340}
.ph{border-radius:18px;background:#0F2340 url(../../assets/IMOO-pattern-tile-navy.svg);background-size:200px;aspect-ratio:16/7;margin:18px 0;display:grid;place-items:center;text-align:center;color:#D8C3A5;padding:20px}.ph b{display:block;font-size:24px;color:#fff}
.dev{display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;align-items:center}.dlogo{width:76px;height:76px;border-radius:16px;background:#F5F1EA;border:1px solid #E4DCCF;display:grid;place-items:center;font:800 22px Tajawal;color:#0F2340;overflow:hidden;padding:8px}.dlogo img{max-width:100%;max-height:100%;object-fit:contain}
.dev h3{margin:0;font-size:19px;color:#0F2340}.dev p{margin:4px 0 0;color:#4b5563;font-size:16px}.dev .wa{margin-top:12px;grid-column:1/-1;width:fit-content}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,200px),1fr));gap:10px}.facts div{background:#F5F1EA;border-radius:12px;padding:10px 14px}.facts span{display:block;color:#6b7280;font-size:14px}.facts b{color:#0F2340}
ul{padding-inline-start:20px;margin:0}li{margin:4px 0}.chips{display:flex;flex-wrap:wrap;gap:8px}.chips span{background:#0F2340;color:#D8C3A5;border-radius:999px;padding:6px 14px;font-size:15px}
.map{border:0;width:100%;aspect-ratio:16/9;border-radius:14px;background:#E4DCCF}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0}.note{font-size:14px;color:#6b7280}
.plist{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:12px}.plist a{display:block;background:#fff;border:1px solid #E4DCCF;border-radius:16px;padding:14px 16px;text-decoration:none;color:inherit}.plist b{color:#0F2340;display:block;font-size:18px}.plist span{color:#6b7280;font-size:15px}
table.ut{border-collapse:collapse;width:100%;min-width:420px}.ut th,.ut td{padding:10px;border-bottom:1px solid #EEE7DC;text-align:start}.ut th{color:#6b7280;font-weight:500}.ut td{font-weight:700;color:#0F2340}
footer{text-align:center;padding:24px;color:#6b7280;font-size:14px}"""
HEAD = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="ar_EG"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#0F2340">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">{ld}</script><style>{css}</style></head><body>
<header><a href="../../index.html"><img src="../../assets/IMOO-horizontal-white-transparent.svg" alt="IMOO Real Estate"></a><a class="wa" href="{wa}">واتساب</a></header><main>"""
FOOT = """</main><footer>IMOO Real Estate — استشارات مجانية عشان تلاقي اللي بتدوّر عليه · <a href="https://wa.me/{phone}" dir="ltr">+{phone}</a></footer></body></html>"""
CMPJS = """<script>{const K='imoo_cmp',b=document.querySelector('.js-cmp'),g=document.querySelector('.js-cmpgo'),id=b.dataset.id;
const get=()=>{try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(x){return[]}},set=v=>{try{localStorage.setItem(K,JSON.stringify(v))}catch(x){}};
const draw=()=>{const l=get(),on=l.includes(id);b.textContent=on?'✓ في قائمة المقارنة (اضغط للشيل)':(l.length>=3?'قائمة المقارنة مليانة (3)':'+ أضف للمقارنة');g.hidden=!l.length;g.textContent='قارن الآن ('+l.length+')';};
b.onclick=()=>{let l=get();if(l.includes(id))l=l.filter(x=>x!==id);else if(l.length<3)l.push(id);else{location.href='../../index.html#compare';return}set(l);draw();};
addEventListener('pageshow',draw);draw();}</script>"""
waq = lambda msg: 'https://wa.me/%s?text=%s' % (C['WHATSAPP'], urllib.parse.quote(msg))
bydev = {}
for p in P:
    dv = dev_info(p.get('developer'))
    if dv: bydev.setdefault(dv['slug'], (dv, []))[1].append(p)
pages = []
for p in P:
    name = p['name']; en = p['nameEn']; city = p['city']; k = kind(p); dv = dev_info(p.get('developer'))
    purl = URL + 'p/%s/' % p['id']
    title = ('%s %s في %s — %s للبيع بالتقسيط | IMOO' % (en, name, city, k)) if p.get('tag') == 'commercial' else ('كمبوند %s %s في %s — %s للبيع بالتقسيط | IMOO' % (name, en, city, k))
    pl, pr = plan(p), price_line(p)
    area = ('من %s م²%s' % (p['areaFrom'], (' لحد %s م²' % p['areaTo']) if p.get('areaTo') else '')) if p.get('areaFrom') else None
    desc = '%s (%s) في %s%s: %s للبيع.%s اسأل مستشار IMOO مجانًا.' % (name, en, city, (' من ' + p['developer']) if p.get('developer') else '', '، '.join(p['types']), ' ' + '، '.join(x for x in [area and 'المساحات ' + area, pr, pl] if x) + '.' if (area or pr or pl) else ' اعرف الأسعار وأنظمة السداد.')
    imgs = [u for u in p.get('images', []) if u.startswith('https://')]
    vids = [u for u in p.get('videos', []) if u.startswith('https://')]
    facts = []
    if p.get('delivery') and not p.get('sample'): facts.append(('موعد التسليم', str(p['delivery'])))
    facts.append(('الموقع', city + ((' — ' + p['district']) if p.get('district') else '')))
    if pl: facts.append(('خطة السداد', pl))
    if p.get('units'): facts.append(('عدد الوحدات', '%s وحدة' % money(p['units'])))
    if p.get('floors'): facts.append(('عدد الأدوار', str(p['floors'])))
    if p.get('landArea'): facts.append(('مساحة المشروع', p['landArea']))
    facts.append(('أنواع العقارات', '، '.join(p['types'])))
    if p.get('beds'): facts.append(('غرف النوم', p['beds']))
    if pr: facts.append(('السعر', pr))
    if p.get('ownership'): facts.append(('نوع الملكية', p['ownership']))
    if p.get('finishing'): facts.append(('التشطيب', p['finishing']))
    ut = p.get('unitTypes') or ([{'type': '، '.join(p['types']), 'areaFrom': p['areaFrom'], 'areaTo': p.get('areaTo')}] if p.get('areaFrom') else [])
    about = p.get('about') or '%s مشروع %s في %s%s. %s' % (name, k, city, (' من ' + p['developer']) if p.get('developer') else '', '، '.join(p.get('highlights', [])) + '.')
    mapq = p.get('mapQuery') or '%s %s Egypt' % (en, city)
    qa = [('فين مكان %s؟' % name, '%s في %s.%s' % (name, city, (' ' + '، '.join(p['nearby']) + '.') if p.get('nearby') else ''))]
    if pl: qa.append(('نظام السداد في %s إيه؟' % name, pl + '، حسب آخر نظام سداد متاح.'))
    qa.append(('إزاي أحجز في %s؟' % name, 'كلم مستشار IMOO على واتساب +%s أو سيب رقمك، والاستشارة مجانية ومن غير عمولة على العميل.' % C['WHATSAPP']))
    ld_p = [{'@context': 'https://schema.org', '@type': 'Place', 'name': '%s — %s' % (en, name), 'description': desc, 'url': purl,
             'address': {'@type': 'PostalAddress', 'addressLocality': city, 'addressCountry': 'EG'}, **({'image': imgs} if imgs else {})},
            {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': URL},
                {'@type': 'ListItem', 'position': 2, 'name': 'كل المشروعات', 'item': URL + '#all-projects'},
                {'@type': 'ListItem', 'position': 3, 'name': name, 'item': purl}]},
            {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
    wa = waq('أهلًا IMOO، عايز أعرف تفاصيل وأسعار %s (%s) في %s.' % (name, en, city))
    h = [HEAD.format(title=e(title), desc=e(desc), url=e(purl), img=e(imgs[0] if imgs else URL + 'assets/og-image_1200x630.png'),
                     ld=json.dumps(ld_p, ensure_ascii=False).replace('<', '\\u003c'), css=CSS, wa=e(wa))]
    h.append('<nav class="bc"><a href="../../index.html">الرئيسية</a> › <a href="../../index.html#all-projects">كل المشروعات</a> › %s</nav>' % e(name))
    h.append('<h1>%s %s</h1><p class="sub">%s · %s</p>' % (e(name), e(en), e(city), e(k)))
    h.append('<div class="cta" style="margin:14px 0 0"><button type="button" class="wa o js-cmp" data-id="%s">+ أضف للمقارنة</button><a class="wa p js-cmpgo" href="../../index.html#compare" hidden>قارن الآن</a></div>' % e(p['id']))
    h.append(gallery_html(name, city, imgs))
    if dv:
        n = len(bydev[dv['slug']][1])
        h.append('<section class="box dev">%s<div><h3>%s%s</h3><p>%s</p></div><a class="wa p" href="../../d/%s/index.html">كل مشاريع %s على IMOO (%d)</a></section>' % (
            logo_html(dv), e(dv['name']), (' <span style="color:#6b7280;font-weight:400;font-size:15px">%s</span>' % e(dv['en'])) if dv['en'] else '',
            e(dv['about'] or 'مطور المشروع.'), e(dv['slug']), e(dv['name']), n))
    h.append('<section class="box"><h2>المعلومات الأساسية</h2><div class="facts">%s</div></section>' % ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in facts))
    if ut:
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(u.get('type', '')), e(u.get('beds', '') or '—'),
            e(('%s%s م²' % (u['areaFrom'], (' – %s' % u['areaTo']) if u.get('areaTo') else '')) if u.get('areaFrom') else '—'),
            e(('من %s مليون' % fmt(u['priceFrom'])) if u.get('priceFrom') and not p.get('sample') else '—')) for u in ut)
        h.append('<section class="box"><h2>أنواع الوحدات والمساحات المتاحة</h2><div style="overflow-x:auto"><table class="ut"><thead><tr><th>نوع الوحدة</th><th>الغرف</th><th>المساحة</th><th>السعر</th></tr></thead><tbody>%s</tbody></table></div></section>' % rows)
    if p.get('constructionStart') or (p.get('delivery') and not p.get('sample')):
        tl = ([('بداية الإنشاءات', p['constructionStart'])] if p.get('constructionStart') else []) + ([('التسليم المتوقع', str(p['delivery']))] if p.get('delivery') and not p.get('sample') else [])
        h.append('<section class="box"><h2>الجدول الزمني</h2><div class="facts">%s</div></section>' % ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in tl))
    h.append('<section class="box"><h2>عن المشروع</h2><p style="margin:0">%s</p></section>' % e(about))
    h.append('<section class="box"><h2>الموقع والمعالم القريبة</h2>%s</section>' % (('<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in p['nearby'])) if p.get('nearby') else '<p style="margin:0">%s في %s.</p>' % (e(name), e(city))))
    h.append('<section class="box"><h2>المزايا الرئيسية</h2><ul>%s</ul></section>' % ''.join('<li>%s</li>' % e(x) for x in p.get('highlights', [])))
    if p.get('amenities'):
        h.append('<section class="box"><h2>المرافق والخدمات</h2><ul>%s</ul></section>' % ''.join('<li>%s</li>' % e(x) for x in p['amenities']))
    h.append('<section class="box"><h2>الموقع على الخريطة</h2><iframe class="map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="خريطة %s" src="https://maps.google.com/maps?q=%s&output=embed"></iframe><p class="note"><a href="https://www.google.com/maps/search/?api=1&query=%s" rel="noopener">افتح الموقع في خرايط جوجل</a></p></section>' % (e(name), e(urllib.parse.quote(mapq)), e(urllib.parse.quote(mapq))))
    fs = feats(p)
    if fs: h.append('<section class="box"><h2>مزايا</h2><div class="chips">%s</div></section>' % ''.join('<span>%s</span>' % e(x) for x in fs))
    if vids: h.append('<section class="box"><h2>فيديو %s</h2><p style="margin:0">%s</p></section>' % (e(name), ' · '.join('<a href="%s" rel="noopener">شوف الفيديو %d</a>' % (e(u), i + 1) for i, u in enumerate(vids))))
    h.append('<div class="cta"><a class="wa" href="%s">اسأل عن %s على واتساب</a><a class="wa p" href="../../index.html#contact">سيبلنا رقمك ونكلمك</a></div>' % (e(wa), e(name)))
    h.append('<section class="box"><h2>أسئلة عن %s</h2>%s</section>' % (e(name), ''.join('<h3 style="font-size:18px;margin:12px 0 4px">%s</h3><p style="margin:0">%s</p>' % (e(q), e(a)) for q, a in qa)))
    h.append('<p class="note">%sالأسعار وأنظمة السداد بتتغير، وبتتأكد مع المستشار حسب آخر قائمة من المطور.</p>' % (e('آخر تحديث للبيانات: ' + p['updatedAt'] + '. ') if p.get('updatedAt') else ''))
    h.append(CMPJS)
    h.append(FOOT.format(phone=C['WHATSAPP']))
    os.makedirs(os.path.join(d, 'p', p['id']), exist_ok=True)
    open(os.path.join(d, 'p', p['id'], 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
    pages.append((purl, p.get('updatedAt') or today, name, en, city, k))

# صفحات المطورين
import shutil
os.makedirs(os.path.join(d, 'd'), exist_ok=True)
for x in os.listdir(os.path.join(d, 'd')):
    if x not in bydev: shutil.rmtree(os.path.join(d, 'd', x))
for slug, (dv, ps) in bydev.items():
    durl = URL + 'd/%s/' % slug
    title = 'مشاريع %s للبيع بالتقسيط | IMOO' % dv['name']
    desc = 'كل مشاريع %s%s على IMOO: %s.' % (dv['name'], (' (%s)' % dv['en']) if dv['en'] else '', '، '.join(p['name'] for p in ps))
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': dv['name'], **({'alternateName': dv['en']} if dv['en'] else {}), **({'url': dv['website']} if dv['website'] else {}), **({'logo': dv['logo']} if dv['logo'] else {})}
    h = [HEAD.format(title=e(title), desc=e(desc), url=e(durl), img=e(URL + 'assets/og-image_1200x630.png'), ld=json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'), css=CSS, wa=e(waq('أهلًا IMOO، عايز أعرف عن مشاريع %s.' % dv['name'])))]
    h.append('<nav class="bc"><a href="../../index.html">الرئيسية</a> › <a href="../../index.html#all-projects">كل المشروعات</a> › %s</nav>' % e(dv['name']))
    h.append('<section class="box dev" style="margin-top:14px">%s<div><h1 style="margin:0">%s</h1><p>%s</p></div></section>' % (logo_html(dv), e(dv['name']), e(dv['about'] or '')))
    h.append('<h2 style="margin-top:24px">مشاريع %s على IMOO (%d)</h2><div class="plist">%s</div>' % (e(dv['name']), len(ps), ''.join(
        '<a href="../../p/%s/index.html"><b>%s</b><span>%s · %s</span></a>' % (e(p['id']), e(p['name'] + ' ' + p['nameEn']), e(p['city']), e('، '.join(p['types']))) for p in ps)))
    h.append(FOOT.format(phone=C['WHATSAPP']))
    os.makedirs(os.path.join(d, 'd', slug), exist_ok=True)
    open(os.path.join(d, 'd', slug, 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
    pages.append((durl, today, dv['name'], dv['en'], '', 'مشاريع المطور'))

# امسح صفحات مشاريع اتشالت
for x in os.listdir(os.path.join(d, 'p')):
    if x not in {p['id'] for p in P}: shutil.rmtree(os.path.join(d, 'p', x))

open(os.path.join(d, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + '<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n' % (e(URL), today)
    + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n' % (e(u), m) for u, m, *_ in pages)
    + '</urlset>\n')
bots = ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended']
open(os.path.join(d, 'robots.txt'), 'w', encoding='utf-8').write(''.join('User-agent: %s\nAllow: /\n\n' % b for b in bots) + 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % URL)
open(os.path.join(d, 'llms.txt'), 'w', encoding='utf-8').write(
    '# IMOO Real Estate\n\n> شركة استشارات وتسويق عقاري في مصر. بتساعد العملاء مجانًا ومن غير عمولة يلاقوا شقق وفيلات وشاليهات ومحلات تجارية ومكاتب إدارية وعيادات للبيع بالتقسيط، في مشاريع كل المطورين في المدن الجديدة: '
    + '، '.join(cities) + '. أكتر من 20,000 وحدة متاحة. واتساب: +' + C['WHATSAPP'] + '\n\n'
    + '## الموقع\n- [الرئيسية والمستشار الذكي](%s): مستشار بالذكاء الاصطناعي بيرشّح أنسب 3 مشاريع حسب الميزانية والمنطقة ونوع الوحدة والمقدم.\n- [كل المشروعات](%s#all-projects)\n\n## المشاريع\n' % (URL, URL)
    + ''.join('- [%s %s](%s): %s في %s\n' % (n, en, u, k, c) for u, m, n, en, c, k in pages if c)
    + '\n## المطورين\n' + ''.join('- [%s %s](%s)\n' % (n, en, u) for u, m, n, en, c, k in pages if not c))
print('built', len(P), 'projects +', len(bydev), 'developer pages')
