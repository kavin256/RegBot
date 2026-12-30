import numpy as np
from openai import OpenAI
from .config import OPENAI_API_KEY, EMBED_MODEL
from .db import get_conn

client = OpenAI(api_key=OPENAI_API_KEY)
def retrieve(question, k=4, tag='c1000_o150'):
    qvec = np.array(client.embeddings.create(model=EMBED_MODEL, input=[question]).data[0].embedding)
    conn = get_conn()
    rows = conn.execute(
        '''
        SELECT id, doc_name, location, content, 1 - (embedding <=> %s) AS score
        FROM chunks
        WHERE config_tag = %s
        ORDER BY embedding <=> %s LIMIT %s
        '''
        ,(qvec, tag, qvec, k)).fetchall()
    conn.close()
    return [{'id': r[0], 'doc': r[1], 'location': r[2], 'content': r[3],'score': float(r[4])} for r in rows]
