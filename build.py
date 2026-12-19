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
        t = t.replace('<html lang="ar" dir="rtl" class="js">', '<html lang="en" dir="ltr" class="js">')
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
   h_basic='المعلومات الأساسية', h_units='أنواع الوحدات والمساحات المتاحة', th=('نوع الوحدة', 'الغرف', 'المساحة', 'السعر'), uPrice='من %s مليون', h_time='الجدول الزمني', t_start='بداية الإنشاءات', t_end='التسليم المتوقع',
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
   h_basic='Key information', h_units='Unit types & sizes', th=('Unit type', 'Bedrooms', 'Size', 'Price'), uPrice='from EGP %sM', h_time='Timeline', t_start='Construction start', t_end='Expected delivery',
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
        return ('<!DOCTYPE html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' % (lang, l['dir'])
          + '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">' % (e(title), e(desc), e(url))
          + '<link rel="alternate" hreflang="%s" href="%s"><link rel="alternate" hreflang="%s" href="%s">' % (lang, e(url), l['otherLang'], e(other_href))
          + '<meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s">' % (e(title), e(desc), e(url), e(img))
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
        qa.append((l['qBook'] % name, l['aBook'] % C['WHATSAPP']))
        ld = [{'@context': 'https://schema.org', '@type': 'Place', 'name': name, 'description': desc, 'url': purl, 'inLanguage': lang,
               'address': {'@type': 'PostalAddress', 'addressLocality': city, 'addressCountry': 'EG'}, **({'image': imgs} if imgs else {})},
              {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': l['home'], 'item': base},
                  {'@type': 'ListItem', 'position': 2, 'name': l['all'], 'item': base + '#all-projects'},
                  {'@type': 'ListItem', 'position': 3, 'name': name, 'item': purl}]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
        wa = waq(l['waMsg'] % (name, sub, city))
        h = [head(title, desc, purl, imgs[0] if imgs else URL + 'assets/og-image_1200x630.png', ld, wa, other)]
        h.append('<nav class="bc"><a href="../../index.html">%s</a> › <a href="../../index.html#all-projects">%s</a> › %s</nav>' % (l['home'], l['all'], e(name)))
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
        h.append('<p class="note">%s%s</p>' % (e(l['upd'] % p['updatedAt']) if p.get('updatedAt') else '', e(l['note'])))
        h.append(CMPJS); h.append(foot)
        os.makedirs(os.path.join(root, 'p', p['id']), exist_ok=True)
        open(os.path.join(root, 'p', p['id'], 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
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
        ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': dv['name'], **({'alternateName': dv['sub']} if dv['sub'] else {}), **({'logo': dv['logo']} if dv['logo'] else {})}
        h = [head(title, desc, durl, URL + 'assets/og-image_1200x630.png', ld, waq(l['dWa'] % dv['name']), other)]
        h.append('<nav class="bc"><a href="../../index.html">%s</a> › <a href="../../index.html#all-projects">%s</a> › %s</nav>' % (l['home'], l['all'], e(dv['name'])))
        h.append('<section class="box dev" style="margin-top:14px">%s<div><h1 style="margin:0">%s</h1><p>%s</p></div></section>' % (logo_html(dv), e(dv['name']), e(dv['about'] or '')))
        h.append('<h2 style="margin-top:24px">%s</h2><div class="plist">%s</div>' % (e(l['dH'] % (dv['name'], len(ps))), ''.join(
            '<a href="../../p/%s/index.html"><b>%s</b><span>%s · %s</span></a>' % (e(p['id']), e(p['name'] + ' ' + p['nameEn']), e(p['city']), e(l['sep'].join(p['types']))) for p in ps)))
        h.append(foot)
        os.makedirs(os.path.join(root, 'd', slug), exist_ok=True)
        open(os.path.join(root, 'd', slug, 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))
        pages.append((durl, today, dv['name'], dv['sub'], '', ''))
    return pages, len(bydev)

build_index('ar'); build_index('en')
pages_ar, ndev = build_pages('ar')
pages_en, _ = build_pages('en')

open(os.path.join(d, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>\n' % (e(u), today) for u in (URL, URL + 'en/'))
    + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n' % (e(u), m) for u, m, *_ in pages_ar + pages_en)
    + '</urlset>\n')
bots = ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended']
open(os.path.join(d, 'robots.txt'), 'w', encoding='utf-8').write(''.join('User-agent: %s\nAllow: /\n\n' % b for b in bots) + 'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % URL)
cities_en = sorted({p['city'] for p in PE})
open(os.path.join(d, 'llms.txt'), 'w', encoding='utf-8').write(
    '# IMOO Real Estate\n\n> Real estate advisory and marketing company in Egypt. Helps buyers, free and with no commission, find apartments, villas, chalets, shops, offices and clinics for sale in installments across projects from every developer in Egypt\'s new cities: '
    + ', '.join(cities_en) + '. 20,000+ units available. WhatsApp: +' + C['WHATSAPP'] + '. Site in Arabic (%s) and English (%sen/).\n\n' % (URL, URL)
    + '## Site\n- [Home & AI advisor](%sen/): an AI advisor that recommends the top 3 projects by budget, area, unit type and down payment.\n- [All projects](%sen/#all-projects)\n\n## Projects\n' % (URL, URL)
    + ''.join('- [%s](%s): %s in %s\n' % (n, u, k, c) for u, m, n, s, c, k in pages_en if c)
    + '\n## Developers\n' + ''.join('- [%s](%s)\n' % (n, u) for u, m, n, s, c, k in pages_en if not c))
if missing: print('⚠️ %d نص من بيانات المشاريع مالهوش ترجمة إنجليزي في i18n_en.json (هيتخفي في النسخة الإنجليزي)' % len(missing))
print('built', len(P), 'projects (ar+en) +', ndev, 'developer pages')
