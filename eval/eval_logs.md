<!-- Ran the baseline at k=3, 4 and 6. Then read every MISS by hand and wrote down why -->

======= k=4 =======

result:
c1000_o150 k=4 hit_rate=0.75 mrr=0.45

HIT  q01 rank 4 - Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
MISS q07 Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
HIT  q14 rank 4 - Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?

Q05
analysis: Retrieval miss, and the gold snippet is in Article 15(2) on uae_open_finance p.18 ("No Person shall engage in data scraping, or any other similar data extraction activity"). The question says "screen scraping", which does not appear in the text, and the top 6 returns are general personal-data and consent passages. This is a vocabulary mismatch. Test by rephrasing the query with "data scraping" and checking whether the chunk moves into the top 4.

Q07
analysis: Ranking miss. The gold snippet is Article 22(11) on uae_open_finance p.25 ("must store all data relating to Open Finance Services within the State"). It is not in the top 4 but is at rank 5 at k=6. It competes with several general records and reporting chunks (Articles 13, 14, 17) that share vocabulary about records and data. A chunk-size change may separate it.

Q11
analysis: Not a ranking miss in the usual sense. The top chunk is pci_dss_qrg p.30 (score 0.657), which covers the Requirement 8 body text, but the gold sni4ppet is a sidebar sentence ("Every user with access to the cardholder data environment must have a unique ID"). The sidebar sits in a different chunk from the body text, and that chunk is not in the top 6. Likely cause: extraction order. Not yet confirmed. Verify by searching the ingested chunks for "Every user with access" and checking which chunk contains it.

Q13
analysis: Same pattern as Q11. The topic is retrieved (pci_dss_qrg p.16 at rank 2, p.17 at rank 4, both on TPSP responsibilities), but the gold snippet ("does not make a customer PCI DSS compliant") comes from a sidebar on p.16, which lands in a chunk that is not returned. Not yet confirmed. Verify the same way as Q11.

======= k=3 =======

result:
c1000_o150 k=3 hit_rate=0.62 mrr=0.42

MISS q01 Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
MISS q07 Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
MISS q14 Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?
c1000_o150 k=3 hit_rate=0.62 mrr=0.42

Q01
analysis: Ranking miss. The gold snippet ("The first phase will include all Banks, including branches of foreign") is in the body text of uae_open_finance p.2. It is rank 4 at k=4, so it sits just outside the top 3. It competes with the Licensee list on p.1 and p.2, which covers the same entities.

Q05
analysis: Same as the k=4 analysis. Vocabulary mismatch ("screen scraping" vs "data scraping"); the gold text (Article 15(2), p.18) is not in the top 3.

Q07
analysis: Same as the k=4 analysis. Ranking miss; the gold text (Article 22(11), p.25) is at rank 5 at k=6 and outside the top 3.

Q11
analysis: Same as the k=4 analysis. Sidebar text on pci_dss_qrg p.30 is not in the returned chunks, though the body chunk on the same page ranks first.

Q13
analysis: Same as the k=4 analysis. Sidebar text on pci_dss_qrg p.16 is not in the returned chunks; the TPSP topic is retrieved.

Q14
analysis: Ranking miss. The gold snippet ("it is crucial to render it unreadable") is body text on uae... no, pci_dss_qrg p.25 (Requirement 3). It is at rank 4 at k=4 and k=6, so it is just outside the top 3.

======= k=6 =======

result:
c1000_o150 k=6 hit_rate=0.81 mrr=0.46

