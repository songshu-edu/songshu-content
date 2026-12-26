import requests, json
tok = open(r"D:\YxgsCapture\_zxbk\scripts\token_student.txt").read().strip()
H = {"Authorization": "Bearer " + tok, "tenantId": "1", "clienttype": "student", "User-Agent": "Mozilla/5.0 (Linux; Android 11)"}
H0 = {"User-Agent": "Mozilla/5.0 (Linux; Android 11)"}
P = "/gw/rmsreses/play_list?resId=5948341294095367308&ct=1&filterType=0&teachFlag=0&detailPreviewType=0"
Q = "/gw/capp/api/eng/ai/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0"
for host in ["https://l1rss.czbanbantong.com", "https://api.youxuegaoshou.com"]:
    for path, tag in [(P, "play_list"), (Q, "wrongWord")]:
        for hd, tn in [(H, "token"), (H0, "noauth")]:
            try:
                r = requests.get(host + path, headers=hd, timeout=30)
                print("%-28s %-10s %-7s %s %s" % (host.split("//")[1][:26], tag, tn, r.status_code,
                                                  r.text.replace("\n", " ")[:130]))
            except Exception as e:
                print(host, tag, tn, "EXC", repr(e)[:80])
