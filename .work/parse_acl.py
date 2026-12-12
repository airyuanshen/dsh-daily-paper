import re, html, json, sys
path, venue = sys.argv[1], sys.argv[2]
h=open(path,encoding='utf-8',errors='ignore').read()
# find each paper anchor and slice until next paper block
pat = re.compile(r'<strong><a class=align-middle href=/(\d{4}\.[a-z-]+\.\d+)/>(.*?)</a></strong><br>(.*?)</span></div>', re.S)
abs_pat = re.compile(r'<div class="card bg-light mb-2 mb-lg-3 collapse abstract-collapse" id=abstract-[^>]*><div class="card-body p-3 small acl-markup-paragraphs">(.*?)</div></div>', re.S)
out=[]
for m in pat.finditer(h):
    pid, title_html, authors_html = m.group(1), m.group(2), m.group(3)
    # abstract: search forward until next paper title
    nxt = h.find('<strong><a class=align-middle href=/', m.end())
    chunk = h[m.end(): nxt if nxt!=-1 else m.end()+20000]
    am = abs_pat.search(chunk)
    abstract = am.group(1) if am else ''
    def clean(s):
        s = re.sub(r'<[^>]+>', '', s)
        s = html.unescape(s)
        return re.sub(r'\s+', ' ', s).strip()
    title = clean(title_html).replace('  ',' ')
    # acl-fixed-case spans split words; removing tags joins them correctly? may need spaces
    authors = [clean(a) for a in re.findall(r'<a href=/people/[^>]+>(.*?)</a>', authors_html)]
    out.append({'id':pid,'title':title,'authors':authors,'abstract':clean(abstract),'url':f'https://aclanthology.org/{pid}/'})
print(json.dumps(out, ensure_ascii=False))
