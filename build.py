# يبني index.html من template.html + projects.json + config.json
# التشغيل: python3 build.py
import json, os
d = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(d, 'template.html'), encoding='utf-8').read()
p = json.load(open(os.path.join(d, 'projects.json'), encoding='utf-8'))
c = json.load(open(os.path.join(d, 'config.json'), encoding='utf-8'))
t = t.replace('__PROJECTS__', json.dumps(p, ensure_ascii=False).replace('<', '\\u003c'))
for k in ['WHATSAPP', 'FACEBOOK', 'INSTAGRAM']:
    t = t.replace('__%s__' % k, c[k])
t = t.replace('__WEBHOOK__', c.get('LEADS_WEBHOOK', ''))
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(t)
print('built', len(p), 'projects')
