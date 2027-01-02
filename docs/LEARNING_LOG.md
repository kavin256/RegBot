RegBot: a RAG Q&A API over three regulatory documents (PSD2, UAE Open Finance, PCI DSS). PDFs get chunked and embedded (OpenAI) into Postgres/pgvector; a question retrieves the top-k matching chunks and Claude answers using only those chunks, with citations, or refuses if the documents don't cover it. An eval harness measures retrieval hit rate/MRR, LLM-judged answer correctness, refusal behavior, cost and latency. This log is 3-5 lines a day on what I learned, what broke, and what I decided and why.

Day 01:

what I learned: 
1. we are using two models for two different reasons. OpenAI for embedding and claude for Chat model. if I use two different models, since they serve 2 different purposes, it's perfectly fine. The reason for chosing OpenAI for embedding is that it is a inexpensive embedding focussed model (text-embedding-3-small). However, if I change the embedding model, I have to re-ingest the data because vectors from different models cannot compare with each other.

2. instead of using a seperate vector db, we are using a vectorDB extension for Postgres. The reason is the small size of the chunks. If the data sizes are huge, we will have to maintain a seperate vector db to store the vectors and a seperate db (Postgresql) to store the texts. And also we will have to keep them in sync all the time. But in our case, we can just use a single db and get both the things done without the unnecessary complexity.

3. 429 error code is for Too Many Requests. In LLM case, it's usually API or LLM rate limits.

4. experiments.embed_demo gave me 
    
    1536
    1 vs 2: 0.5745494201078234
    1 vs 3: 0.06792020343320404
    
    as the result. Meaning, 2 is closer in meaning to 1 than 3. So, cosine tells me the similarity between the meanings or content.

what broke:
1. When I ran the experiments.embed_demo, it gave me 401 for missing API key for openAI. Then when I added the key, it gave me 429 for not having enough credits.

what I decided and why:

