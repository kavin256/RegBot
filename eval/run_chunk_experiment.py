# Step 11: the chunk-size experiment.
# One variable (chunk size / overlap) changes per run, everything else is
# held fixed. Run with: python -m eval.run_chunk_experiment

from src.ingest import ingest
from eval.run_retrieval_eval import evaluate as evaluate_retrieval
from eval.run_answer_eval import main as evaluate_answers

CONFIGS = [(500, 75), (1000, 150), (1500, 200)]
K = 4

# How many top configs (by retrieval hit rate) also get the more expensive
# answer eval, per Step 11: "run the answer eval for the best two settings".
TOP_N_FOR_ANSWER_EVAL = 2


def main():
    retrieval_results = []
    for size, overlap in CONFIGS:
        ingest(size, overlap)
        retrieval_results.append(evaluate_retrieval('c{}_o{}'.format(size, overlap), K))

    best = sorted(retrieval_results, key=lambda r: r['hit_rate'], reverse=True)[:TOP_N_FOR_ANSWER_EVAL]
    answer_results = {r['tag']: evaluate_answers(tag=r['tag'], k=K) for r in best}

    print()
    print('{:<12} {:>10} {:>6} {:>10} {:>16} {:>14}'.format(
        'Config', 'Hit rate', 'MRR', 'Correct', 'False refusals', 'Avg tokens in'
    ))
    for r in retrieval_results:
        a = answer_results.get(r['tag'])
        correct_col = '{}/{}'.format(a['correct'], a['judged']) if a else '-'
        false_ref_col = a['false_refusals'] if a else '-'
        tokens_col = '{:.0f}'.format(a['avg_tokens_in']) if a else '-'
        print('{:<12} {:>10.2f} {:>6.2f} {:>10} {:>16} {:>14}'.format(
            r['tag'], r['hit_rate'], r['mrr'], correct_col, false_ref_col, tokens_col
        ))


if __name__ == '__main__':
    main()
