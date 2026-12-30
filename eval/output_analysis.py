from src.retrieve import retrieve
for qid, q in [('q05', 'Is screen scraping or data extraction allowed to access customer data under the open finance rules?'),
               ('q07', 'Where must Open Finance Providers store data related to open finance services?'),
               ('q11', 'Who must have a unique ID under PCI DSS?'),
               ('q13', 'Does using a PCI DSS compliant third-party service provider make a merchant compliant?')]:
    print('\n==', qid)
    for r in retrieve(q, k=6):
        print(round(r['score'], 3), r['doc'], r['location'], '|', r['content'][:200].replace('\n', ' '))