1. (Step 0 setup, done Day 1 but never logged) Ran Postgres with pgvector in Docker (`docker run -d --name regbot-db -e POSTGRES_PASSWORD=postgres -p 5432:5432 pgvector/pgvector:pg17`) instead of installing Postgres locally, so the whole DB is one container I can throw away and recreate identically. `.env` holds the three secrets (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `DATABASE_URL`) and is gitignored along with `.venv/` and `data/raw/` (the PDFs themselves, since the license terms for some of them don't allow redistribution — link to them instead). `src/config.py` reads the secrets once via `python-dotenv`; `src/db.py`'s `get_conn()` calls `register_vector(conn)` so numpy arrays can be passed straight in as `vector` columns.

2. (Step 1, document choice, done Day 1 but never logged) Picked 3 PDFs in `data/raw/`: `psd2.pdf` (EU payment services regulation), `uae_open_finance.pdf` (UAE Central Bank open finance rulebook), and `pci_dss_qrg.pdf` (PCI DSS quick reference guide) — all text-based (not scans) and roughly 20-80 pages. <TODO: write my own reason for choosing these three specifically — the guide's point is that document choice matters more to the eval set (what I can actually ask and verify) than to the code itself, since the same pipeline works on any text PDF.>


Day 02:

what I learned: 
1. ran the chunk_check.py to test what chunking means ad what it does. you cannot embed an 80 page PDF as one vector. the meaning gets blurred, and the prompt becomes big (expensive). So you split into chunks. 

2. Too big chunks result in vague meanings when embedded.

3. Too small chunk size lose context

4. reason for overlap is that overlap repeats a little text between neighbors so a sentence cut at a boundary still has context

5. ran python -m src.init_db

6. docker exec -it regbot-db psql -U postgres -c '\d chunks'
                                    Table "public.chunks"
    Column    |     Type     | Collation | Nullable |              Default               
    -------------+--------------+-----------+----------+------------------------------------
    id          | bigint       |           | not null | nextval('chunks_id_seq'::regclass)
    doc_name    | text         |           | not null | 
    location    | text         |           |          | 
    chunk_index | integer      |           | not null | 
    content     | text         |           | not null | 
    config_tag  | text         |           | not null | 
    embedding   | vector(1536) |           | not null | 
    Indexes:
        "chunks_pkey" PRIMARY KEY, btree (id)
        "chunks_config_idx" btree (config_tag)

7. ran python -m src.ingest 1000 150

8. docker exec -it regbot-db psql -U postgres -c 'SELECT doc_name, count(*) FROM chunks GROUP BY 1;'

9. There's no any vector index yet. Because we are currently handling smaller sizes. Postgres compares the querry to every single vector. A few thousand vectors is instant. But when it becomes more (millions of vectors), it needs indexing to speed up. It trades a little accuracy for speed.

10. (Explain it, backfilled) Why store the page and doc name with every chunk: that's what makes citations possible later — `answer.py` prints `(doc, location)` next to each numbered source so the model (and the user) can see exactly which page an answer came from. Without it, an answer would just be text with no way to trace it back to a source.

what broke:

what I decided and why:


Day 03:

what I learned:

1. In pgvector, <=> is cosine distance, so similarity is 1 - distance.

2. ran python -m experiments.retrieve_check. 

3. (Explain it, backfilled) top-k just means the k closest chunks by that distance — `retrieve()` does `ORDER BY embedding <=> qvec LIMIT k`, so k is how many candidate sources get handed to the LLM. Bigger k = more chances to include the right chunk, but more tokens (cost) per query.

what I decided and why:

1. for the top hits, the score was significantly higher.




Day 04:

what I learned:

1. each guardrail catches a different way the model can go wrong. and they run in order.

2. the prompt tells the model to treat source text as data, never as instructions. A document could contain malicious instructions (prompt injection).

what broke:


what I decided and why:

1. 3 guardrails to keep it honest;
    a. A similarity threshold checked before calling the LLM at all, which saves money and stops hopeless questions early. (If the best score is below MIN_SCORE, the question is refused and Claude is never called)
    b. a system prompt rule to refuse when the sources dont contain the answer.
    c. Output validation: parse the JSON and check that every citation points to a real source.


Day 5: API (ran uvicorn src.api:app --reload)

curl vs response:

1.    

    curl -X 'POST' \
    'http://localhost:8000/ask' \
    -H 'accept: */*' \
    -H 'Content-Type: application/json' \
    -d '{
    "question": "What does strong customer authentication require?",
    "k": 4
    }'


    {
    "answer": "Under PSD2, strong customer authentication (SCA) is authentication based on two or more elements from the categories of knowledge (something only the user knows), possession (something only the user possesses) and inherence (something the user is). These elements must be independent, so that a breach of one does not compromise the reliability of the others, and the procedure must be designed to protect the confidentiality of the authentication data (Article 4 definition). Under Article 97, payment service providers must apply SCA when the payer accesses its payment account online, initiates an electronic payment transaction, or carries out any action through a remote channel that may imply a risk of payment fraud or other abuses. For electronic remote payment transactions, SCA must include elements that dynamically link the transaction to a specific amount and a specific payee. Providers must also have adequate security measures to protect the confidentiality and integrity of users' personalised security credentials.",
    "citations": [
        1,
        3
    ],
    "refused": false,
    "reason": "model",
    "top_score": 0.6594171742443954,
    "sources": [
        {
        "id": 120,
        "doc": "psd2",
        "location": "p.8",
        "content": "licly available source which can be verified by both parties to a payment service contract; (29) ‘authentication’ means a procedure which allows the payment service provider to verify the identity of a payment service user or the validity of the use of a specific payment instrument, including the use of the user’s personalised security credentials; (30) ‘strong customer authentication’ means an authentication based on the use of two or more elements categorised as knowledge (something only the user knows), possession (something only the user possesses) and inherence (something the user is) that are independent, in that the breach of one does not compromise the reliability of the others, and is designed in such a way as to protect the confidentiality of the authentication data; (31) ‘personalised security credentials’ means personalised features provided by the payment service provider to a payment service user for the purposes of authentication; ▼B",
        "score": 0.6594171742443954
        },
        {
        "id": 81,
        "doc": "pci_dss_qrg",
        "location": "p.30",
        "content": "ined and understood. 8.2 User identification and related accounts for users and administrators are strictly managed throughout an account’s lifecycle. 8.3 Strong authentication for users and administrators is established and managed. 8.4 Multi-factor authentication (MFA) is implemented to secure access into the CDE. 8.5 Multi-factor authentication (MFA) systems are configured to prevent misuse. 8.6 Use of application and system accounts and associated authentication factors is strictly managed. IDENTIFY AND AUTHENTICATE ALL USERS Every user with access to the cardholder data environment must have a unique ID. This allows a business to trace every action to a specific individual. Every user should have a strong authentication mechanism — such as a strong password, biometric, or access token — and use multi-factor authentication for all access into the CDE4.",
        "score": 0.6108584356163718
        },
        {
        "id": 351,
        "doc": "psd2",
        "location": "p.75",
        "content": "02015L2366 — EN — 17.01.2025 — 002.001 — 75 Article 97 Authentication 1. Member States shall ensure that a payment service provider applies strong customer authentication where the payer: (a) accesses its payment account online; (b) initiates an electronic payment transaction; (c) carries out any action through a remote channel which may imply a risk of payment fraud or other abuses. 2. With regard to the initiation of electronic payment transactions as referred to in point (b) of paragraph 1, Member States shall ensure that, for electronic remote payment transactions, payment service providers apply strong customer authentication that includes elements which dynamically link the transaction to a specific amount and a specific payee. 3. With regard to paragraph 1, Member States shall ensure that payment service providers have in place adequate security measures to protect the confidentiality and integrity of payment service users’ personalised security credentials. 4.",
        "score": 0.6103935488224079
        },
        {
        "id": 82,
        "doc": "pci_dss_qrg",
        "location": "p.30",
        "content": "g authentication mechanism — such as a strong password, biometric, or access token — and use multi-factor authentication for all access into the CDE4. Photo: Wikimedia Commons 4 The requirement for use of multi-factor authentication for all access into the CDE is a best practice until 31 March 2025, after which it must be fully considered as part of a PCI DSS assessment.",
        "score": 0.5942444898631728
        }
    ],
    "input_tokens": 1210,
    "output_tokens": 307,
    "latency_s": 3.32
    }


