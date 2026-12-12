import re,html,glob,sys
for f in sorted(glob.glob('.work/icml_pages/*.html')):
    h=open(f,encoding='utf-8',errors='ignore').read()
    title=re.search(r'<title>(.*?)</title>',h,re.S)
    authors=re.findall(r'<meta name="citation_author" content="([^"]*)"',h)
    abst=re.search(r'<div id="abstract" class="abstract">(.*?)</div>',h,re.S)
    def c(s): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',s))).strip() if s else ''
    print('='*100)
    print(f.split('/')[-1])
    print(c(title.group(1)) if title else '')
    print('AUTHORS:', ', '.join(authors))
    print(c(abst.group(1)) if abst else 'NO ABSTRACT')
