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

# ---------- صفحة لكل مشروع ----------
def fmt(n): return ('%g' % n)
def price_line(p):
    if p.get('sample'): return None
    if p.get('priceFrom'): return 'الأسعار تبدأ من %s مليون جنيه' % fmt(p['priceFrom'])
    if p.get('ppm'): return 'سعر المتر يبدأ من %s جنيه' % format(p['ppm'], ',')
    return None
def facts(p):
    f = [('المنطقة', p['city'])]
    if p.get('developer'): f.append(('المطور', p['developer']))
    f.append(('أنواع الوحدات', '، '.join(p['types'])))
    if p.get('areaFrom'): f.append(('المساحات', 'من %s م²%s' % (p['areaFrom'], (' لحد %s م²' % p['areaTo']) if p.get('areaTo') else '')))
    if not p.get('sample'):
        pl = price_line(p)
        if pl: f.append(('السعر', pl))
        if p.get('downAmount'): f.append(('المقدم', 'يبدأ من %s جنيه' % format(p['downAmount'], ',')))
        elif p.get('downPct') is not None: f.append(('المقدم', 'يبدأ من %s%%' % fmt(p['downPct'])))
        if p.get('years'): f.append(('التقسيط', 'لحد %s سنين' % p['years']))
        if p.get('delivery'): f.append(('الاستلام', str(p['delivery'])))
    else:
        f.append(('الأسعار ونظام السداد', 'عند التواصل مع مستشار IMOO'))
    return f
def kind(p):
    ts = p['types']
    if any(x in ts for x in ['تجاري', 'إداري', 'طبي']): return 'محلات ومكاتب وعيادات' if len(ts) > 1 else {'تجاري': 'محلات تجارية', 'إداري': 'مكاتب إدارية', 'طبي': 'عيادات'}[ts[0]]
    if p.get('tag') == 'coastal': return 'شاليهات وفيلات'
    return 'شقق وفيلات' if 'فيلا' in ts else 'شقق'
