# LLM-as-Judge
# run using python -m eval.run_answer_eval

import json
import anthropic
from src.config import ANTHROPIC_API_KEY, JUDGE_MODEL
from src.answer import answer


# Newline separator used when constructing the judge's input.
NL = chr(10)

# Initialize the Anthropic client used to evaluate candidate answers.
judge = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# Instructions given to the LLM judge when comparing answers.
JUDGE_PROMPT = '''Compare the candidate answer with the reference answer.

Mark correct only if the candidate states the same key facts and does not
contradict the reference.

Keep the reason under 20 words.'''

# Structured-output schema for the judge's reply. The API enforces this
# shape server-side, so the reply can't be wrapped in prose or drift into
# a second self-corrected JSON object the way free-text JSON could.
JUDGE_SCHEMA = {
    'type': 'object',
    'properties': {
        'correct': {'type': 'boolean'},
        'reason': {'type': 'string'},
    },
    'required': ['correct', 'reason'],
    'additionalProperties': False,
}


def is_correct(question, reference, candidate):
    """Use an LLM judge to determine whether the candidate answer is correct."""

    content = 'Question: {}{}Reference: {}{}Candidate: {}'.format(
        question,
        NL,
        reference,
        NL,
        candidate
    )

    msg = judge.messages.create(
        model=JUDGE_MODEL,
        max_tokens=400,
        system=JUDGE_PROMPT,
        output_config={'format': {'type': 'json_schema', 'schema': JUDGE_SCHEMA}},
        messages=[
            {
                'role': 'user',
                'content': content
            }
        ]
    )

    # output_config.format guarantees the first text block is valid JSON
    # matching JUDGE_SCHEMA, so no parse_json/raw_decode workaround is needed.
    text = next(
        (block.text for block in msg.content if block.type == 'text'),
        None
    )

    if not text:
        print('JUDGE ERROR: no text block in reply')
        return None

    try:
        return bool(json.loads(text)['correct'])
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        # Keep the start of the reply so you can see what the judge returned.
        print('JUDGE PARSE ERROR:', e, '| reply:', text[:200])
        return None


def main(tag='c1000_o150', k=4):
    """Run the evaluation dataset and report answer quality and performance."""

    # Load evaluation questions from the JSONL dataset.
    qs = [
        json.loads(line)
        for line in open('eval/questions.jsonl')
        if line.strip()
    ]

    # Initialize counters for answer quality, refusals, citations, and token usage.
    correct = judge_err = false_ref = ok_ref = n_ans = n_unans = no_cites = tin = tout = 0

    # Store individual response latencies for average and p95 calculations.
    lat = []

    for q in qs:
        # Generate an answer using the configured retrieval and generation settings.
        try:
            r = answer(q['question'], k=k, tag=tag)
        except Exception as e:
            print('ANSWER ERROR', q['id'], e)
            continue

        # Accumulate token usage and response latency.
        tin += r['input_tokens']
        tout += r['output_tokens']
        lat.append(r['latency_s'])

        if q['answerable']:
            # Evaluate questions that have an available reference answer.
            n_ans += 1

            if r['refused']:
                # A refusal is incorrect when the question is answerable.
                false_ref += 1
                print('FALSE REFUSAL', q['id'])
            else:
                # Count answers returned without citations.
                no_cites += (len(r['citations']) == 0)

                # Compare the generated answer against the reference answer.
                ok = is_correct(q['question'], q['reference_answer'], r['answer'])
                if ok is None:
                    judge_err += 1
                    print('JUDGE ERROR', q['id'])
                else:
                    correct += ok
                    if not ok:
                        print('WRONG', q['id'], r['answer'])

        else:
            # Evaluate questions that should not be answered due to missing information.
            n_unans += 1

            # Count appropriate refusals.
            ok_ref += r['refused']

            if not r['refused']:
                # Flag answers that should have been refused.
                print('SHOULD HAVE REFUSED', q['id'], r['answer'])

    # Sort latencies to calculate the 95th percentile.
    lat.sort()

    # Judged answers exclude false refusals and judge errors.
    judged = n_ans - false_ref - judge_err
    print(
        'correct {}/{} false refusals {} judge errors {} no citations {}'.format(
            correct, judged, false_ref, judge_err, no_cites
        )
    )

    # Report how many unanswerable questions were correctly refused.
    print('correct refusals {}/{}'.format(ok_ref, n_unans))

    # Report average input and output token consumption per question.
    print(
        'avg tokens in/out {:.0f}/{:.0f}'.format(
            tin / len(qs),
            tout / len(qs)
        )
    )

    # Report average response latency and the 95th percentile latency.
    print(
        'latency avg {:.2f}s p95 {:.2f}s'.format(
            sum(lat) / len(lat),
            lat[int(0.95 * (len(lat) - 1))]
        )
    )

    return {
        'tag': tag,
        'k': k,
        'correct': correct,
        'judged': judged,
        'false_refusals': false_ref,
        'judge_errors': judge_err,
        'correct_refusals': ok_ref,
        'n_unanswerable': n_unans,
        'avg_tokens_in': tin / len(qs),
        'avg_tokens_out': tout / len(qs),
        'latency_avg_s': sum(lat) / len(lat),
        'latency_p95_s': lat[int(0.95 * (len(lat) - 1))],
    }


if __name__ == '__main__':
    # Run the evaluation with the default retrieval configuration.
    main()
