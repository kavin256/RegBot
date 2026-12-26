import psycopg
from .config import DATABASE_URL
SCHEMA = '''
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS chunks (
    id BIGSERIAL PRIMARY KEY,
    doc_name TEXT NOT NULL,
    location TEXT,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    config_tag TEXT NOT NULL,
    embedding vector(1536) NOT NULL
);
CREATE INDEX IF NOT EXISTS chunks_config_idx ON chunks (config_tag);
'''
with psycopg.connect(DATABASE_URL, autocommit=True) as conn:
    conn.execute(SCHEMA)