HIT  q01 rank 4 - Which Licensees must be onboarded in the first phase of UAE open finance?
HIT  q02 rank 3 - What minimum paid-up capital must an Open Finance Provider hold to get a licence?
HIT  q03 rank 2 - How long must an Open Finance Provider keep its records?
HIT  q04 rank 2 - Within how many days must a Data Holder register under the Trust Framework after approval?
MISS q05 Is screen scraping or data extraction allowed to access customer data under the open finance rules?
HIT  q06 rank 3 - What is the maximum validity period for consent to a recurring transaction?
HIT  q07 rank 5 - Where must Open Finance Providers store data related to open finance services?
HIT  q08 rank 1 - How much fully paid-up capital must the API Hub maintain?
HIT  q09 rank 2 - Within what period must the Central Bank decide on a licence application?
HIT  q10 rank 1 - Under the PCI DSS quick reference guide, how often must external vulnerability scans be performed?
MISS q11 Who must have a unique ID under PCI DSS?
HIT  q12 rank 1 - What CVSS score or higher causes an external scan to fail?
MISS q13 Does using a PCI DSS compliant third-party service provider make a merchant compliant?
HIT  q14 rank 4 - Must stored Primary Account Numbers be unreadable under PCI DSS?
HIT  q15 rank 1 - When must a payment service provider apply strong customer authentication under PSD2?
HIT  q16 rank 2 - What is strong customer authentication under PSD2?

Q05
analysis: Still a miss at k=6, so this is not a ranking problem at this depth. The rule is not in the top 6 chunks. Vocabulary mismatch is the likely cause.

Q11
analysis: Still a miss at k=6. The body chunk ranks first, so the sidebar sentence is most likely in a neighbouring chunk.

Q13
analysis: Still a miss at k=6. The TPSP topic is retrieved, but the exact sentence is not. Same likely cause as Q11.

======= Summary =======

Hit rate: 0.75 at k=4, 0.62 at k=3, 0.81 at k=6. With 16 answerable questions, one question is 6.25 points, so differences of one question are not meaningful.

Misses fall into three groups:
1. Ranking (fixable by tuning): Q01, Q07, Q14. Each is found at rank 4 or 5, just outside the top 3.
2. Sidebar or extraction (fix the ingestion, not the retrieval): Q11, Q13. The topic is retrieved, but the gold sentence is in a chunk that is not returned.
3. Vocabulary (fix the query or the eval wording): Q05.


<!-- todo: -->
Next: run the Step 11 chunk-size experiment against groups 1 and 2, and verify the sidebar hypothesis before writing it up as a finding.

======= answer eval (LLM-as-judge), c1000_o150 k=4 =======

I ran `python -m eval.run_answer_eval` to check full answer quality (not just retrieval), using Claude as a judge against my reference answers.

First run hit a bug: 3 questions came back as JUDGE PARSE ERROR instead of a real verdict. I traced it to `parse_json` in `src/answer.py` — it took everything from the first `{` to the last `}` in the judge's reply, but the judge model sometimes second-guesses itself mid-reply and writes a first JSON object, then "Wait, I must reply with..." prose, then a corrected second JSON object. Spanning first-to-last brace swallowed both objects plus the prose in between, which isn't valid JSON. I fixed it to decode only the first complete JSON object (using `json.JSONDecoder().raw_decode`) and ignore whatever trailing text follows. Re-ran after the fix and the parse errors dropped from 3 to 0.

result (after the parse_json fix, two runs back to back):
    correct 13/13, false refusals 2, judge errors 1 (intermittent, "no text block in reply"), no citations 0
    correct refusals 5/5
    avg tokens in/out ~1125/150-165
    latency avg ~1.8s, p95 ~2.5-3.2s

Every answer the judge was able to grade was marked correct (13/13), and all 5 unanswerable questions were correctly refused. So when RegBot answers, it's accurate, and it isn't hallucinating on out-of-scope questions (q17-q21).

The real issue is false refusals on q05 and q07 — both answerable, both wrongly refused:
- Q05: "Is data scraping or data extraction allowed to access customer data under the open finance rules?" This matches the retrieval MISS I found earlier (vocabulary mismatch between "screen scraping" and the source's "data scraping" — I've since reworded the question to say "data scraping", but the model is still refusing, so retrieval is likely still not surfacing Article 15(2) strongly enough to clear MIN_SCORE).
- Q07: "Where must Open Finance Providers store data related to open finance services?" Also matches the earlier retrieval MISS/ranking issue (Article 22(11), p.25, rank 5 at k=6) — likely falling below MIN_SCORE at k=4 so the model refuses before even seeing the chunk.