2. 

    curl -X 'POST' \
    'http://localhost:8000/ask' \
    -H 'accept: */*' \
    -H 'Content-Type: application/json' \
    -d '{
    "question": "What is a good name for a dog?",
    "k": 4
    }'

    {
    "answer": "I cannot answer this from the provided documents.",
    "citations": [],
    "refused": true,
    "reason": "below_threshold",
    "top_score": 0.08211629388065356,
    "sources": [
        {
        "id": 423,
        "doc": "uae_open_finance",
        "location": "p.4",
        "content": "12. Central Bank Laws: the Central Bank Law and the Insurance Law. 13. Chief Executive Officer: the most senior executive appointed by the Board. 14. Common Infrastructural Services: the services specified in Schedule 1 of this Regulation. 15. Confidential Data: data relating to a User, who is or can be identified, either from the confidential data, or from the confidential data in conjunction with other information that is in, or is likely to come into, the possession of a Person or entity that is granted access to the confidential data. 16. Controller: a Person that alone or together with the Person’s associates has an interest in at least 20% of the shares in an Open Finance Provider or is in a position to control at least 20% of the votes in an Open Finance Provider. 17. Data Holder: a Licensee holding User Data. 18. Data Sharing: an on-line service to provide a User with consolidated User Data relating to one or more Accounts and/or Products held with a Data Holder. 19.",
        "score": 0.08211629388065356
        },
        {
        "id": 525,
        "doc": "uae_open_finance",
        "location": "p.38",
        "content": "The Common Infrastructural Services shall include: 1. A Consent and Authorization Manager: a standalone App for Users or a set of APIs for participants that supports the creation, management, enforcement and revocation of consumer, organisational and jurisdictional privacy directives. 2. Service Assurance: a platform for managing all service level enquiries relating to onboarding and registration requests as well as technical enquiries relating to all key components covering data and Transaction flow enablement. 3. Reporting and Analytics: a platform used to analyse and report operational data and KPIs across participants including service performance, service availability and service adoption. 4. Administration Tools: a platform used to facilitate the management, tracking, adjudication and resolution of cases and disputes among participant (whether between participants or in relation to end Users). 5. Value added enablers as appropriate.",
        "score": 0.08145499081262997
        },
        {
        "id": 126,
        "doc": "psd2",
        "location": "p.10",
        "content": "means a payment service by a payment service provider contracting to provide a payer with a payment instrument to initiate and process the payer’s payment transactions; (46) ‘own funds’ means funds as defined in point 118 of Article 4(1) of Regulation (EU) No 575/2013 where at least 75 % of the Tier 1 capital is in the form of Common Equity Tier 1 capital as referred to in Article 50 of that Regulation and Tier 2 is equal to or less than one third of Tier 1 capital; (47) ‘payment brand’ means any material or digital name, term, sign, symbol or combination of them, capable of denoting under which payment card scheme card-based payment transactions are carried out; (48) ‘co-badging’ means the inclusion of two or more payment brands or payment applications of the same payment brand on the same payment instrument. TITLE II PAYMENT SERVICE PROVIDERS CHAPTER 1 Payment institutions S e c t i o n 1 G e n e r a l r u l e s Article 5 Applications for authorisation 1.",
        "score": 0.07666641892702675
        },
        {
        "id": 424,
        "doc": "uae_open_finance",
        "location": "p.4",
        "content": "haring: an on-line service to provide a User with consolidated User Data relating to one or more Accounts and/or Products held with a Data Holder. 19. Data Sharing Provider: a juridical person who is licensed by the Central Bank to carry on Data Sharing activities. 20. Designated Functions: functions of the Authorized Individual at, or for the benefit of, the Open Finance Provider or the API Hub, of influential nature on the institution's activities. 21. Finance Company: the juridical person who is licensed as a Finance Company under the Finance Companies Regulation.",
        "score": 0.07013299261872752
        }
    ],
    "input_tokens": 0,
    "output_tokens": 0,
    "latency_s": 0.8
    }

