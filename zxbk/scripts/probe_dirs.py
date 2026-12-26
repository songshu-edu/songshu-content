import requests
UA = {'User-Agent': 'Mozilla/5.0'}
DS = ['tbzzx_ht_1', 'yy_xgnyy', 'xxyy_dcsjmsdx_1', 'xxyy_zxdcsj_1', 'xxyy_xsxsc8z_1',
      'tqmsui_english_grammar', 'tqmsui_junior_exam', 'xxyy_mfzwl1_1']
for d in DS:
    for host in ['https://l1rss.czbanbantong.com', 'https://www.youxuegaoshou.com']:
        try:
            r = requests.get(host + '/h5_release_1/' + d + '/index.html', headers=UA, timeout=20)
            print('%-26s %-12s %s %s' % (d, host.split('//')[1][:12], r.status_code, len(r.content)))
        except Exception as e:
            print(d, 'EXC', repr(e)[:60])
