from src.retrieve import retrieve

questions = [
    # answerable: you verified these answers are in your PDFs
    'What does strong customer authentication require?',
    'Who must be able to access account information under open banking rules?',
    # unanswerable: nothing in your documents covers these
    'What is the capital of Australia?',
    'How do I bake sourdough bread?',
]

for q in questions:
    print('\nQ:', q)
    for r in retrieve(q, k=3):
        print(f"  score={r['score']:.3f}  {r['doc']} {r['location']}  chunk {r['id']}")
        print('     ', r['content'][:1250].replace('\n', ' '), '...')
