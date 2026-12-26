import re, sys, json
p = r"D:\YxgsCapture\_zxbk\zsy\assets_main_index.fa4e5.js"
s = open(p, encoding="utf-8", errors="ignore").read()
pats = sys.argv[1:]
for ptn in pats:
    ms = list(re.finditer(ptn, s))
    print("### %s  hits=%d" % (ptn, len(ms)))
    for m in ms[:6]:
        a = max(0, m.start() - 180); b = min(len(s), m.end() + 220)
        print("  ..." + s[a:b].replace("\n", " ") + "...")
