# يبني الموقع بالعربي والإنجليزي من template.html + projects.json + developers.json + config.json
# العربي: index.html و p/<id>/ و d/<slug>/   —   الإنجليزي: en/index.html و en/p/<id>/ و en/d/<slug>/
# الترجمة: i18n_ui_en.py (كلام الواجهة) و i18n_en.json (بيانات المشاريع). التشغيل: python3 build.py
import json, os, html, datetime, re, sys, shutil, hashlib, urllib.parse, copy
d = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, d)
from i18n_ui_en import UI
UI = {k: re.sub(r"(?<=[A-Za-z])'(?=[A-Za-z])", '’', v) for k, v in UI.items()}  # apostrophes would break JS strings
rd = lambda n: open(os.path.join(d, n), encoding='utf-8').read()
P = json.loads(rd('projects.json'))
C = json.loads(rd('config.json'))
D = json.loads(rd('developers.json'))
I = json.loads(rd('i18n_en.json'))
S, ABOUT_EN, DEVABOUT_EN = I['strings'], I['about'], I['devAbout']
URL = C['SITE_URL'] if C['SITE_URL'].endswith('/') else C['SITE_URL'] + '/'
today = datetime.date.today().isoformat()
e = html.escape

# نسخة github.io القديمة بتحوّل الزائر للدومين الرسمي (اللينكات القديمة تفضل شغالة)
GHREDIR = '' if 'github.io' in URL else "<script>if(location.hostname.endsWith('.github.io'))location.replace('%s'+location.pathname.replace(/^\\/imoo-website/,'').replace(/index\\.html$/,'')+location.search+location.hash)</script>" % URL.rstrip('/')

def clean_links(h, lang):
    """لينكات نضيفة من غير index.html. الرئيسية العربي على الدومين الرسمي هي site/index.html، وأداة المقارنة على /compare."""
    if lang == 'ar':
        h = h.replace('../../index.html#compare', '../../compare#compare').replace('../../index.html#all-projects', '../../#results')
    return re.sub(r'(href="(?:\.\./)[^":]*?)index\.html(?=["#])', r'\1', h)
AR_RE = re.compile(r'[؀-ۿ]')
missing = set()

def tr(s):
    if not s or not AR_RE.search(s): return s
    if s in S: return S[s]
    missing.add(s); return None

FEATS = [('ready', 'استلام فوري|جاهز'), ('finished', 'متشطب|تشطيب كامل'), ('lagoon', 'لاجون|بحير'), ('sea', 'البحر|شاطئ'),
         ('pool', 'سباحة'), ('club', 'كلوب|نادي صحي|نادي رياضي|Club'), ('green', 'خضر|بارك|حديقة|Park')]
def feat_keys(p):
    txt = ' '.join(p.get('highlights', []) + p.get('amenities', []))
    ks = [k for k, rx in FEATS if k in p.get('features', []) or re.search(rx, txt) or (k == 'ready' and p.get('delivery') and not p.get('sample') and p['delivery'] <= int(today[:4]))]
    return ks

def to_en(p):
    q = copy.deepcopy(p)
    q['features'] = feat_keys(p)
    q['name'], q['nameEn'] = p.get('nameEn') or p['name'], p['name']
    q['city'] = tr(p['city']) or p['city']
    q['cityAr'], q['typesAr'] = p['city'], p['types']
    q['district'] = p.get('district_en') or tr(p.get('district')) if p.get('district') else None
    q['types'] = [tr(x) or x for x in p['types']]
    q['purposes'] = [tr(x) or x for x in p.get('purposes', [])]
    q['developer'] = (tr(p.get('developer')) or D.get(p.get('developer', ''), {}).get('en') or p.get('developer')) if p.get('developer') else ''
    q['developer_ar'] = p.get('developer', '')
    for k in ('highlights', 'nearby', 'amenities'):
        q[k] = p.get(k + '_en') or [x for x in (tr(y) for y in p.get(k, [])) if x]
    q['about'] = p.get('about_en') or ABOUT_EN.get(p['id'])
    for k in ('landArea', 'floors', 'finishing', 'ownership', 'beds'):
        if p.get(k): q[k] = p.get(k + '_en') or tr(str(p[k])) or (str(p[k]) if not AR_RE.search(str(p[k])) else None)
    q['unitTypes'] = [dict(u, type=tr(u.get('type', '')) or u.get('type', '')) for u in p.get('unitTypes', [])]
    return q

PE = [to_en(p) for p in P]

# ---------------- صفحات المناطق والأنواع (c/<slug>/) ----------------
AREA_SLUG = {'الشيخ زايد': 'sheikh-zayed', 'زايد الجديدة': 'new-zayed', 'القاهرة الجديدة': 'new-cairo', 'العاصمة الإدارية': 'new-capital', 'حدائق أكتوبر': 'hadayek-october',
             '6 أكتوبر': '6-october', 'الساحل الشمالي': 'north-coast', 'العبور الجديدة': 'new-obour', 'العين السخنة': 'ain-sokhna', 'الشروق / هليوبوليس الجديدة': 'shorouk-new-heliopolis', 'مستقبل سيتي': 'mostakbal-city'}
TYPE_GROUPS = [('apartments', ('شقة', 'شقة بجاردن'), 'شقق', 'Apartments'), ('villas', ('فيلا', 'تاون هاوس', 'توين هاوس'), 'فيلات وتاون هاوس', 'Villas & townhouses'),
               ('chalets', ('شاليه',), 'شاليهات', 'Chalets'), ('shops', ('تجاري',), 'محلات', 'Shops'), ('offices', ('إداري',), 'مكاتب إدارية', 'Offices'), ('clinics', ('طبي',), 'عيادات', 'Clinics')]
MIN_COMBO = 6  # أقل عدد مشاريع معروف مساحاتها عشان نعمل صفحة "نوع + منطقة"، تحت كده الصفحة هتبقى فاضية
ACTIVE = [p for p in P if not p.get('soldOut')]
area_ar = lambda c: c.replace(' / ', ' و') if c else 'مصر'
area_en = lambda c: (tr(c) or c).replace(' / ', ' & ') if c else 'Egypt'
def list_pages():
    out = []
    for c in sorted({p['city'] for p in P}, key=lambda c: -sum(p['city'] == c for p in P)):
        if c not in AREA_SLUG: print('⚠️ منطقة مالهاش slug في AREA_SLUG:', c); continue
        out.append(dict(slug=AREA_SLUG[c], city=c, g=None, ids=[p['id'] for p in ACTIVE if p['city'] == c]))
        for g in TYPE_GROUPS:
            ids = [p['id'] for p in ACTIVE if p['city'] == c and set(p['types']) & set(g[1])]
            sized = [p for p in ACTIVE if p['id'] in ids and any(u.get('type') in g[1] and u.get('areaFrom') for u in p.get('unitTypes', []))]
            if len(sized) >= MIN_COMBO: out.append(dict(slug=AREA_SLUG[c] + '-' + g[0], city=c, g=g, ids=ids))
    # صفحات النوع على مستوى مصر كلها (c/clinics/ ...): بتجمع كل مشاريع النوع في كل المناطق، للبحث العام زي "عيادات للبيع بالتقسيط"
    for g in TYPE_GROUPS:
        ids = [p['id'] for p in ACTIVE if set(p['types']) & set(g[1])]
        if len(ids) >= MIN_COMBO: out.append(dict(slug=g[0], city=None, g=g, ids=ids))
    return [x for x in out if x['ids']]
LP = list_pages()
def lp_label(x, lang):
    if lang == 'ar': return '%s للبيع في %s' % (x['g'][2], area_ar(x['city'])) if x['g'] else 'مشاريع وكمبوندات %s' % area_ar(x['city'])
    return '%s for sale in %s' % (x['g'][3], area_en(x['city'])) if x['g'] else 'Compounds & projects in %s' % area_en(x['city'])