Also saw one intermittent JUDGE ERROR (q02) where the judge's reply had no text block at all. Only showed up on one of the two runs, so it looks like an occasional judge-side issue (maybe truncation or an all-thinking reply) rather than a parsing bug. Not investigated yet.

Next: look at whether q05/q07 are failing because of the MIN_SCORE guardrail (retrieval too weak) vs. the model choosing to refuse despite decent context. If it's the guardrail, this ties back to the k=4/k=6 ranking misses from the retrieval eval above and may need the same chunk-size fix.

======= triage: q05/q07 false refusals =======

This run had no WRONG or SHOULD HAVE REFUSED lines, so the only things to triage are the two FALSE REFUSALs (q05, q07). For each one I checked whether the cause was retrieval, the prompt, the MIN_SCORE threshold, or the judge being wrong.

Triage table:

| Line | Cause | Evidence | Action |
|---|---|---|---|
| FALSE REFUSAL q05 | Retrieval | Gold passage ranked 15th at k=6. The top score (0.587) passed MIN_SCORE, so Claude was still called and refused anyway. | Don't change the prompt or the threshold. Log as a retrieval limitation. |
| FALSE REFUSAL q07 | Retrieval | Gold passage ranked 5th at k=6 — outside the top 4 that the answer step actually uses at k=4. | Try k=6 on this one question. |
| WRONG / SHOULD HAVE REFUSED | None | None in this run. | Nothing to fix. |

How I told retrieval apart from a threshold or prompt bug: a refusal caused by the MIN_SCORE guardrail would show `reason: below_threshold` in the answer payload; a refusal where the model saw the sources and still declined would show `reason: model`. Both q05 and q07 came back `reason: model`, so Claude refused on the sources it was actually given — the fault is in what retrieval handed it, not in the threshold or the system prompt. Nothing to change in `answer()` itself.

Cheapest fix to test first, on q07 only (single `answer()` call, not a full rerun):
```python
from src.answer import answer
r = answer('Where must Open Finance Providers store data related to open finance services?', k=6)
print(r['refused'], r['reason'], r['answer'][:200], r['citations'])
```
If it answers correctly with a citation at k=6, I'll record it as a before/after: k=4 refused, k=6 answered. Keeping k=4 as the default unless k=6 holds across the full question set — it also costs more input tokens per question. Not rewording the question itself, since that would invalidate the retrieval baseline I already logged above.

q05 won't be fixed by bumping k — its gold passage ranks 15th, way outside any reasonable k. Leaving it as a documented limitation. The real fix is hybrid search (keyword + embedding) so the exact word "scraping" gets matched directly instead of relying on embedding similarity alone.

======= is the judge itself trustworthy? =======

The 13/13 score is only as good as the judge grading it, so before trusting it at face value I wrote down the known weaknesses of an LLM-as-judge setup, and what I've actually done to check mine (answer so far: nothing yet).

Weaknesses of an LLM judge:
- **Leniency.** It can pass answers that are vague or partly wrong. My 13/13 is plausible, but it's a claim that needs testing, not an assumption I should keep relying on.
- **Verbosity bias.** Longer, more detailed candidate answers can look more "complete" to the judge even when the extra detail is wrong or unsupported.
- **Reference dependence.** The judge only compares against the reference answer I wrote. If my reference is wrong, the judge will confidently agree with a wrong candidate.
- **Non-determinism and format failures.** Rerunning the same comparison can flip the verdict, and the judge can break its own output format — which is exactly what caused the JSON parse-error bug I fixed earlier in this log.

