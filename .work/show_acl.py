import json,sys
d=json.load(open('.work/acl2026.json'))
for x in d:
    if x['id'] in [f'2026.acl-long.{i}' for i in sys.argv[1:]]:
        print('='*100)
        print(x['id'], x['title'])
        print('AUTHORS:', ', '.join(x['authors'][:8]))
        print('URL:', x['url'])
        print(x['abstract'])
