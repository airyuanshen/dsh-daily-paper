import sys, re
from pypdf import PdfReader
for p in sys.argv[1:]:
    r=PdfReader(p)
    txt='\n'.join((pg.extract_text() or '') for pg in r.pages)
    out=p.replace('.pdf','.txt')
    open(out,'w').write(txt)
    print(out, len(txt), 'chars', len(r.pages), 'pages')
