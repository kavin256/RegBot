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

what broke:

what I decided and why:


