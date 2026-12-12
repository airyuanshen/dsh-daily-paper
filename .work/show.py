import json,sys,re
d=json.load(open('.work/emnlp2026.json'))
ids=sys.argv[1:]
for x in d:
    if any(x['id'].endswith('.'+i) for i in ids):
        print('='*100)
        print(x['id'], x['title'])
        print('AUTHORS:', ', '.join(x['authors'][:8]))
        print('URL:', x['url'])
        print(x['abstract'])
