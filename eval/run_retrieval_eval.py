# run with python -m eval.run_retrieval_eval c1000_o150 4

import json, sys
from src.retrieve import retrieve

def norm(s):
    return ' '.join(s.lower().split())

def evaluate(tag, k):
    """Measure retrieval quality for one chunking configuration.

    For every answerable question, retrieve the top-k chunks and check whether
    the gold snippet appears in any of them. Reports:
      - hit_rate: share of questions where the gold snippet is in the top k
      - mrr: mean reciprocal rank, where a hit at rank r scores 1/r and a miss scores 0
    """
    # Load the eval set. Each line is one JSON object; skip blank lines.
    qs = [json.loads(line) for line in open('eval/questions.jsonl') if line.strip()]

    # Keep only answerable questions. Unanswerable ones have no gold snippet,
    # so there is nothing for retrieval to find. Step 10 covers those.
    qs = [q for q in qs if q['answerable']]

    hits = 0        # questions where the gold snippet appeared in the top k
    rr = 0.0        # running sum of reciprocal ranks (1/rank of the first hit)

    for q in qs:
        # Run the same retrieval the real API uses, with the same chunking tag.
        res = retrieve(q['question'], k=k, tag=tag)

        # Find the rank (1-based) of the first chunk that contains the gold snippet.
        # norm() lowercases and collapses whitespace so line breaks in the PDF text
        # don't cause false misses. next() returns None if no chunk matches.
        rank = next((i + 1 for i, r in enumerate(res) if norm(q['gold_snippet']) in norm(r['content'])), None)

        if rank:
            # Hit: count it, and add its reciprocal rank to the MRR total.
            hits += 1
            rr += 1 / rank
            # Print every hit with its rank, so you can see the full picture.
            print('HIT ', q['id'], 'rank', rank, '-', q['question'])
        else:
            # Miss: print it so you can investigate why retrieval failed.
            print('MISS', q['id'], q['question'])

    # Average over all answerable questions. A miss contributes 0 to MRR
    # but still counts in the denominator, so the scores are honest.
    n = len(qs)
    print('{} k={} hit_rate={:.2f} mrr={:.2f}'.format(tag, k, hits / n, rr / n))

    return {'tag': tag, 'k': k, 'hit_rate': hits / n, 'mrr': rr / n}

if __name__ == '__main__':
    evaluate(sys.argv[1], int(sys.argv[2]))