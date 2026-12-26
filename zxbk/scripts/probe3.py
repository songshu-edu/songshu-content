import requests
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 11)"}
tok = open(r"D:\YxgsCapture\_zxbk\scripts\token_student.txt").read().strip()
H = dict(UA); H.update({"Authorization": "Bearer " + tok, "tenantId": "1", "clienttype": "student"})
C = [
    "https://www.youxuegaoshou.com/nrmsui/resourceapl/student/play_list?resId=5948341294095367308&ct=1&filterType=0&teachFlag=0&detailPreviewType=0",
    "https://www.youxuegaoshou.com/gw/nrmsui/resourceapl/student/play_list?resId=5948341294095367308&ct=1&filterType=0&teachFlag=0&detailPreviewType=0",
    'https://www.youxuegaoshou.com/nrmsui/resourceapl/student/courseDetail?item={"bookId":"5948341294095367308"}',
    "https://api.youxuegaoshou.com/gw/capp/api/eng/ai/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0&appCode=gzyy_zsy_1",
    "https://api.youxuegaoshou.com/gw/capp/api/eng/ai/s/qwrongbook/v1/wrongWord?type=27&limit=5&start=0",
]
for u in C:
    for tag, h in (("token", H), ("noauth", UA)):
        try:
            r = requests.get(u, headers=h, timeout=30)
            print("%-3s %-58s %s %s" % (tag, u[-58:], r.status_code, r.text.replace("\n", " ")[:110]))
        except Exception as e:
            print(tag, u[-40:], "EXC", repr(e)[:60])