# ---------------- الصفحة الرئيسية ----------------
def build_index(lang):
    t = rd('template.html')
    PL = P if lang == 'ar' else PE
    base = URL if lang == 'ar' else URL + 'en/'
    real = [p for p in PL if not p.get('sample')]
    downs = [p['downPct'] for p in real if isinstance(p.get('downPct'), (int, float))]
    years = [p['years'] for p in real if isinstance(p.get('years'), (int, float))]
    cities = sorted({p['city'] for p in PL})
    min_down = ('%g%%' % min(downs)) if downs else None
    max_years = max(years) if years else None
    if lang == 'ar':
        faq = [('في أنهي مناطق بتشتغل IMOO؟', 'بنرشّح مشاريع في ' + '، '.join(cities) + '.'),
               ('عندكم محلات ومكاتب إدارية وعيادات للبيع؟', 'أيوه، غير الشقق والفيلات والشاليهات عندنا محلات تجارية ومكاتب إدارية ووحدات طبية وعيادات في مولات ومشاريع تجارية، وتقدر تفلترها من المستشار الذكي باختيار نوع الوحدة.')]
        if min_down: faq.append(('أقل مقدم متاح كام؟', 'المقدم بيختلف من مشروع للتاني، وفيه مشاريع على IMOO بمقدم يبدأ من ' + min_down + '. المستشار الذكي بيرشّحلك حسب المقدم المتاح معاك.'))
        if max_years: faq.append(('أطول مدة تقسيط متاحة؟', 'أنظمة السداد بتوصل لـ %d سنة في بعض المشاريع، ومدة التقسيط بتقل كل ما المشروع يقرب من الاستلام.' % max_years))
        faq += [('إزاي المستشار الذكي بيرشّحلي؟', 'بتختار ميزانيتك والمنطقة ونوع الوحدة والغرض (سكن أو استثمار أو مصيف أو نشاط تجاري) والمقدم المتاح، والذكاء الاصطناعي بيقارن كل المشاريع ويطلّعلك أنسب 3 بنسبة التطابق وسبب الترشيح.'),
                ('إزاي أتواصل مع IMOO؟', 'كلمنا واتساب على +' + C['WHATSAPP'] + ' أو سيب بياناتك في فورم "كلّموني" ومستشار من فريقنا هيكلمك في الوقت اللي يناسبك.')]
        knows = ['شقق للبيع', 'فيلات للبيع', 'شاليهات للبيع', 'محلات تجارية للبيع', 'مكاتب إدارية للبيع', 'عيادات للبيع']
        listname = 'مشاريع عقارية للبيع على IMOO'
    else:
        faq = [('Which areas does IMOO cover?', 'We recommend projects in ' + ', '.join(cities) + '.'),
               ('Do you have shops, offices and clinics for sale?', 'Yes. Besides apartments, villas and chalets, we offer retail shops, offices, medical units and clinics in malls and commercial projects. Filter them in the AI advisor by unit type.')]
        if min_down: faq.append(('What is the lowest down payment?', 'It varies by project; some projects on IMOO start from ' + min_down + ' down. The AI advisor matches you based on the down payment you have.'))
        if max_years: faq.append(('What is the longest installment plan?', 'Payment plans reach %d years on some projects, and plans get shorter as a project nears delivery.' % max_years))
        faq += [('How does the AI advisor match me?', 'Choose your budget, area, unit type, purpose (living, investment, holiday home or business) and available down payment, and AI compares every project to show your top 3 with a match score and the reasons.'),
                ('How do I contact IMOO?', 'WhatsApp us on +' + C['WHATSAPP'] + ' or leave your details in the "Call me" form and an advisor will call you at a time that suits you.')]
        knows = ['Apartments for sale', 'Villas for sale', 'Chalets for sale', 'Shops for sale', 'Offices for sale', 'Clinics for sale']
        listname = 'Real estate projects for sale on IMOO'
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in faq)
    area_links = (' · ').join('<a href="c/%s/index.html">%s</a>' % (x['slug'], e(area_ar(x['city']) if lang == 'ar' else area_en(x['city']))) for x in LP if not x['g'])
    area_links += '<br>' + (' · ').join('<a href="c/%s/index.html">%s</a>' % (x['slug'], e(lp_label(x, lang))) for x in LP if not x['city'])
    faq_html = faq_html.replace('</p></details>', '<br>%s</p></details>' % area_links, 1)
    ld = [{'@context': 'https://schema.org', '@type': 'RealEstateAgent', 'name': 'IMOO Real Estate', 'url': base,
           'logo': URL + 'assets/apple-touch-icon.png', 'image': URL + 'assets/og-image_1200x630.png',
           'telephone': '+' + C['WHATSAPP'], 'sameAs': [C['FACEBOOK'], C['INSTAGRAM']],
           'areaServed': [{'@type': 'Place', 'name': c} for c in cities], 'address': {'@type': 'PostalAddress', 'addressCountry': 'EG'},
           'knowsAbout': knows, 'inLanguage': lang},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang,
           'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
          {'@context': 'https://schema.org', '@type': 'ItemList', 'name': listname,
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': base + 'p/%s/' % p['id'], 'item': {
               '@type': 'Place', 'name': p['name'], 'address': {'@type': 'PostalAddress', 'addressLocality': p['city'], 'addressCountry': 'EG'},
               **({'image': p['images'][0]} if p.get('images') else {})}} for i, p in enumerate(PL)]}]
    alt = '<link rel="alternate" hreflang="ar" href="%s"><link rel="alternate" hreflang="en" href="%sen/"><link rel="alternate" hreflang="x-default" href="%s">' % (e(URL), e(URL), e(URL))
    if lang == 'en':
        for k in sorted(UI, key=len, reverse=True):
            t = re.sub(r'(?<![؀-ۿ])' + re.escape(k) + r'(?![؀-ۿ])', lambda m, v=UI[k]: v, t)
        left = set(x.strip() for x in re.findall(r'[؀-ۿ][؀-ۿ\s]*', t))
        if left: print('⚠️ كلام عربي ناقص ترجمته في i18n_ui_en.py:', left)
        t = t.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">')
        t = t.replace("family=Tenor+Sans&family=Tajawal:wght@400;500;700;800", "family=Tenor+Sans&family=Montserrat:wght@400;500;600;700&family=Tajawal:wght@400;500;700")
        t = t.replace("'Tajawal'", "'Montserrat'").replace("font:16px/1.65 'Montserrat',sans-serif", "font:16px/1.65 'Montserrat','Tajawal',sans-serif")
        t = t.replace('"assets/', '"../assets/').replace('url(assets/', 'url(../assets/')
        t = t.replace("toLocaleString('ar-EG')", "toLocaleString('en-US')")
        t = t.replace('→ Back to home', '← Back to home')
        t = t.replace('__LANGSW__', '<a class="lang" href="../index.html" hreflang="ar" lang="ar" onclick="this.href=\'../index.html\'+location.hash">عربي</a>')
    else:
        t = t.replace('__LANGSW__', '<a class="lang" href="en/index.html" hreflang="en" lang="en" onclick="this.href=\'en/index.html\'+location.hash">EN</a>')
    t = t.replace('__ALT__', alt)
    t = t.replace('__PROJECTS__', json.dumps(PL, ensure_ascii=False).replace('<', '\\u003c'))
    t = t.replace('__JSONLD__', json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'))
    t = t.replace('__FAQ_HTML__', faq_html).replace('__SITE_URL__', e(base))
    t = t.replace('content="' + e(base) + 'assets/og-image', 'content="' + e(URL) + 'assets/og-image')
    for k in ['WHATSAPP', 'FACEBOOK', 'INSTAGRAM']: t = t.replace('__%s__' % k, C[k])
    t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + GHREDIR, 1)
    t = t.replace('__WEBHOOK__', C.get('LEADS_WEBHOOK', '')).replace('__AIEP__', C.get('AI_ENDPOINT', ''))
    DL = [{'name': (dv.get('en') if lang == 'en' and dv.get('en') else dn), 'slug': dv.get('slug', ''), 'logo': dv.get('logo', '')} for dn, dv in D.items() if isinstance(dv, dict) and dv.get('logo', '').startswith('https://') and dv.get('slug')]
    t = t.replace('__DEVS__', json.dumps(DL, ensure_ascii=False).replace('<', '\\u003c'))
    out = os.path.join(d, 'index.html') if lang == 'ar' else os.path.join(d, 'en', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(t)

# ---------------- صفحات المشاريع والمطورين ----------------
L = {
 'ar': dict(dir='rtl', font='Tajawal', home='الرئيسية', all='كل المشروعات', wa='واتساب', retail=('تجاري', 'إداري', 'طبي'),
   k_mix='محلات ومكاتب وعيادات', k1={'تجاري': 'محلات تجارية', 'إداري': 'مكاتب إدارية', 'طبي': 'عيادات'}, k_coast='شاليهات وفيلات', k_villa='شقق وفيلات', k_apt='شقق', villa='فيلا',
   downAmt='مقدم يبدأ من %s جنيه', downPct='مقدم %s%%', nodown='بدون مقدم', yrs='تقسيط لحد %s سنين', join=' و',
   pFrom='يبدأ من %s مليون جنيه', ppm='سعر المتر يبدأ من %s جنيه',
   fl={'ready': 'استلام فوري', 'finished': 'متشطب', 'lagoon': 'لاجون وبحيرات', 'sea': 'على البحر', 'pool': 'حمام سباحة', 'club': 'كلوب هاوس ونادي', 'green': 'مساحات خضرا', 'nopay': 'بدون مقدم', 'inv': 'مناسب للاستثمار والإيجار'},
   gal='صور %s', img='%s %s صورة %d', logo='لوجو %s',
   soldOut='سولد أوت', soldNote='المشروع ده اتباع بالكامل ومعروض كمرجع لأعمال المطور. كلمنا ونرشحلك مشروع شبهه متاح دلوقتي.', cmpIn='✓ في قائمة المقارنة (اضغط للشيل)', cmpFull='قائمة المقارنة مليانة (3)', cmpAdd='+ أضف للمقارنة', cmpGo='قارن الآن',
   tC='%s%s في %s — %s للبيع بالتقسيط | IMOO', tR='كمبوند %s%s في %s — %s للبيع بالتقسيط | IMOO',
   area='من %s م²%s', areaTo=' لحد %s م²', sizes='المساحات ', descP='%s (%s) في %s%s: %s للبيع.%s اسأل مستشار IMOO مجانًا.', fromDev=' من %s', descNo=' اعرف الأسعار وأنظمة السداد.', sep='، ',
   f_del='موعد التسليم', f_loc='الموقع', f_plan='خطة السداد', f_units='عدد الوحدات', units='%s وحدة', f_floors='عدد الأدوار', f_land='مساحة المشروع', f_types='أنواع العقارات', f_beds='غرف النوم', f_price='السعر', f_own='نوع الملكية', f_fin='التشطيب',
   aboutDef='%s فيه %s في %s%s. %s', qWhere='فين مكان %s؟', aWhere='%s في %s.%s', qPlan='نظام السداد في %s إيه؟', aPlan='%s، حسب آخر نظام سداد متاح.', qBook='إزاي أحجز في %s؟', aBook='كلم مستشار IMOO على واتساب +%s أو سيب رقمك، والاستشارة مجانية ومن غير عمولة على العميل.',
   waMsg='أهلًا IMOO، عايز أعرف تفاصيل وأسعار %s (%s) في %s.', devAll='كل مشاريع %s على IMOO (%d)', devDef='مطور المشروع.',
   near='مشاريع شبهه في %s', h_basic='المعلومات الأساسية', h_units='أنواع الوحدات والمساحات المتاحة', th=('نوع الوحدة', 'الغرف', 'المساحة', 'السعر'), uPrice='من %s مليون', h_time='الجدول الزمني', qUnits='إيه المساحات وأنواع الوحدات المتاحة في %s؟', aUnits='الوحدات المتاحة في %s: %s.', uBeds='غرف: %s', qDlv='امتى تسليم %s؟', aDlv='التسليم المتوقع في %s سنة %s%s.', dlvFin='، والوحدات بتتسلم %s', uSep='؛ ', t_start='بداية الإنشاءات', t_end='التسليم المتوقع',
   h_about='عن المشروع', h_loc='الموقع والمعالم القريبة', h_hl='المزايا الرئيسية', h_am='المرافق والخدمات', h_map='الموقع على الخريطة', map='خريطة %s', mapOpen='افتح الموقع في خرايط جوجل', h_feat='مزايا', h_vid='فيديو %s', vid='شوف الفيديو %d',
   askWa='اسأل عن %s على واتساب', leave='سيبلنا رقمك ونكلمك', h_faq='أسئلة عن %s', upd='آخر تحديث للبيانات: %s. ', note='الأسعار وأنظمة السداد بتتغير، وبتتأكد مع المستشار حسب آخر قائمة من المطور.',
   foot='IMOO Real Estate — استشارات مجانية عشان تلاقي اللي بتدوّر عليه', dT='مشاريع %s للبيع بالتقسيط | IMOO', dD='كل مشاريع %s%s على IMOO: %s.', dWa='أهلًا IMOO، عايز أعرف عن مشاريع %s.', dH='مشاريع %s على IMOO (%d)', other='English', otherLang='en'),
 'en': dict(dir='ltr', font='Montserrat', home='Home', all='All Projects', wa='WhatsApp', retail=('Retail', 'Office', 'Clinic'),
   k_mix='shops, offices & clinics', k1={'Retail': 'retail shops', 'Office': 'offices', 'Clinic': 'clinics'}, k_coast='chalets & villas', k_villa='apartments & villas', k_apt='apartments', villa='Villa',
   downAmt='down payment from EGP %s', downPct='%s%% down payment', nodown='no down payment', yrs='installments up to %s years', join=', ',
   pFrom='from EGP %s million', ppm='from EGP %s per m²',
   fl={'ready': 'Ready to move', 'finished': 'Finished', 'lagoon': 'Lagoons & lakes', 'sea': 'Sea view', 'pool': 'Swimming pool', 'club': 'Clubhouse', 'green': 'Green spaces', 'nopay': 'No down payment', 'inv': 'Good for investment & rental'},
   gal='%s photos', img='%s %s photo %d', logo='%s logo',
   soldOut='Sold out', soldNote='This project is fully sold and shown as a reference for the developer’s work. Contact us and we’ll suggest a similar project that is available now.', cmpIn='✓ In compare list (tap to remove)', cmpFull='Compare list is full (3)', cmpAdd='+ Add to compare', cmpGo='Compare now',
   tC='%s%s, %s — %s for sale in installments | IMOO', tR='%s%s compound, %s — %s for sale in installments | IMOO',
   area='%s m²%s', areaTo=' – %s m²', sizes='Sizes ', descP='%s (%s) in %s%s: %s for sale.%s Ask an IMOO advisor for free.', fromDev=' by %s', descNo=' Get prices and payment plans.', sep=', ',
   f_del='Delivery', f_loc='Location', f_plan='Payment plan', f_units='Units', units='%s units', f_floors='Floors', f_land='Project area', f_types='Property types', f_beds='Bedrooms', f_price='Price', f_own='Ownership', f_fin='Finishing',
   aboutDef='%s offers %s in %s%s. %s', qWhere='Where is %s?', aWhere='%s is in %s.%s', qPlan='What is the payment plan at %s?', aPlan='%s, based on the latest available plan.', qBook='How do I book at %s?', aBook='Message an IMOO advisor on WhatsApp +%s or leave your number. Advice is free with no commission for buyers.',
   waMsg='Hi IMOO, I would like details and prices for %s (%s) in %s.', devAll='All %s projects on IMOO (%d)', devDef='Project developer.',
   near='Similar projects in %s', h_basic='Key information', h_units='Unit types & sizes', th=('Unit type', 'Bedrooms', 'Size', 'Price'), uPrice='from EGP %sM', h_time='Timeline', t_start='Construction start', t_end='Expected delivery', qUnits='What unit types and sizes are available at %s?', aUnits='Units at %s: %s.', uBeds='%s bed', qDlv='When is delivery at %s?', aDlv='Expected delivery at %s is %s%s.', dlvFin=', finished as %s', uSep='; ',
   h_about='About the project', h_loc='Location & nearby landmarks', h_hl='Key highlights', h_am='Facilities & services', h_map='Map', map='Map of %s', mapOpen='Open in Google Maps', h_feat='Features', h_vid='%s video', vid='Watch video %d',
   askWa='Ask about %s on WhatsApp', leave='Leave your number, we\'ll call', h_faq='%s FAQs', upd='Data last updated: %s. ', note='Prices and payment plans change and are confirmed against the developer\'s latest price list.',
   foot='IMOO Real Estate — free advice to find what you\'re looking for', dT='%s projects for sale in installments | IMOO', dD='All %s%s projects on IMOO: %s.', dWa='Hi IMOO, I would like to know about %s projects.', dH='%s projects on IMOO (%d)', other='عربي', otherLang='ar'),
}
CSS = """:root{color-scheme:light}*{box-sizing:border-box;min-width:0}body{margin:0;font:17px/1.7 Tajawal,sans-serif;background:#F5F1EA;color:#1B1F27}
header{background:#0F2340;padding:12px max(5vw,16px);display:flex;align-items:center;justify-content:space-between;gap:12px}header img{height:38px;display:block}
.wa{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:0 22px;border-radius:999px;background:#1FA855;color:#fff;font-weight:700;text-decoration:none}
.p{background:#D8C3A5;color:#0F2340}[hidden]{display:none!important}.so{display:inline-block;background:#9C7F57;color:#fff;font-weight:700;font-size:13px;padding:3px 12px;border-radius:999px}.so-note{background:#F5F1EA;border:1px solid #D8C3A5;border-radius:12px;padding:10px 14px;margin:14px 0 0}button{font-family:inherit}
.lang{display:inline-flex;align-items:center;justify-content:center;min-height:40px;min-width:44px;padding:0 12px;border-radius:999px;border:1px solid #ffffff55;color:#fff;text-decoration:none;font-weight:700}
.o{background:#fff;border:1px solid #0F2340;color:#0F2340;cursor:pointer;font:700 16px Tajawal}main{max-width:960px;margin:0 auto;padding:24px max(5vw,16px) 60px}
nav.bc{font-size:14px;color:#6b7280}nav.bc a{color:#9C7F57}h1{font-size:clamp(28px,4vw,40px);line-height:1.2;color:#0F2340;margin:10px 0 4px}.sub{color:#6b7280;margin:0}
h2{color:#0F2340;font-size:23px;margin:0 0 10px}.box{background:#fff;border:1px solid #E4DCCF;border-radius:18px;padding:18px 20px;margin:18px 0}
.gal{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px;margin:18px 0}.gal img{flex:0 0 100%;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:16px;scroll-snap-align:center;background:#0F2340}
.ph{border-radius:18px;background:#0F2340 url({A}assets/IMOO-pattern-tile-navy.svg);background-size:200px;aspect-ratio:16/7;margin:18px 0;display:grid;place-items:center;text-align:center;color:#D8C3A5;padding:20px}.ph b{display:block;font-size:24px;color:#fff}
.dev{display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;align-items:center}.dlogo{width:76px;height:76px;border-radius:16px;background:#F5F1EA;border:1px solid #E4DCCF;display:grid;place-items:center;font:800 22px Tajawal;color:#0F2340;overflow:hidden;padding:8px}.dlogo img{max-width:100%;max-height:100%;object-fit:contain}
.dev h3{margin:0;font-size:19px;color:#0F2340}.dev p{margin:4px 0 0;color:#4b5563;font-size:16px}.dev .wa{margin-top:12px;grid-column:1/-1;width:fit-content}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,200px),1fr));gap:10px}.facts div{background:#F5F1EA;border-radius:12px;padding:10px 14px}.facts span{display:block;color:#6b7280;font-size:14px}.facts b{color:#0F2340}
ul{padding-inline-start:20px;margin:0}li{margin:4px 0}.chips{display:flex;flex-wrap:wrap;gap:8px}.chips span{background:#0F2340;color:#D8C3A5;border-radius:999px;padding:6px 14px;font-size:15px}
.map{border:0;width:100%;aspect-ratio:16/9;border-radius:14px;background:#E4DCCF}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0}.note{font-size:14px;color:#6b7280}
.plist{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:12px}.plist a{display:block;background:#fff;border:1px solid #E4DCCF;border-radius:16px;padding:14px 16px;text-decoration:none;color:inherit}.plist b{color:#0F2340;display:block;font-size:18px}.plist span{color:#6b7280;font-size:15px}
table.ut{border-collapse:collapse;width:100%;min-width:420px}.ut th,.ut td{padding:10px;border-bottom:1px solid #EEE7DC;text-align:start}.ut th{color:#6b7280;font-weight:500}.ut td{font-weight:700;color:#0F2340;white-space:nowrap}
footer{text-align:center;padding:24px;color:#6b7280;font-size:14px}"""
CMPJS = """<script>{const K='imoo_cmp',b=document.querySelector('.js-cmp'),g=document.querySelector('.js-cmpgo'),id=b.dataset.id,t=b.dataset;
const get=()=>{try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(x){return[]}},set=v=>{try{localStorage.setItem(K,JSON.stringify(v))}catch(x){}};
const draw=()=>{const l=get(),on=l.includes(id);b.textContent=on?t.in:(l.length>=3?t.full:t.add);g.hidden=!l.length;g.textContent=t.go+' ('+l.length+')';};
b.onclick=()=>{let l=get();if(l.includes(id))l=l.filter(x=>x!==id);else if(l.length<3)l.push(id);else{location.href=g.getAttribute('href');return}set(l);draw();};
addEventListener('pageshow',draw);draw();}</script>"""
fmt = lambda n: '%g' % n
money = lambda n: format(int(n), ',')
waq = lambda msg: 'https://wa.me/%s?text=%s' % (C['WHATSAPP'], urllib.parse.quote(msg))

def dev_info(name_ar, lang):
    if not name_ar: return None
    x = D.get(name_ar, {})
    if 'same' in x: x = D.get(x['same'], {})
    slug = x.get('slug') or 'dev-' + hashlib.md5(name_ar.encode()).hexdigest()[:8]
    if lang == 'ar':
        return dict(name=name_ar, sub=x.get('en', ''), slug=slug, logo=x.get('logo', ''), about=x.get('about', ''), key=x.get('en') or name_ar)
    nm = x.get('en') or tr(name_ar) or name_ar
    return dict(name=nm, sub=name_ar, slug=slug, logo=x.get('logo', ''), about=x.get('about_en') or DEVABOUT_EN.get(name_ar) or DEVABOUT_EN.get(x.get('same', ''), ''), key=nm)

def build_pages(lang):
    l = L[lang]; PL = P if lang == 'ar' else PE
    root = d if lang == 'ar' else os.path.join(d, 'en')
    base = URL if lang == 'ar' else URL + 'en/'
    A = '../../' if lang == 'ar' else '../../../'
    css = CSS.replace('{A}', A)
    def head(title, desc, url, img, ld, wa, other_href):
        return ('<!DOCTYPE html><html lang="%s" dir="%s"><head><meta charset="utf-8">' % (lang, l['dir']) + GHREDIR + '<meta name="viewport" content="width=device-width,initial-scale=1">'
          + '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">' % (e(title), e(desc), e(url))
          + '<link rel="alternate" hreflang="%s" href="%s"><link rel="alternate" hreflang="%s" href="%s"><link rel="alternate" hreflang="x-default" href="%s">' % (lang, e(url), l['otherLang'], e(other_href), e(url if lang == 'ar' else other_href))
          + '<meta property="og:type" content="website"><meta property="og:site_name" content="IMOO Real Estate"><meta property="og:locale" content="%s"><meta property="og:locale:alternate" content="%s">' % (('ar_EG', 'en_US') if lang == 'ar' else ('en_US', 'ar_EG'))
          + '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:image:alt" content="%s">' % (e(title), e(desc), e(url), e(img), e(title))
          + '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">' % (e(title), e(desc), e(img))
          + '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
          + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
          + '<link rel="icon" href="%sassets/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#0F2340">' % A
          + '<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">'
          + '<script type="application/ld+json">%s</script><style>%s body{font-family:%s,Tajawal,sans-serif}</style></head><body>' % (json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'), css, l['font'])
          + '<header><a href="../../index.html"><img src="%sassets/IMOO-horizontal-white-transparent.svg" alt="IMOO Real Estate"></a><span style="display:flex;gap:8px;align-items:center"><a class="lang" href="%s" hreflang="%s">%s</a><a class="wa" href="%s">%s</a></span></header><main>' % (A, e(other_href), l['otherLang'], l['other'], e(wa), l['wa']))
    foot = '</main><footer>%s · <a href="https://wa.me/%s" dir="ltr">+%s</a></footer></body></html>' % (e(l['foot']), C['WHATSAPP'], C['WHATSAPP'])
    def kind(p):
        ts = p['types']
        if any(x in ts for x in l['retail']): return l['k_mix'] if len(ts) > 1 else l['k1'].get(ts[0], ts[0])
        if p.get('tag') == 'coastal': return l['k_coast']
        return l['k_villa'] if l['villa'] in ts else l['k_apt']
    def plan(p):
        if p.get('sample'): return None
        parts = []
        if p.get('downAmount'): parts.append(l['downAmt'] % money(p['downAmount']))
        elif p.get('downPct') is not None: parts.append(l['downPct'] % fmt(p['downPct']) if p['downPct'] else l['nodown'])
        if p.get('years'): parts.append(l['yrs'] % p['years'])
        return l['join'].join(parts) or None
    def price_line(p):
        if p.get('sample'): return None
        if p.get('priceFrom'): return l['pFrom'] % fmt(p['priceFrom'])
        if p.get('ppm'): return l['ppm'] % money(p['ppm'])
    def feats(p):
        ks = p['features'] if lang == 'en' else feat_keys(p)
        out = [l['fl'][k] for k in ks if k in l['fl']]
        if p.get('tag') == 'commercial': out.append(l['fl']['inv'])
        return out
    def logo_html(dv):
        ini = e((dv['key'])[:2].upper())
        if dv['logo']: return '<span class="dlogo"><img src="%s" alt="%s" referrerpolicy="no-referrer" onerror="this.parentNode.textContent=\'%s\'"></span>' % (e(dv['logo']), e(l['logo'] % dv['name']), ini)
        return '<span class="dlogo">%s</span>' % ini
    src_by_id = {p['id']: p for p in P}
    en_by_id = {p['id']: p for p in PL}
    bydev = {}
    for p in PL:
        dv = dev_info(src_by_id[p['id']].get('developer'), lang)
        if dv: bydev.setdefault(dv['slug'], (dv, []))[1].append(p)
    pages = []
    os.makedirs(os.path.join(root, 'p'), exist_ok=True)
    for p in PL:
        name, sub, city, k = p['name'], p['nameEn'], p['city'], kind(p)
        dv = dev_info(src_by_id[p['id']].get('developer'), lang)
        purl = base + 'p/%s/' % p['id']
        other = (URL + 'en/p/%s/' if lang == 'ar' else URL + 'p/%s/') % p['id']
        title = (l['tC'] if p.get('tag') == 'commercial' else l['tR']) % (name, (' ' + sub) if lang == 'ar' else '', city, k)
        pl, pr = plan(p), price_line(p)
        area = (l['area'] % (p['areaFrom'], (l['areaTo'] % p['areaTo']) if p.get('areaTo') else '')) if p.get('areaFrom') else None
        devname = dv['name'] if dv else ''
        bits = l['sep'].join(x for x in [area and l['sizes'] + area, pr, pl] if x)
        desc = l['descP'] % (name, sub, city, (l['fromDev'] % devname) if devname else '', l['sep'].join(p['types']), (' ' + bits + '.') if bits else l['descNo'])
        imgs = [u for u in p.get('images', []) if u.startswith('https://')]
        vids = [u for u in p.get('videos', []) if u.startswith('https://')]
        facts = []
        if p.get('delivery') and not p.get('sample'): facts.append((l['f_del'], str(p['delivery'])))
        facts.append((l['f_loc'], city + ((' — ' + p['district']) if p.get('district') else '')))
        if pl: facts.append((l['f_plan'], pl))
        if p.get('units'): facts.append((l['f_units'], l['units'] % money(p['units'])))
        if p.get('floors'): facts.append((l['f_floors'], str(p['floors'])))
        if p.get('landArea'): facts.append((l['f_land'], p['landArea']))
        facts.append((l['f_types'], l['sep'].join(p['types'])))
        if p.get('beds'): facts.append((l['f_beds'], p['beds']))
        if pr: facts.append((l['f_price'], pr))
        if p.get('ownership'): facts.append((l['f_own'], p['ownership']))
        if p.get('finishing'): facts.append((l['f_fin'], p['finishing']))
        ut = p.get('unitTypes') or ([{'type': l['sep'].join(p['types']), 'areaFrom': p['areaFrom'], 'areaTo': p.get('areaTo')}] if p.get('areaFrom') else [])
        about = p.get('about') or l['aboutDef'] % (name, k, city, (l['fromDev'] % devname) if devname else '', l['sep'].join(p.get('highlights', [])) + ('.' if p.get('highlights') else ''))
        mapq = p.get('mapQuery') or '%s %s Egypt' % (src_by_id[p['id']].get('nameEn') or name, tr(src_by_id[p['id']]['city']) or city)
        qa = [(l['qWhere'] % name, l['aWhere'] % (name, city, (' ' + l['sep'].join(p['nearby']) + '.') if p.get('nearby') else ''))]
        if pl: qa.append((l['qPlan'] % name, l['aPlan'] % pl))
        _ul = []
        for u in (p.get('unitTypes') or []):
            if not u.get('areaFrom'): continue
            _x = u.get('type', '') + ((' (' + l['uBeds'] % u['beds'] + ')') if u.get('beds') else '') + ' ' + ('%s%s m²' % (u['areaFrom'], (' – %s' % u['areaTo']) if u.get('areaTo') else '')).replace('m²', 'م²' if lang == 'ar' else 'm²')
            if u.get('priceFrom') and not p.get('sample'): _x += ' ' + l['uPrice'] % fmt(u['priceFrom'])
            _ul.append(_x)
        if _ul: qa.append((l['qUnits'] % name, l['aUnits'] % (name, l['uSep'].join(_ul))))
        if isinstance(p.get('delivery'), int) and p['delivery'] >= 2026 and not p.get('sample') and not p.get('soldOut'): qa.append((l['qDlv'] % name, l['aDlv'] % (name, p['delivery'], (l['dlvFin'] % p['finishing']) if p.get('finishing') else '')))
        qa.append((l['qBook'] % name, l['aBook'] % C['WHATSAPP']))
        sp = src_by_id[p['id']]
        aslug = AREA_SLUG.get(sp['city']); aname = area_ar(sp['city']) if lang == 'ar' else area_en(sp['city'])
        # RealEstateListing كامل: نطاق السعر بالجنيه، حالة البيع، تاريخ الإطلاق والتحديث، المطور، و IMOO كوسيط
        _lo = sp.get('priceFrom') if not sp.get('sample') else None
        _hi = sp.get('priceTo') if not sp.get('sample') else None
        _offer = {'@type': 'AggregateOffer', 'priceCurrency': 'EGP', 'url': purl,
                  'availability': 'https://schema.org/' + ('SoldOut' if sp.get('soldOut') else 'InStock'),
                  **({'lowPrice': int(round(_lo * 1e6))} if _lo else {}), **({'highPrice': int(round(_hi * 1e6))} if _hi and _lo and _hi >= _lo else {}),
                  **({'offeredBy': {'@type': 'Organization', 'name': dv['name'], 'url': base + 'd/%s/' % dv['slug'], **({'logo': dv['logo']} if dv['logo'] else {})}} if dv else {})}
        listing = {'@context': 'https://schema.org', '@type': 'RealEstateListing', '@id': purl + '#listing', 'name': title, 'description': desc, 'url': purl, 'inLanguage': lang,
                   **({'datePosted': sp['launchDate'] + '-01'} if re.fullmatch(r'\d{4}-\d{2}', str(sp.get('launchDate') or '')) else {}),
                   **({'dateModified': sp['updatedAt']} if sp.get('updatedAt') else {}), **({'image': imgs[:6]} if imgs else {}),
                   'about': {'@id': purl + '#place'}, 'offers': _offer,
                   'provider': {'@type': 'RealEstateAgent', 'name': 'IMOO Real Estate', 'url': URL, 'telephone': '+' + C['WHATSAPP']}}
        ld = [{'@context': 'https://schema.org', '@type': 'Place', '@id': purl + '#place', 'name': name, 'description': desc, 'url': purl, 'inLanguage': lang,
               **({'alternateName': sub} if sub and sub != name else {}),
               'address': {'@type': 'PostalAddress', 'addressLocality': city, 'addressRegion': aname or city, 'addressCountry': 'EG', **({'streetAddress': p['district']} if p.get('district') else {})},
               **({'containedInPlace': {'@type': 'City', 'name': aname, 'url': base + 'c/%s/' % aslug}} if aslug else {}),
               **({'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': a, 'value': True} for a in p['amenities'][:12]]} if p.get('amenities') else {}),
               **({'image': imgs} if imgs else {})},
              listing,
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': l['home'], 'item': base},
                  {'@type': 'ListItem', 'position': 2, 'name': l['all'], 'item': base + '#all-projects'},
                  *([{'@type': 'ListItem', 'position': 3, 'name': aname, 'item': base + 'c/%s/' % aslug}] if aslug else []),
                  {'@type': 'ListItem', 'position': 4 if aslug else 3, 'name': name, 'item': purl}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
        wa = waq(l['waMsg'] % (name, sub, city))
        h = [head(title, desc, purl, imgs[0] if imgs else URL + 'assets/og-image_1200x630.png', ld, wa, other)]
        h.append('<nav class="bc"><a href="../../index.html">%s</a> › <a href="../../index.html#all-projects">%s</a> › %s%s</nav>' % (l['home'], l['all'], ('<a href="../../c/%s/index.html">%s</a> › ' % (aslug, e(aname))) if aslug else '', e(name)))
        h.append('<h1>%s <span style="font-weight:500;font-size:.6em;color:#6b7280">%s</span></h1><p class="sub">%s · %s</p>' % (e(name), e(sub), e(city), e(k)))
        if p.get('soldOut'): h.append('<p class="so-note"><span class="so">%s</span> %s</p>' % (e(l['soldOut']), e(l['soldNote'])))
        else:
            h.append('<div class="cta" style="margin:14px 0 0"><button type="button" class="wa o js-cmp" data-id="%s" data-in="%s" data-full="%s" data-add="%s" data-go="%s">%s</button><a class="wa p js-cmpgo" href="../../index.html#compare" hidden>%s</a></div>' % (e(p['id']), e(l['cmpIn']), e(l['cmpFull']), e(l['cmpAdd']), e(l['cmpGo']), e(l['cmpAdd']), e(l['cmpGo'])))
        if imgs: h.append('<div class="gal" aria-label="%s">%s</div>' % (e(l['gal'] % name), ''.join('<img src="%s" alt="%s" loading="%s" referrerpolicy="no-referrer" onerror="this.remove()">' % (e(u), e(l['img'] % (name, city, i + 1)), 'eager' if i == 0 else 'lazy') for i, u in enumerate(imgs))))
        else: h.append('<div class="ph"><div><b>%s</b>%s</div></div>' % (e(name), e(city)))
        if dv:
            h.append('<section class="box dev">%s<div><h3>%s%s</h3><p>%s</p></div><a class="wa p" href="../../d/%s/index.html">%s</a></section>' % (
                logo_html(dv), e(dv['name']), (' <span style="color:#6b7280;font-weight:400;font-size:15px">%s</span>' % e(dv['sub'])) if dv['sub'] else '',
                e(dv['about'] or l['devDef']), e(dv['slug']), e(l['devAll'] % (dv['name'], len(bydev[dv['slug']][1])))))
        h.append('<section class="box"><h2>%s</h2><div class="facts">%s</div></section>' % (l['h_basic'], ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in facts)))
        if ut:
            rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(u.get('type', '')), e(str(u.get('beds', '') or '—')),
                e(('%s%s m²' % (u['areaFrom'], (' – %s' % u['areaTo']) if u.get('areaTo') else '')).replace('m²', 'م²' if lang == 'ar' else 'm²') if u.get('areaFrom') else '—'),
                e((l['uPrice'] % fmt(u['priceFrom'])) if u.get('priceFrom') and not p.get('sample') else '—')) for u in ut)
            h.append('<section class="box"><h2>%s</h2><div style="overflow-x:auto"><table class="ut"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div></section>' % (l['h_units'], ''.join('<th>%s</th>' % x for x in l['th']), rows))
        tl = ([(l['t_start'], str(p['constructionStart']))] if p.get('constructionStart') else []) + ([(l['t_end'], str(p['delivery']))] if p.get('delivery') and not p.get('sample') else [])
        if tl: h.append('<section class="box"><h2>%s</h2><div class="facts">%s</div></section>' % (l['h_time'], ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in tl)))
        h.append('<section class="box"><h2>%s</h2><p style="margin:0">%s</p></section>' % (l['h_about'], e(about)))
        if p.get('nearby'): h.append('<section class="box"><h2>%s</h2><ul>%s</ul></section>' % (l['h_loc'], ''.join('<li>%s</li>' % e(x) for x in p['nearby'])))
        if p.get('highlights'): h.append('<section class="box"><h2>%s</h2><ul>%s</ul></section>' % (l['h_hl'], ''.join('<li>%s</li>' % e(x) for x in p['highlights'])))
        if p.get('amenities'): h.append('<section class="box"><h2>%s</h2><ul>%s</ul></section>' % (l['h_am'], ''.join('<li>%s</li>' % e(x) for x in p['amenities'])))
        q = urllib.parse.quote(mapq)
        h.append('<section class="box"><h2>%s</h2><iframe class="map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="%s" src="https://maps.google.com/maps?q=%s&output=embed&hl=%s"></iframe><p class="note"><a href="https://www.google.com/maps/search/?api=1&query=%s" rel="noopener">%s</a></p></section>' % (l['h_map'], e(l['map'] % name), e(q), lang, e(q), l['mapOpen']))
        fs = feats(p)
        if fs: h.append('<section class="box"><h2>%s</h2><div class="chips">%s</div></section>' % (l['h_feat'], ''.join('<span>%s</span>' % e(x) for x in fs)))
        if vids: h.append('<section class="box"><h2>%s</h2><p style="margin:0">%s</p></section>' % (e(l['h_vid'] % name), ' · '.join('<a href="%s" rel="noopener">%s</a>' % (e(u), l['vid'] % (i + 1)) for i, u in enumerate(vids))))
        h.append('<div class="cta"><a class="wa" href="%s">%s</a><a class="wa p" href="../../index.html#contact">%s</a></div>' % (e(wa), e(l['askWa'] % name), e(l['leave'])))
        h.append('<section class="box"><h2>%s</h2>%s</section>' % (e(l['h_faq'] % name), ''.join('<h3 style="font-size:18px;margin:12px 0 4px">%s</h3><p style="margin:0">%s</p>' % (e(a), e(b)) for a, b in qa)))
        # مشاريع شبهه في نفس المنطقة + لينكات صفحات المنطقة (لينكات داخلية)
        def sim(o): return (-len(set(o['types']) & set(sp['types'])), o.get('tag') != sp.get('tag'), abs((o.get('priceFrom') or 0) - (sp.get('priceFrom') or 0)) if o.get('priceFrom') and sp.get('priceFrom') else 999, o['id'])
        near = [en_by_id[o['id']] for o in sorted((o for o in ACTIVE if o['city'] == sp['city'] and o['id'] != sp['id'] and set(o['types']) & set(sp['types'])), key=sim)[:6]]
        if near:
            lks = ' · '.join('<a href="../../c/%s/index.html">%s</a>' % (x['slug'], e(lp_label(x, lang))) for x in LP if x['city'] in (sp['city'], None) and (not x['g'] or set(x['g'][1]) & set(sp['types'])))
            h.append('<section class="box"><h2>%s</h2><div class="plist">%s</div><p class="note">%s</p></section>' % (e(l['near'] % aname), ''.join('<a href="../%s/index.html"><b>%s</b><span>%s</span></a>' % (e(o['id']), e(o['name']), e(l['sep'].join(x for x in [l['sep'].join(o['types'][:3]), price_line(o)] if x))) for o in near), lks))
        h.append('<p class="note">%s%s</p>' % (e(l['upd'] % p['updatedAt']) if p.get('updatedAt') else '', e(l['note'])))
        h.append(CMPJS); h.append(foot)
        os.makedirs(os.path.join(root, 'p', p['id']), exist_ok=True)
        open(os.path.join(root, 'p', p['id'], 'index.html'), 'w', encoding='utf-8').write(clean_links('\n'.join(h), lang))
        pages.append((purl, p.get('updatedAt') or today, name, sub, city, k))
    for x in os.listdir(os.path.join(root, 'p')):
        if x not in {p['id'] for p in PL}: shutil.rmtree(os.path.join(root, 'p', x))
    os.makedirs(os.path.join(root, 'd'), exist_ok=True)
    for x in os.listdir(os.path.join(root, 'd')):
        if x not in bydev: shutil.rmtree(os.path.join(root, 'd', x))
    for slug, (dv, ps) in bydev.items():
        durl = base + 'd/%s/' % slug
        other = (URL + 'en/d/%s/' if lang == 'ar' else URL + 'd/%s/') % slug
        title = l['dT'] % dv['name']
        desc = l['dD'] % (dv['name'], (' (%s)' % dv['sub']) if dv['sub'] else '', l['sep'].join(p['name'] for p in ps))
        ld = [{'@context': 'https://schema.org', '@type': 'Organization', 'name': dv['name'], **({'alternateName': dv['sub']} if dv['sub'] else {}), **({'logo': dv['logo']} if dv['logo'] else {}),
               **({'description': dv['about']} if dv.get('about') else {})},
              {'@context': 'https://schema.org', '@type': 'ItemList', 'name': title, 'numberOfItems': len(ps),
               'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': p['name'], 'url': base + 'p/%s/' % p['id']} for k, p in enumerate(ps)]}]
        # السيو: Organization فيه url و sameAs (موقع المطور)، BreadcrumbList، وأسئلة شائعة حقيقية محسوبة من بيانات مشاريعه (أماكنها، أقل سعر، أقل مقدم وأطول تقسيط، التسليم القريب)
        ar = lang == 'ar'
        sps = [src_by_id[p['id']] for p in ps]
        act = [q for q in sps if not q.get('soldOut')]
        dweb = (D.get(sps[0].get('developer'), {}) or {}).get('website', '')
        ld[0].update({'@id': durl + '#org', 'url': durl, **({'sameAs': [dweb]} if dweb.startswith('https://') else {})})
        crumbs = [(l['home'], base), (l['all'], base + '#all-projects'), (dv['name'], durl)]
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': b} for k, (a, b) in enumerate(crumbs)]})
        cities = list(dict.fromkeys(q['city'] for q in sps))
        cname = lambda c: area_ar(c) if ar else area_en(c)
        nmq = lambda q: en_by_id[q['id']]['name']
        dqa = []
        if ar:
            dqa.append(('مشاريع %s فين؟' % dv['name'], 'عند %s على IMOO %d %s في: %s.' % (dv['name'], len(ps), 'مشروع' if len(ps) > 10 or len(ps) == 1 else 'مشاريع', '، '.join('%s (%s)' % (cname(c), '، '.join(nmq(q) for q in sps if q['city'] == c)) for c in cities))))
        else:
            dqa.append(('Where are %s projects?' % dv['name'], '%s has %d project%s on IMOO in: %s.' % (dv['name'], len(ps), '' if len(ps) == 1 else 's', '; '.join('%s (%s)' % (cname(c), ', '.join(nmq(q) for q in sps if q['city'] == c)) for c in cities))))
        prs = [q for q in act if q.get('priceFrom') and not q.get('sample')]
        if prs:
            q = min(prs, key=lambda q: q['priceFrom'])
            dqa.append(('أسعار مشاريع %s بتبدأ من كام؟' % dv['name'], 'أقل سعر بداية مسجل عندنا لمشاريع %s حوالي %s مليون جنيه في %s، حسب آخر بيانات متاحة.' % (dv['name'], fmt(q['priceFrom']), nmq(q))) if ar else
                       ('What are %s starting prices?' % dv['name'], 'The lowest starting price we have for %s is about EGP %s million in %s, based on the latest available data.' % (dv['name'], fmt(q['priceFrom']), nmq(q))))
        dn = [q for q in act if isinstance(q.get('downPct'), (int, float)) and not q.get('sample')]
        yy = [q for q in act if q.get('years') and not q.get('sample')]
        if dn or yy:
            parts = []
            if dn: q = min(dn, key=lambda q: q['downPct']); parts.append(('مقدم يبدأ من %s%% في %s' % (fmt(q['downPct']), nmq(q))) if ar else ('down payments from %s%% in %s' % (fmt(q['downPct']), nmq(q))))
            if yy: q = max(yy, key=lambda q: q['years']); parts.append(('تقسيط لحد %s %s في %s' % (fmt(q['years']), 'سنين' if q['years'] <= 10 else 'سنة', nmq(q))) if ar else ('installments over up to %s years in %s' % (fmt(q['years']), nmq(q))))
            dqa.append(('أنظمة السداد في مشاريع %s؟' % dv['name'], 'فيه ' + ' و'.join(parts) + '. أنظمة السداد بتتغير، وبتتأكد مع المستشار حسب آخر قائمة من المطور.') if ar else
                       ('What payment plans does %s offer?' % dv['name'], 'There are ' + ' and '.join(parts) + '. Plans change and are confirmed against the developer\'s latest price list.'))
        yr = int(today[:4]); soon = [q for q in act if q.get('delivery') and not q.get('sample') and int(str(q['delivery'])[:4]) <= yr + 1]
        if soon:
            dqa.append(('فيه مشاريع لـ %s تسليمها قريب؟' % dv['name'], 'أيوه: %s.' % '، '.join('%s (%s)' % (nmq(q), q['delivery']) for q in soon[:6])) if ar else
                       ('Does %s have projects delivering soon?' % dv['name'], 'Yes: %s.' % ', '.join('%s (%s)' % (nmq(q), q['delivery']) for q in soon[:6])))
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in dqa]})
        alinks = [(c, AREA_SLUG[c]) for c in cities if AREA_SLUG.get(c) in {y['slug'] for y in LP}]
        h = [head(title, desc, durl, URL + 'assets/og-image_1200x630.png', ld, waq(l['dWa'] % dv['name']), other)]
        h.append('<nav class="bc"><a href="../../index.html">%s</a> › <a href="../../index.html#all-projects">%s</a> › %s</nav>' % (l['home'], l['all'], e(dv['name'])))
        h.append('<section class="box dev" style="margin-top:14px">%s<div><h1 style="margin:0">%s</h1><p>%s</p></div></section>' % (logo_html(dv), e(dv['name']), e(dv['about'] or '')))
        h.append('<h2 style="margin-top:24px">%s</h2><div class="plist">%s</div>' % (e(l['dH'] % (dv['name'], len(ps))), ''.join(
            '<a href="../../p/%s/index.html"><b>%s</b><span>%s · %s</span></a>' % (e(p['id']), e(p['name'] + ' ' + p['nameEn']), e(p['city']), e(l['sep'].join(p['types']))) for p in ps)))
        if alinks: h.append('<p class="note">%s %s</p>' % ('مشاريع تانية في نفس المناطق:' if ar else 'More projects in the same areas:', ' · '.join('<a href="../../c/%s/index.html">%s</a>' % (sl, e(lp_label(dict(city=c, g=None), lang))) for c, sl in alinks)))
        h.append('<section class="box"><h2>%s</h2>%s</section>' % (e(l['h_faq'] % dv['name']), ''.join('<h3 style="font-size:18px;margin:12px 0 4px">%s</h3><p style="margin:0">%s</p>' % (e(a), e(b)) for a, b in dqa)))
        h.append(foot)
        os.makedirs(os.path.join(root, 'd', slug), exist_ok=True)
        open(os.path.join(root, 'd', slug, 'index.html'), 'w', encoding='utf-8').write(clean_links('\n'.join(h), lang))
        pages.append((durl, max((p.get('updatedAt') or '') for p in ps) or today, dv['name'], dv['sub'], '', ''))  # lastmod حقيقي = آخر تحديث لمشاريع المطور

    # ---- صفحات المناطق والأنواع: أرقام محسوبة من بيانات المشاريع نفسها ----
    os.makedirs(os.path.join(root, 'c'), exist_ok=True)
    for x in os.listdir(os.path.join(root, 'c')):
        if x not in {y['slug'] for y in LP}: shutil.rmtree(os.path.join(root, 'c', x))
    ar = lang == 'ar'
    m2 = 'م²' if ar else 'm²'
    lpages = []
    for x in LP:
        g, label = x['g'], lp_label(x, lang)
        aname = area_ar(x['city']) if ar else area_en(x['city'])
        rows = []
        for i in x['ids']:
            sp, o = src_by_id[i], en_by_id[i]
            us = [u for u in sp.get('unitTypes', []) if not g or u.get('type') in g[1]]
            lo = [u['areaFrom'] for u in us if u.get('areaFrom')]
            hi = lo + [u['areaTo'] for u in us if u.get('areaTo')]
            if not g and sp.get('areaFrom'): lo.append(sp['areaFrom'])
            if not g and sp.get('areaTo'): hi.append(sp['areaTo'])
            pr = [u['priceFrom'] for u in us if u.get('priceFrom')]
            if sp.get('priceFrom') and (not g or set(sp['types']) <= set(g[1])): pr.append(sp['priceFrom'])  # السعر العام مايتنسبش لنوع معين إلا لو المشروع كله من النوع ده
            sm = sp.get('sample')
            dv = dev_info(sp.get('developer'), lang)
            rows.append(dict(o=o, dv=dv, lo=min(lo) if lo else None, hi=max(hi) if hi else None, pr=min(pr) if pr and not sm else None,
                             down=None if sm or sp.get('downAmount') else sp.get('downPct'), yrs=None if sm else sp.get('years'), dl=None if sm else sp.get('delivery'), plan=plan(o)))
        rows.sort(key=lambda r: (r['pr'] is None, r['pr'] or 0, r['o']['id']))
        n = len(rows)
        cheap = next((r for r in rows if r['pr']), None)
        downs = [r for r in rows if isinstance(r['down'], (int, float))]; md = min(downs, key=lambda r: r['down']) if downs else None
        yy = [r for r in rows if r['yrs']]; my = max(yy, key=lambda r: r['yrs']) if yy else None
        los = [r['lo'] for r in rows if r['lo']]; his = [r['hi'] for r in rows if r['hi']]
        yr = int(today[:4]); soon = [r for r in rows if r['dl'] and int(str(r['dl'])[:4]) <= yr + 1]
        devs = list(dict.fromkeys(r['dv']['name'] for r in rows if r['dv']))
        nm = lambda r: r['o']['name']
        nmc = (lambda r: '%s — %s' % (r['o']['name'], r['o']['city'])) if not x['city'] else nm
        if ar:
            cnt = '%d %s' % (n, 'مشاريع' if n <= 10 else 'مشروع')
            dcnt = 'مطور واحد' if len(devs) == 1 else '%d %s' % (len(devs), 'مطورين' if len(devs) <= 10 else 'مطور')
            title = ('%s بالتقسيط: أسعار ومساحات %s | IMOO' if g else '%s: أسعار وأنظمة سداد %s | IMOO') % (label, cnt)
            sents = ['على IMOO دلوقتي %s فيها %s في %s من %s.' % (cnt, g[2], aname, dcnt) if g else 'على IMOO دلوقتي %s في %s من %s.' % (cnt, aname, dcnt)]
            if los: sents.append('المساحات بتبدأ من %s متر وبتوصل لـ %s متر.' % (fmt(min(los)), fmt(max(his))))
            if cheap: sents.append('أقل سعر بداية مسجل عندنا %s مليون جنيه في %s.' % (fmt(cheap['pr']), nm(cheap)))
            if md: sents.append(('فيه مشاريع من غير مقدم زي %s' % nm(md)) if md['down'] == 0 else ('المقدم بيبدأ من %s%%' % fmt(md['down'])))
            if my: sents[-1] = sents[-1].rstrip('.') + (' والتقسيط بيوصل لـ %s %s في %s.' % (fmt(my['yrs']), 'سنين' if my['yrs'] <= 10 else 'سنة', nm(my)))
            elif md: sents[-1] += '.'
            qa = []
            if cheap: qa.append(('أرخص %s في %s بكام؟' % (g[2] if g else 'مشروع', aname), 'أقل سعر بداية مسجل عندنا %s مليون جنيه في %s%s، حسب آخر بيانات متاحة.' % (fmt(cheap['pr']), nm(cheap), (' بمساحات من %s متر' % fmt(cheap['lo'])) if cheap['lo'] else '')))
            if md: qa.append(('أقل مقدم في %s كام؟' % aname, ('فيه أنظمة من غير مقدم في ' if md['down'] == 0 else 'المقدم بيبدأ من %s%% في ' % fmt(md['down'])) + '، '.join([nm(r) for r in downs if r['down'] == md['down']][:5]) + '.'))
            if soon: qa.append(('فيه استلام فوري أو قريب في %s؟' % aname, 'أيوه، المشاريع دي تسليمها لحد %d: %s.' % (yr + 1, '، '.join('%s (%s)' % (nm(r), r['dl']) for r in soon[:6]))))
            qa.append(('مين المطورين اللي عندهم %s في %s؟' % (g[2] if g else 'مشاريع', aname), '، '.join(devs[:12]) + ('، وغيرهم.' if len(devs) > 12 else '.')))
            th = ('المشروع', 'السعر يبدأ من', 'المساحات', 'السداد', 'التسليم', 'المطور'); hT, hF, hO = 'مقارنة الأسعار والمساحات', 'أسئلة عن %s' % label, 'صفحات تانية تفيدك'
            prf = '%s مليون'; wm = 'أهلًا IMOO، بدوّر على %s.' % label; ask = 'اسأل عن %s على واتساب' % label
        else:
            cnt = '%d project%s' % (n, '' if n == 1 else 's')
            title = ('%s: prices & sizes, %s | IMOO' if g else '%s: prices & payment plans, %s | IMOO') % (label, cnt)
            sents = ['IMOO currently lists %s in %s%s from %d developers.' % (cnt, aname, (' with ' + g[3].lower()) if g else '', len(devs))]
            if los: sents.append('Sizes range from %s to %s m².' % (fmt(min(los)), fmt(max(his))))
            if cheap: sents.append('The lowest starting price on record is EGP %s million at %s.' % (fmt(cheap['pr']), nm(cheap)))
            if md: sents.append('Some plans need no down payment, such as %s.' % nm(md) if md['down'] == 0 else 'Down payments start from %s%%.' % fmt(md['down']))
            if my: sents.append('Installments reach %s years at %s.' % (fmt(my['yrs']), nm(my)))
            qa = []
            if cheap: qa.append(('What is the lowest price for %s in %s?' % (g[3].lower() if g else 'a project', aname), 'The lowest starting price on record is EGP %s million at %s%s, based on the latest available data.' % (fmt(cheap['pr']), nm(cheap), (', with sizes from %s m²' % fmt(cheap['lo'])) if cheap['lo'] else '')))
            if md: qa.append(('What is the lowest down payment in %s?' % aname, ('No down payment is required on some plans at ' if md['down'] == 0 else 'Down payments start from %s%% at ' % fmt(md['down'])) + ', '.join([nm(r) for r in downs if r['down'] == md['down']][:5]) + '.'))
            if soon: qa.append(('Is anything ready or close to delivery in %s?' % aname, 'Yes. These projects are due by %d: %s.' % (yr + 1, ', '.join('%s (%s)' % (nm(r), r['dl']) for r in soon[:6]))))
            qa.append(('Which developers have %s in %s?' % (g[3].lower() if g else 'projects', aname), ', '.join(devs[:12]) + (', and others.' if len(devs) > 12 else '.')))
            th = ('Project', 'Price from', 'Sizes', 'Payment', 'Delivery', 'Developer'); hT, hF, hO = 'Compare prices and sizes', '%s: FAQs' % label, 'Related pages'
            prf = 'EGP %sM'; wm = 'Hi IMOO, I am looking for: %s.' % label; ask = 'Ask on WhatsApp'
        intro = ' '.join(sents)
        url = base + 'c/%s/' % x['slug']; other = (URL + 'en/c/%s/' if ar else URL + 'c/%s/') % x['slug']
        img = next((u for r in rows for u in r['o'].get('images', []) if u.startswith('https://')), URL + 'assets/og-image_1200x630.png')
        crumbs = [(l['home'], base)] + ([(lp_label(dict(x, g=None), lang), base + 'c/%s/' % AREA_SLUG[x['city']])] if g and x['city'] else []) + [(label, url)]
        ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': label, 'description': intro, 'url': url, 'inLanguage': lang, 'dateModified': max(r['o'].get('updatedAt') or '' for r in rows),
               'about': {'@type': 'Place', 'name': aname, 'address': {'@type': 'PostalAddress', 'addressLocality': aname, 'addressCountry': 'EG'}},
               'mainEntity': {'@type': 'ItemList', 'numberOfItems': n, 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': nm(r), 'url': base + 'p/%s/' % r['o']['id']} for k, r in enumerate(rows)]}},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': b} for k, (a, b) in enumerate(crumbs)]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in qa]}]
        h = [head(title, intro, url, img, ld, waq(wm), other)]
        h.append('<nav class="bc"><a href="../../index.html">%s</a> › %s%s</nav>' % (l['home'], ('<a href="../%s/index.html">%s</a> › ' % (AREA_SLUG[x['city']], e(crumbs[1][0]))) if g and x['city'] else '', e(label)))
        h.append('<h1>%s</h1><p style="margin:10px 0 0">%s</p>' % (e(label), e(intro)))
        size = lambda r: '—' if not r['lo'] else '%s%s %s' % (fmt(r['lo']), (' – %s' % fmt(r['hi'])) if r['hi'] and r['hi'] != r['lo'] else '', m2)
        h.append('<section class="box"><h2>%s</h2><div style="overflow-x:auto"><table class="ut"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div><p class="note">%s</p></section>' % (e(hT), ''.join('<th>%s</th>' % t for t in th), ''.join(
            '<tr><td><a href="../../p/%s/index.html" style="color:inherit">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(r['o']['id']), e(nmc(r)),
            e(prf % fmt(r['pr'])) if r['pr'] else '—', e(size(r)), e(r['plan'] or '—'), e(str(r['dl'] or '—')), ('<a href="../../d/%s/index.html" style="color:inherit;font-weight:500">%s</a>' % (e(r['dv']['slug']), e(r['dv']['name']))) if r['dv'] else '—') for r in rows), e(l['note'])))
        h.append('<section class="box"><h2>%s</h2>%s</section>' % (e(hF), ''.join('<h3 style="font-size:18px;margin:12px 0 4px">%s</h3><p style="margin:0">%s</p>' % (e(a), e(b)) for a, b in qa)))
        rel = [y for y in LP if y is not x and (y['city'] == x['city'] or (y['g'] is g))]
        h.append('<section class="box"><h2>%s</h2><p style="margin:0">%s</p></section>' % (e(hO), ' · '.join('<a href="../%s/index.html">%s</a>' % (y['slug'], e(lp_label(y, lang))) for y in rel)))
        h.append('<div class="cta"><a class="wa" href="%s">%s</a><a class="wa p" href="../../index.html#contact">%s</a></div>' % (e(waq(wm)), e(ask), e(l['leave'])))
        h.append(foot)
        os.makedirs(os.path.join(root, 'c', x['slug']), exist_ok=True)
        open(os.path.join(root, 'c', x['slug'], 'index.html'), 'w', encoding='utf-8').write(clean_links('\n'.join(h), lang))
        lpages.append((url, max(r['o'].get('updatedAt') or '' for r in rows) or today, label, n))
    return pages, len(bydev), lpages