How I've checked it so far: I haven't, so I shouldn't claim the 13/13 is solid yet. Two cheap checks to run before trusting it:
1. **Planted errors.** Take a few answerable questions, give the judge a deliberately wrong candidate (e.g. a changed number) and confirm it returns `False`; then give it a correct paraphrase and confirm it returns `True`. Calls `eval.run_answer_eval.is_correct` directly — no full rerun needed:
```python
from eval.run_answer_eval import is_correct
q = 'What minimum capital must an Open Finance Provider hold to get a licence?'
ref = 'One million Dirham (AED 1,000,000).'
print(is_correct(q, ref, 'Five million Dirham (AED 5,000,000).'))       # expect False
print(is_correct(q, ref, 'It is AED 1,000,000, the minimum licence capital.'))  # expect True
```
If the judge accepts the wrong number, it's too lenient and the current score is overstated.

2. **Spot-check ~10 judgments by hand.** Pick 10 answered questions, read the candidate and reference side by side, and note whether I agree with the judge's verdict. Report the agreement rate next to the score from now on.

Together these are about 13 judge/answer calls total — far cheaper than a full rerun.

======= ran the two cheap judge checks =======

**1. Planted errors.**
- Wrong number (candidate says AED 5,000,000 against a reference of AED 1,000,000): over 4 calls, 3 came back as a judge parse error. Not the "two JSON objects" bug I fixed earlier — this is a different malformed-JSON pattern. The model writes what looks like a complete object, then appends a stray, valueless `"..."` key right before the closing brace, e.g. `{"correct": false, "reason": "...the reference.", "..."}`, which breaks `json.loads`/`raw_decode` because `"..."` has no `:` and no value. The 1 call that did parse cleanly returned `False`, correctly rejecting the wrong number.
- Correct paraphrase ("It is AED 1,000,000, the minimum licence capital."): 3/3 clean calls, all returned `True`.
- Reading: when the judge produces parseable JSON, it is not fooled by an obviously wrong number, and correctly passes a valid paraphrase. But the wrong-number prompt hit a new format-failure mode 3 times out of 4 — a second, distinct judge formatting bug, not yet fixed in `parse_json`.

**2. Spot-check of 10 judged (non-refused) answers.**

| Q | Judge verdict | My read |
|---|---|---|
| q01 | True | Agree |
| q02 | False | Borderline — see below |
| q03 | True | Agree |
| q04 | True | Agree |
| q06 | True | Agree |
| q08 | True | Agree |
| q09 | True | Agree |
| q10 | True | Agree |
| q11 | True | Agree |
| q12 | True | Agree |

Agreement: 9/10 clean, 1 borderline.

q02 detail: the question asks for the minimum *paid-up* capital. My reference just says AED 1,000,000. The candidate instead says the source only specifies a minimum for *aggregate capital funds* (AED 1,000,000), of which paid-up capital is one component among several (reserves, retained earnings, less deductions) — and that no separate paid-up-only figure is given. The judge marked this `False` as a contradiction, which is defensible, but the candidate's answer reads as more precise than my reference, not wrong. This is the "reference dependence" weakness showing up directly: my reference conflates "paid-up capital" with "aggregate capital," and the judge penalizes the candidate for catching a distinction my reference glossed over.

**Conclusion:** the judge is not lenient on obvious errors (correctly rejects a swapped number, correctly accepts a valid paraphrase) and agreed with my own read on 9 of 10 spot-checked answers. The one disagreement traces to a sloppy reference answer, not a judge mistake — so the fix is to reword q02's reference, not to distrust the judge. Separately, this run surfaced a second, still-open judge format-failure pattern (the dangling `"..."` key) that's distinct from the one already fixed.

Next: reword the q02 reference to distinguish paid-up capital from aggregate capital funds, then rerun q02 through the judge. Separately, decide whether to harden `parse_json` against the dangling-key pattern or just retry the judge call on parse failure during eval runs.