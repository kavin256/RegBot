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


Day 02:

what I learned: 
1. ran the chunk_check.py to test what chunking means ad what it does. you cannot embed an 80 page PDF as one vector. the meaning gets blurred, and the prompt becomes big (expensive). So you split into chunks. 

2. Too big chunks result in vague meanings when embedded.

3. Too small chunk size lose context

4. reason for overlap is that overlap repeats a little text between neighbors so a sentence cut at a boundary still has context

5. ran python -m src.init_db

    (base) kavinranawella@Kavins-MacBook-Pro RegBot % docker exec -it regbot-db psql -U postgres -c '\d chunks'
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

6. ran python -m src.ingest 1000 150

7. docker exec -it regbot-db psql -U postgres -c 'SELECT doc_name, count(*) FROM chunks GROUP BY 1;'

8. There's no any vector index yet. Because we are currently handling smaller sizes. Postgres compares the querry to every single vector. A few thousand vectors is instant. But when it becomes more (millions of vectors), it needs indexing to speed up. It trades a little accuracy for speed.

what broke:

what I decided and why:


Day 03:

what I learned:

1. In pgvector, <=> is cosine distance, so similarity is 1 - distance.

2. ran python -m experiments.retrieve_check. 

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

