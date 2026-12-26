import json, glob, os
KW = ['典范', '新概念', '自然拼读', '视听', '晨读', '阅读']
seen = {}
def walk(o, f):
    if isinstance(o, dict):
        nm = o.get('name') or o.get('catName') or o.get('title') or ''
        if isinstance(nm, str) and any(k in nm for k in KW) and len(nm) < 60:
            key = (nm.strip(), o.get('id') or o.get('bookId') or o.get('appId'))
            seen.setdefault(key, f)
        for v in o.values():
            walk(v, f)
    elif isinstance(o, list):
        for v in o:
            walk(v, f)
for f in glob.glob(os.path.join(r'D:\YxgsCapture\_pano', 'survey_raw', '*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    walk(d, os.path.basename(f))
for k, v in sorted(seen.items(), key=lambda x: x[0][0]):
    print('%-46s %-22s' % (k[0][:44], k[1]))
print('total', len(seen))