PAGE = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="ar_EG"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#0F2340">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">{ld}</script>
<style>:root{{color-scheme:light}}*{{box-sizing:border-box}}body{{margin:0;font:17px/1.7 Tajawal,sans-serif;background:#F5F1EA;color:#1B1F27}}
header{{background:#0F2340;padding:12px max(5vw,16px);display:flex;align-items:center;justify-content:space-between;gap:12px}}header img{{height:38px;display:block}}
.wa{{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 22px;border-radius:999px;background:#1FA855;color:#fff;font-weight:700;text-decoration:none}}
.p{{background:#D8C3A5;color:#0F2340}}main{{max-width:900px;margin:0 auto;padding:28px max(5vw,16px) 60px}}
nav.bc{{font-size:14px;color:#6b7280}}nav.bc a{{color:#9C7F57}}h1{{font-size:clamp(28px,4vw,40px);line-height:1.2;color:#0F2340;margin:10px 0}}
.hero{{border-radius:18px;overflow:hidden;background:#0F2340 url(../../assets/IMOO-pattern-tile-navy.svg);background-size:200px;aspect-ratio:16/8;margin:18px 0}}.hero img{{width:100%;height:100%;object-fit:cover;display:block}}
dl{{display:grid;grid-template-columns:minmax(0,10em) minmax(0,1fr);background:#fff;border-radius:16px;padding:8px 20px;border:1px solid #E4DCCF}}dt,dd{{padding:10px 0;border-bottom:1px solid #EEE7DC;margin:0}}dt{{color:#6b7280}}dd{{font-weight:700}}
h2{{color:#0F2340;font-size:24px;margin:30px 0 8px}}ul{{padding-inline-start:20px}}.cta{{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0}}
.vid a{{color:#9C7F57}}.gal{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px;margin:18px 0}}.gal img{{flex:0 0 100%;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:16px;scroll-snap-align:center;background:#0F2340}}.ph{{border-radius:18px;background:#0F2340 url(../../assets/IMOO-pattern-tile-navy.svg);background-size:200px;aspect-ratio:16/8;margin:18px 0;display:grid;place-items:center;text-align:center;color:#D8C3A5;padding:20px}}.ph b{{display:block;font-size:20px;color:#fff;margin-bottom:6px}}.ph a{{margin-top:12px}}.note{{font-size:14px;color:#6b7280}}footer{{text-align:center;padding:24px;color:#6b7280;font-size:14px}}
</style></head><body>
<header><a href="../../index.html"><img src="../../assets/IMOO-horizontal-white-transparent.svg" alt="IMOO Real Estate"></a><a class="wa" href="{wa}">واتساب</a></header>
<main><nav class="bc"><a href="../../index.html">الرئيسية</a> › <a href="../../index.html#all-projects">كل المشروعات</a> › {name}</nav>
<h1>{h1}</h1><p>{intro}</p>
{heroimg}
<dl>{facts}</dl>
<h2>ليه {name}؟</h2><ul>{hl}</ul>
{videos}
<div class="cta"><a class="wa" href="{wa}">اسأل عن {name} على واتساب</a><a class="wa p" href="../../index.html#contact">سيبلنا رقمك ونكلمك</a></div>
<h2>أسئلة عن {name}</h2>{faq}
<p class="note">{note}</p></main>
<footer>IMOO Real Estate — استشارات مجانية عشان تلاقي اللي بتدوّر عليه · <a href="tel:+{phone}" dir="ltr">+{phone}</a></footer>
</body></html>"""
def gallery_html(name, en, city, imgs):
    if imgs:
        return '<div class="gal" aria-label="صور %s">%s</div>' % (e(name), ''.join(
            '<img src="%s" alt="%s %s صورة %d" loading="%s">' % (e(u), e(name), e(city), i + 1, 'eager' if i == 0 else 'lazy') for i, u in enumerate(imgs)))
    import urllib.parse
    wa = 'https://wa.me/%s?text=%s' % (C['WHATSAPP'], urllib.parse.quote('أهلًا IMOO، ممكن صور وبروشور مشروع %s (%s)؟' % (name, en)))
    return ('<div class="ph"><div><b>صور %s</b>الصور والفيديوهات الرسمية للمشروع بتتضاف من المطور.<br>'
            'عايز تشوفها دلوقتي؟<br><a class="wa" href="%s">اطلب الصور والبروشور على واتساب</a></div></div>') % (e(name), e(wa))
pages = []
for p in P:
    name = p['name']; en = p['nameEn']; city = p['city']; k = kind(p)
    purl = URL + 'p/%s/' % p['id']
    title = '%s %s %s — %s للبيع بالتقسيط | IMOO' % (k.split(' ')[0] == 'محلات' and 'مول' or 'كمبوند', en, city, k)
    if p.get('tag') == 'commercial': title = '%s %s في %s — %s للبيع بالتقسيط | IMOO' % (en, name, city, k)
    else: title = 'كمبوند %s %s في %s — %s للبيع بالتقسيط | IMOO' % (name, en, city, k)
    fs = facts(p)
    nums = '، '.join((b if a == 'السعر' else '%s %s' % (a, b)) for a, b in fs[1:] if a in ('المساحات', 'المقدم', 'التقسيط', 'السعر'))
    desc = '%s (%s) في %s%s: %s للبيع. %s اسأل مستشار IMOO مجانًا.' % (name, en, city, (' من ' + p['developer']) if p.get('developer') else '', '، '.join(p['types']), (nums + '.') if nums else 'اعرف الأسعار وأنظمة السداد.')
    imgs = [u for u in p.get('images', []) if u.startswith('https://')]
    vids = [u for u in p.get('videos', []) if u.startswith('https://')]
    qa = [('فين مكان %s؟' % name, '%s في %s.%s' % (name, city, (' ' + p['highlights'][0] + '.') if p.get('highlights') else ''))]
    if not p.get('sample'):
        if p.get('downPct') is not None or p.get('downAmount'):
            qa.append(('مقدم %s كام؟' % name, 'المقدم يبدأ من %s، والتقسيط لحد %s سنين، حسب آخر نظام سداد متاح.' % (('%s جنيه' % format(p['downAmount'], ',')) if p.get('downAmount') else ('%s%%' % fmt(p['downPct'])), p.get('years', '—'))))
    qa.append(('إزاي أحجز في %s؟' % name, 'كلم مستشار IMOO على واتساب +%s أو سيب رقمك، والاستشارة مجانية ومن غير عمولة على العميل.' % C['WHATSAPP']))
    ld_p = [{'@context': 'https://schema.org', '@type': 'Place', 'name': '%s — %s' % (en, name), 'description': desc, 'url': purl,
             'address': {'@type': 'PostalAddress', 'addressLocality': city, 'addressCountry': 'EG'}, **({'image': imgs} if imgs else {})},
            {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': URL},
                {'@type': 'ListItem', 'position': 2, 'name': 'كل المشروعات', 'item': URL + '#all-projects'},
                {'@type': 'ListItem', 'position': 3, 'name': name, 'item': purl}]},
            {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
    wa = 'https://wa.me/%s?text=%s' % (C['WHATSAPP'], __import__('urllib.parse').parse.quote('أهلًا IMOO، عايز أعرف تفاصيل وأسعار %s (%s) في %s.' % (name, en, city)))
    h = PAGE.format(
        title=e(title), desc=e(desc), url=e(purl), img=e(imgs[0] if imgs else URL + 'assets/og-image_1200x630.png'),
        ld=json.dumps(ld_p, ensure_ascii=False).replace('<', '\\u003c'), wa=e(wa), name=e(name),
        h1=e('%s %s في %s' % (name, en, city)),
        intro=e('%s للبيع بالتقسيط في %s%s. %s' % (k, name, (' من ' + p['developer']) if p.get('developer') else '', '، '.join(p.get('highlights', [])) + '.')),
        heroimg=gallery_html(name, en, city, imgs),
        facts=''.join('<dt>%s</dt><dd>%s</dd>' % (e(a), e(str(b))) for a, b in fs),
        hl=''.join('<li>%s</li>' % e(x) for x in p.get('highlights', [])),
        videos=('<h2>فيديو %s</h2><p class="vid">%s</p>' % (e(name), ' · '.join('<a href="%s" rel="noopener">شوف الفيديو %d</a>' % (e(u), i + 1) for i, u in enumerate(vids)))) if vids else '',
        faq=''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in qa),
        note=e(('آخر تحديث للبيانات: ' + p['updatedAt'] + '. ') if p.get('updatedAt') else '') + 'الأسعار وأنظمة السداد بتتغير، وبتتأكد مع المستشار حسب آخر قائمة من المطور.',
        phone=C['WHATSAPP'])
    os.makedirs(os.path.join(d, 'p', p['id']), exist_ok=True)
    open(os.path.join(d, 'p', p['id'], 'index.html'), 'w', encoding='utf-8').write(h)
    pages.append((purl, p.get('updatedAt') or today, name, en, city, k))

# امسح صفحات مشاريع اتشالت
import shutil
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
    + ''.join('- [%s %s](%s): %s في %s\n' % (n, en, u, k, c) for u, m, n, en, c, k in pages))
print('built', len(P), 'projects +', len(pages), 'project pages')