build_index('ar'); build_index('en')
pages_ar, ndev, lp_ar = build_pages('ar')
pages_en, _, lp_en = build_pages('en')

IMG_BY_ID = {p['id']: [u for u in (p.get('images') or []) if u.startswith('https://')][:5] for p in P}
def sm_imgs(u):
    # صور المشروع في الـ sitemap (Google Images): أول 5 صور رسمية لصفحة كل مشروع
    m = re.search(r'/p/([^/]+)/$', u)
    return ''.join('<image:image><image:loc>%s</image:loc></image:image>' % e(i) for i in IMG_BY_ID.get(m.group(1), [])) if m else ''
open(os.path.join(d, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
    + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n' % (e(u), today) for u in (URL, URL + 'en/'))
    + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.8</priority>%s</url>\n' % (e(u), m, sm_imgs(u)) for u, m, *_ in lp_ar + lp_en + pages_ar + pages_en)
    + '</urlset>\n')
bots = ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended']
open(os.path.join(d, 'robots.txt'), 'w', encoding='utf-8').write(''.join('User-agent: %s\nAllow: /\n\n' % b for b in bots) + 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % URL)
cities_en = sorted({p['city'] for p in PE})
open(os.path.join(d, 'llms.txt'), 'w', encoding='utf-8').write(
    '# IMOO Real Estate\n\n> Real estate advisory and marketing company in Egypt. Helps buyers, free and with no commission, find apartments, villas, chalets, shops, offices and clinics for sale in installments across projects from every developer in Egypt\'s new cities: '
    + ', '.join(cities_en) + '. 20,000+ units available. WhatsApp: +' + C['WHATSAPP'] + '. Site in Arabic (%s) and English (%sen/).\n\n' % (URL, URL)
    + '## Site\n- [Home & AI advisor](%sen/): an AI advisor that recommends the top 3 projects by budget, area, unit type and down payment.\n- [All projects](%sen/#all-projects)\n\n## Projects\n' % (URL, URL)
    + ''.join('- [%s](%s): %s in %s\n' % (n, u, k, c) for u, m, n, s, c, k in pages_en if c)
    + '\n## All projects in one table\n- [Projects as Markdown (Arabic)](%sprojects.md)\n' % URL
    + '\n## Areas & property types\n' + ''.join('- [%s](%s): %d projects compared by price, size, payment plan and delivery\n' % (n, u, k) for u, m, n, k in lp_en)
    + '\n## Developers\n' + ''.join('- [%s](%s)\n' % (n, u) for u, m, n, s, c, k in pages_en if not c))
if missing: print('⚠️ %d نص من بيانات المشاريع مالهوش ترجمة إنجليزي في i18n_en.json (هيتخفي في النسخة الإنجليزي)' % len(missing), sorted(missing))
print('built', len(P), 'projects (ar+en) +', ndev, 'developer pages')

# ---- الموقع الرسمي (site/): الصفحة الرئيسية وبياناتها. الـ Worker على كلاودفلير بيقراهم من الريبو ----
def official_site():
    MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
    month = '%s %s' % (MONTHS[int(today[5:7]) - 1], today[:4])
    DV = json.load(open(os.path.join(d, 'developers.json'), encoding='utf-8'))
    def n1(x): return '{:,.1f}'.format(x + 1e-9).rstrip('0').rstrip('.')
    def row(p):
        dv = DV.get(p['developer']) or {}
        im = [u for u in p.get('images') or [] if u.startswith('https://')]
        pf = p.get('priceFrom')
        price = pf or (p['ppm'] * p['areaFrom'] / 1e6 if p.get('ppm') and p.get('areaFrom') else None)
        return {'id': p['id'], 'n': p.get('brandName') or p['name'], 'en': p['nameEn'], 'dev': p['developer'], 'devEn': dv.get('en', ''), 'logo': dv.get('logo') or None,
                'city': p['city'], 'dist': p.get('district', ''), 't': p['types'], 'pur': p.get('purposes', []), 'price': round(price, 2) if price else None, 'from_': bool(pf),
                'dp': p.get('downPct'), 'y': p.get('years'), 'dl': p.get('delivery'), 'a1': p.get('areaFrom'), 'a2': p.get('areaTo'), 'ld': p.get('launchDate') or None,
                'img': im[1 if len(im) > 2 else 0] if im else None, 'fin': p.get('finishing', '')}
    D = [row(p) for p in P if not p.get('soldOut')]
    sd = os.path.join(d, 'site')
    json.dump(D, open(os.path.join(sd, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    cities = {}
    for p in D: cities.setdefault(p['city'], []).append(p)
    tc = {}
    for p in D:
        for t in p['t']: tc[t] = tc.get(t, 0) + 1
    ndv = len({p['dev'] for p in D})
    low = lambda ps: min((p for p in ps if p['price']), key=lambda p: p['price'], default=None)
    yrs = lambda y: '%s %s' % (y, 'سنة' if y > 10 else 'سنين')
    f = os.path.join(sd, 'index.html')
    h = open(f, encoding='utf-8').read()
    def sub(rx, to, least=1):
        nonlocal h
        h, k = re.subn(rx, to, h)
        if k < least: sys.exit('site/index.html: النمط مش موجود: ' + rx)
    sub(r'\d+ مشروع من \d+ مطور', '%d مشروع من %d مطور' % (len(D), ndv))
    sub(r'(data-count="projects">)\d+', r'\g<1>%d' % len(D)); sub(r'(data-count="devs">)\d+', r'\g<1>%d' % ndv)
    sub(r'"dateModified":"[\d-]+"', '"dateModified":"%s"' % today)
    sub(r'محدّثة (?:%s) \d{4}' % '|'.join(MONTHS), 'محدّثة ' + month)
    sub(r'فيه \d+ مشروع بمقدم', 'فيه %d مشروع بمقدم' % sum(1 for p in D if p['dp'] and p['dp'] <= 5))
    sub(r'<b>([^<]+)</b><small class="num">\d+ مشروع(?:، من [\d.,]+ مليون)?</small>', lambda m: '<b>%s</b><small class="num">%d مشروع%s</small>' % (m[1], len(cities[m[1]]), ('، من %s مليون' % n1(low(cities[m[1]])['price'])) if low(cities[m[1]]) else '') if m[1] in cities else m[0])
    sub(r'([^<>]+)<small class="num">\d+ مشروع</small>', lambda m: '%s<small class="num">%d مشروع</small>' % (m[1], tc[m[1]]) if m[1] in tc else m[0])
    a = low(D)
    sub(r'أقل سعر بداية معلن على IMOO في [^<"]*?\.(?=["<])', lambda m: 'أقل سعر بداية معلن على IMOO في %s هو %s مليون جنيه في مشروع %s%s في %s.' % (month, n1(a['price']), e(a['n']), ' من ' + a['dev'] if a['dev'] else '', a['city']))
    apt = []
    for c in ('القاهرة الجديدة', 'الشيخ زايد', 'زايد الجديدة'):
        x = low([p for p in cities.get(c, []) if 'شقة' in p['t']])
        if x: apt.append('الشقق في %s بتبدأ من %s مليون جنيه في مشروع %s%s' % (c, n1(x['price']), e(x['n']), ' من ' + x['dev'] if x['dev'] else ''))
    sub(r'الشقق في القاهرة الجديدة بتبدأ من [^<"]*?(?= الأسعار دي محدّثة)', lambda m: '، و'.join(apt) + '.')
    open(f, 'w', encoding='utf-8').write(h)
    md = ['# IMOO Real Estate: مشاريع المدن الجديدة\n\nUpdated %s. %d projects from %d developers. Prices are developer starting prices in EGP millions. Contact: +%s.\n' % (today, len(D), ndv, C['WHATSAPP'])]
    for c, ps in sorted(cities.items(), key=lambda x: -len(x[1])):
        md.append('\n## %s (%d مشروع)\n\n| المشروع | المطور | الوحدات | السعر | المقدم | التقسيط | التسليم | الصفحة |\n|---|---|---|---|---|---|---|---|' % (c, len(ps)))
        for p in sorted(ps, key=lambda p: p['price'] or 1e9):
            md.append('| %s | %s | %s | %s | %s | %s | %s | %sp/%s/ |' % (p['n'], p['dev'], '، '.join(p['t']), ('%s %s مليون' % ('يبدأ من' if p['from_'] else 'حوالي', n1(p['price']))) if p['price'] else 'السعر عند التواصل',
                      '%s%%' % p['dp'] if p['dp'] is not None else '—', yrs(p['y']) if p['y'] else '—', p['dl'] or '—', URL, p['id']))
    open(os.path.join(sd, 'projects.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('site/: %d مشروع من %d مطور على الموقع الرسمي' % (len(D), ndv))
official_site()
