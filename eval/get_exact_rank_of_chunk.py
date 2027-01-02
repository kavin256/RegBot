from src.retrieve import retrieve

q = 'Is screen scraping or data extraction allowed to access customer data under the open finance rules?'
res = retrieve(q, k=500, tag='c1000_o150')   # pull a deep list so we can find the rank
for i, r in enumerate(res):
    if 'data scraping' in r['content'].lower():
        print('rank', i + 1, 'id', r['id'], 'score', round(r['score'], 3),
              r['location'], 'chars', len(r['content']))
        print(r['content'][:400].replace('\n', ' '))