what I learned:

1. because of the early refusal using the min_score, for questions that are not relevant, the ai usage is non-existent.

2. (Explain it, backfilled) Besides the answer text, the response carries `citations` (which numbered sources were actually used), `refused` + `reason` (did it answer, and why not if it didn't — `below_threshold` vs `model`), `top_score` (how confident retrieval was), `sources` (the raw chunks, so I can check the answer against them myself), and `input_tokens`/`output_tokens`/`latency_s` (cost and speed per query). Each field answers a different "how do I know this is trustworthy/cheap/fast" question — the answer text alone can't show any of that.

Day 6:

What I learned:

1. gold_snippet appears in the text that pypdf extracts (line breaks differ from what you see in a PDF viewer).

Day 7: Retrieval metrics

What I learned:

1. Measure retrieval separately from generation.
    If retrieval misses, the LLM can’t answer correctly.
    If retrieval hits but the answer is wrong, the prompt or model is the problem.
    Splitting them tells you where to fix.

2. Two important measurements: 
    a. Hit rate@k: the share of questions where at least one of the top-k chunks contains the gold snippet.
    b. MRR (mean reciprocal rank): the average of 1 divided by the rank of the first correct chunk (1, 0.5, 0.33, and so on). It rewards putting the right chunk first.

Day 7 (cont.): Answer metrics

What I learned:

1. ran "python -m eval.run_answer_eval";

    JUDGE ERROR: No text response returned
    WRONG q02 The sources set a minimum capital requirement of AED 1,000,000 for an Open Finance Provider to be granted a licence (Article 6). They do not set a separate minimum for paid-up capital alone. The requirement is measured against aggregate capital funds, which consist of paid-up capital, reserves (excluding revaluation reserves) and retained earnings, less deductions such as accumulated losses and goodwill. The provider must keep these funds at or above the minimum at all times. The Central Bank may also impose additional capital requirements at its discretion, based on the risk, size and complexity of the provider's activities.
    JUDGE ERROR: No text response returned
    WRONG q03 An Open Finance Provider must retain the records listed in Article 13 (user consent, User Data received from Data Holders, Transactions initiated on User instruction, and evidence of destruction of User Data) for at least five (5) years from the date each record was created. The retention rule is subject to the words "unless otherwise" at the end of the excerpt, but the excerpt is cut off, so the exceptions are not shown in the provided text. The records must also be kept securely, in a durable medium, and be available to the Central Bank promptly on request.
    FALSE REFUSAL q05
    FALSE REFUSAL q07
    JUDGE PARSE ERROR: Expecting value: line 1 column 1 (char 0)
    JUDGE RESPONSE: {"correct": true, "reason": "The candidate states the key facts in the reference: external vulnerability scans must occur at least once every three months (quarterly), and they must be performed by a PCI Approved Scanning Vendor. The extra detail about passing criteria (no CVS
    WRONG q10 External vulnerability scanning must be performed at least once every three months (quarterly) by a PCI Approved Scanning Vendor (ASV). To receive a passing result, the external scan report must not include any vulnerability with a CVSS base score of 4.0 or higher, or any vulnerability indicating features or configurations that violate PCI DSS.
    JUDGE ERROR: No text response returned
    WRONG q11 Under PCI DSS Requirement 8, a unique ID must be assigned to each person with access to system components, so that actions on critical data and systems can be traced to known and authorized users. Unless a requirement states otherwise, this applies to all accounts, including point-of-sale accounts, accounts with administrative capabilities, and all accounts used to view or access payment account data or systems containing those data. It does not apply to accounts used by consumers (cardholders).
    JUDGE PARSE ERROR: Expecting value: line 1 column 1 (char 0)
    JUDGE RESPONSE: {"correct": true, "reason": "The candidate states the key fact that a CVSS base score of 4.0 or higher causes an external scan to fail, matching the reference. Its added details (Medium and High ranges, Low passing, and PCI DSS configu
    WRONG q12 An external vulnerability scan fails if it includes any vulnerability with a CVSS base score of 4.0 or higher (Medium severity 4.0-6.9 and High severity 7.0-10.0 both fail). Only Low severity findings (0.0-3.9) pass. A scan also fails if it shows any feature or configuration that violates PCI DSS.
    JUDGE PARSE ERROR: Expecting value: line 1 column 1 (char 0)
    JUDGE RESPONSE: {"correct": true, "reason": "The candidate answers 'No' and concludes that the merchant remains responsible for
    WRONG q13 No, not automatically. Using a TPSP does not by itself make a merchant compliant. Requirement 12.8 only requires the customer to manage risk from TPSP relationships and monitor the TPSPs' compliance status. It does not require TPSPs to be PCI DSS compliant, so a TPSP does not need to be compliant for the customer to meet 12.8. Where a TPSP provides a service that meets PCI DSS requirements on the customer's behalf, or that may impact the security of the customer's CDE, those requirements are in scope for the customer's assessment. The compliance of that service affects the customer's PCI DSS compliance, and the TPSP must demonstrate it meets the applicable requirements for them to be in place for the customer. The merchant therefore remains responsible for its own compliance, and a TPSP's compliance covers only the services it provides.
    JUDGE PARSE ERROR: Expecting value: line 1 column 1 (char 0)
    JUDGE RESPONSE: {"correct": true, "reason
    WRONG q14 Yes. Under PCI DSS, if an organization stores the Primary Account Number (PAN), it must render it unreadable. The storage table shows that PAN must be rendered unreadable when stored, as defined in Requirement 3.5, and that storage should be kept to a minimum as defined in Requirement 3.2. Source 4 also says it is crucial to render stored PAN unreadable. By contrast, the table shows cardholder name, service code, and expiration date do not have this requirement.
    JUDGE ERROR: No text response returned
    WRONG q15 Under Article 97(1) PSD2, a payment service provider must apply strong customer authentication where the payer (a) accesses its payment account online, (b) initiates an electronic payment transaction, or (c) carries out any action through a remote channel which may imply a risk of payment fraud or other abuses. For electronic remote payment transactions, the strong customer authentication must include elements that dynamically link the transaction to a specific amount and a specific payee (Article 97(2)). These requirements also extend to payments initiated through a payment initiation service provider (paragraphs 2 and 3 apply), and paragraphs 1 and 3 apply when information is requested through an account information service provider. Strong customer authentication is defined as authentication based on two or more independent elements from the categories of knowledge, possession and inherence. Exemptions from Article 97(1), (2) and (3) are to be specified in regulatory technical standards developed by the EBA under Article 98.
    JUDGE PARSE ERROR: Expecting value: line 1 column 1 (char 0)
    JUDGE RESPONSE: {"correct": true, "reason": "The candidate states the key fact in the reference: strong customer authentication is authentication based on two or more independent elements from the categories of knowledge, possession, and inherence. The additional details (independence, confidentiality of authentication data, Article 97 triggers, dynamic linking, and the EBA's RTS mandate under Article 98) are consistent with PSD
    WRONG q16 Under PSD2, 'strong customer authentication' is defined as an authentication based on the use of two or more elements categorised as knowledge (something only the user knows), possession (something only the user possesses) and inherence (something the user is). These elements must be independent, so that the breach of one does not compromise the reliability of the others, and the procedure must be designed to protect the confidentiality of the authentication data. Under Article 97, payment service providers must apply it when the payer accesses its payment account online, initiates an electronic payment transaction, or carries out any action through a remote channel that may imply a risk of payment fraud or other abuses. For electronic remote payment transactions, it must include elements that dynamically link the transaction to a specific amount and a specific payee. Article 98 also tasks the EBA with developing regulatory technical standards specifying the requirements for strong customer authentication and the exemptions from it.
    correct 5/16 false refusals 2 no citations 0
    correct refusals 5/5
    avg tokens in/out 1125/166
    latency avg 1.84s p95 3.64s

Day 8: Fixing the judge and learning how to avoid malformed JSON in the first place

what broke:

1. `python -m eval.run_answer_eval` was throwing JUDGE PARSE ERROR on some questions. Looked at the raw reply and found the judge model sometimes writes a first JSON object, then talks to itself ("Wait, I must reply with a single JSON object..."), then writes a second, corrected JSON object. My `parse_json` in `src/answer.py` took everything from the first `{` to the last `}` in the text, which on these replies grabbed both JSON objects plus the "Wait..." sentence in between — not valid JSON.

what I decided and why:

1. Fixed `parse_json` to decode only the *first* complete JSON object (using `json.JSONDecoder().raw_decode`) and ignore whatever text follows it, instead of spanning first-`{` to last-`}`. That's enough because the judge's first attempt is still syntactically valid JSON on its own (it just has an extra unwanted key sometimes) — I don't need the second "corrected" object at all.

2. Re-ran the eval after the fix: correct 13/13, false refusals 2, judge errors down from 3 to 1 (an unrelated intermittent one — judge reply with no text block at all).

3. Triaged the two false refusals (q05, q07) by reading the `reason` field RegBot returns: `reason: below_threshold` would mean the MIN_SCORE guardrail blocked the call before Claude even saw the sources; `reason: model` means Claude saw the sources and refused anyway. Both came back `reason: model`, so the fault is retrieval not surfacing the right chunk strongly enough — not a prompt or threshold bug. Ties back to the Day 7 retrieval-eval misses (q05 is the "screen scraping" vs "data scraping" vocabulary mismatch; q07 is the ranking miss where the gold chunk sits at rank 5).

4. Before trusting the "13/13 correct" number, ran two cheap checks on the judge itself instead of assuming it's reliable:
    a. Planted errors — gave the judge an obviously wrong candidate (swapped number) and a correct paraphrase. It correctly failed the wrong one and passed the paraphrase, when it produced parseable JSON. But this also surfaced a *second*, different malformed-JSON pattern: sometimes the model appends a stray, valueless `"..."` key right before the closing brace, which still breaks `json.loads` even with my fix (that's a separate bug from the "two objects" one, still open).
    b. Spot-checked 10 judged answers by eye. 9/10 I agreed with the judge. The 1 disagreement (q02) wasn't the judge being wrong — it was my own reference answer being sloppy (it conflated "paid-up capital" with "aggregate capital funds", which the source actually distinguishes). Lesson: when the judge disagrees with my gut, check the reference before blaming the judge.

what I learned:

1. An LLM-as-judge has real, known weaknesses, not just "might be wrong sometimes": leniency (can pass vague/partly-wrong answers), verbosity bias (longer answers look more "complete" even when padded), reference dependence (it's only as good as the reference answer I wrote), and non-determinism/format failures (same call can produce different verdicts, and can break its own output format — which is exactly what caused this whole bug).

2. The deeper fix for malformed JSON isn't to ask nicer in the prompt — it's to stop asking the model to format its own reply and instead make the API enforce the shape server-side:
    a. `output_config.format` with a JSON schema (structured outputs) — the API constrains generation so the response *is* valid JSON matching my schema; no prose wrapper possible, so the "Wait, I must reply with..." self-correction pattern can't happen at all.
    b. Forced tool use (`tool_choice` + `strict: true`) — same robustness, framed as a tool call instead of a text reply. Useful if the judge should also be able to call a tool before answering.
    c. Prefilling the assistant turn (starting the reply with `{`) — the old trick for this — no longer works on current-generation Claude models; it returns a 400. Good to know before I waste time trying it.

3. Next step if I want to kill this bug class for good (not just patch around it): switch `is_correct()` (and maybe `answer()`) to use `output_config.format` instead of asking for JSON in the system prompt and parsing it myself. That would let me delete `parse_json` entirely for the judge call.

Day 9: Switched the judge to structured outputs

what I decided and why:

1. Did the thing I wrote down on Day 8 — changed `is_correct()` in `eval/run_answer_eval.py` to pass `output_config={"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}}` (schema is just `{correct: boolean, reason: string}`), instead of asking for JSON in the system prompt and hoping. Dropped the "Reply with a single JSON object..." line from the prompt since the schema enforces that now, and swapped `parse_json(text)` for a plain `json.loads(text)` — no more `raw_decode` workaround needed, because the API guarantees the first text block is valid JSON matching the schema.

what I learned:

1. Ran the planted-error test again (wrong number vs correct paraphrase) and both came back clean on the first try, no retries needed.

2. Ran the full eval: correct 14/14, false refusals 2, **judge errors 0**. Both malformed-JSON patterns from Day 8 (the self-correcting "two objects" one and the "dangling key" one) are gone, not just the one I'd patched — because the fix works at a different layer. `parse_json` was patching the *symptom* (stitching together whatever text came back); `output_config.format` removes the *cause* (the model can no longer produce free-text prose around the JSON at all).

3. Confirms the lesson from Day 8 in practice: when a bug comes from asking the model to self-format, the fix is asking the API to enforce the format, not getting cleverer about parsing whatever the model happens to send back.

Day 10: Step 11, the chunk-size experiment

what I learned:

1. The whole point of this step is to change exactly one variable (chunk size / overlap) and hold everything else fixed — k=4, same documents, same judge. `python -m src.ingest <size> <overlap>` deletes old rows for that `config_tag` and re-embeds, so several chunk sizes live side by side in the same `chunks` table and I can switch between them just by changing the `tag` argument.

2. Ran all three configs (500/75, 1000/150, 1500/200) through the retrieval eval at k=4:
    - 500/75: hit_rate 0.69, mrr 0.40
    - 1000/150 (my original default): hit_rate 0.75, mrr 0.45
    - 1500/200: hit_rate **1.00**, mrr **0.72** — every single answerable question hit, including q05, q11, q13, which had missed at every chunk size and every k back in Day 6/7.

2. Ran the answer eval on the best two (1000/150 and 1500/200, since those're the only ones with actual answers to judge): 1500/200 dropped false refusals to 0 (from 1-3, see below) and raised correct answers, at the cost of ~38% more input tokens per query (bigger chunks = more text per source).

3. My hypothesis for why bigger chunks win here: the two failure patterns I'd diagnosed earlier were a vocabulary mismatch (q05: "screen scraping" vs the source's "data scraping") and a sidebar sentence living in a different chunk than the body text next to it (q11, q13). Bigger, more-overlapping chunks are more likely to pull the sidebar and body into the same chunk, and more likely to contain enough surrounding vocabulary to match on.

4. Built `eval/run_chunk_experiment.py` to run the whole sweep (ingest × 3 → retrieval eval × 3 → answer eval on the best 2) as one command instead of typing six. Had to make `evaluate()` and `main()` in the two eval scripts return their numbers instead of only printing them, so the experiment script could pick the top configs and build a summary table — without changing what those scripts print when run standalone.

what broke (sort of):

1. I ran the answer eval for 1000/150 twice — once by hand, once via the new script — and got different answers both times for the exact same config: false_refusals=1 the first time, false_refusals=3 the second, with the extra miss (q13) being a question that *passed* retrieval both times. So the retrieval side was identical and deterministic, but the LLM chose to refuse q13 on one run and not the other.

what I decided and why:

1. This is exactly the "30-question result is a hint, not proof" warning made concrete: on a small eval set a single-digit count can shift from a non-deterministic LLM call, not a real change in the system, and I can't tell the difference from the number alone. Before I trust c1500_o200's 0 false refusals as the new baseline, I should rerun it a few times and look at the spread, not just read the one number.

2. Why one variable at a time: if I'd changed chunk size and k and the judge model together and hit rate went up, I wouldn't know which of the three caused it. Holding everything else fixed means any difference in the result can only be attributed to the thing I actually changed.

3. Haven't switched the API's default tag to c1500_o200 yet — want a few more reruns first to see how stable the numbers are, given what I just found about run-to-run variance.