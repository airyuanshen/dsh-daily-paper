import urllib.request, re, os, json, html, sys
ids = sys.argv[1:]
os.makedirs('.work/cur/pages', exist_ok=True)
for pid in ids:
    url=f'https://iclr.cc/virtual/2026/poster/{pid}'
    out=f'.work/cur/pages/{pid}.html'
    if not os.path.exists(out):
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        data=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','ignore')
        open(out,'w').write(data)
    s=open(out).read()
    title=re.search(r'<title>(.*?)</title>',s,re.S)
    abst=re.search(r'<div class="abstract[^>]*>(.*?)</div>',s,re.S)
    if not abst: abst=re.search(r'Abstract</h[1-6]>(.*?)</div>',s,re.S)
    print('='*80)
    print(pid, html.unescape(re.sub('<[^>]+>','',title.group(1))).strip() if title else '')
    for pat in ['pdf','openreview','openreview.net','Arxiv','arxiv']:
        hits=re.findall(r'href="([^"]*(?:%s)[^"]*)"'%pat,s,re.I)
        if hits: print(pat, hits[:4])
    if abst:
        text=html.unescape(re.sub('<[^>]+>',' ',abst.group(1)))
        print('ABSTRACT:', ' '.join(text.split())[:1800])
    else:
        print('NO ABSTRACT')
