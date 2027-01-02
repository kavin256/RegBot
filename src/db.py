# first you have to run this to run the db
# docker run -d --name regbot-db -e POSTGRES_PASSWORD=postgres -p 5432:5432 pgvector/pgvector:pg17
# and then run;
# python -m src.init_db
# and then
# python -m src.ingest 1000 150

import psycopg
from pgvector.psycopg import register_vector
from .config import DATABASE_URL
def get_conn():
    conn = psycopg.connect(DATABASE_URL, autocommit=True)
    register_vector(conn) # lets us pass numpy arrays as vectors
    return conn