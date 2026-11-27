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
open(os.path.join(d, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    '<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n</urlset>\n' % (e(URL), today))
open(os.path.join(d, 'robots.txt'), 'w', encoding='utf-8').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % URL)
print('built', len(P), 'projects')
