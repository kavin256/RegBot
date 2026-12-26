import sys, pathlib
import numpy as np
from openai import OpenAI
from pypdf import PdfReader
from .config import OPENAI_API_KEY, EMBED_MODEL
from .db import get_conn
from .chunking import chunk_text

client = OpenAI(api_key=OPENAI_API_KEY)

def embed(texts):
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]

def load_pages(path):
    reader = PdfReader(str(path))
    return [(i + 1, page.extract_text() or '') for i, page in enumerate(reader.pages)]
 
def ingest(size, overlap):
    tag = 'c{}_o{}'.format(size, overlap) #labels every row with the chunking settings, such as c1000_o150. That lets several chunk sizes live in the same table
    conn = get_conn()
    conn.execute('DELETE FROM chunks WHERE config_tag = %s', (tag,)) #Clear old rows for this tag
    for path in sorted(pathlib.Path('data/raw').glob('*.pdf')):
        rows, idx = [], 0
        for page_no, text in load_pages(path):
            for piece in chunk_text(text, size, overlap):
                if len(piece) >= 50: #chunk shorter than 50 characters is skipped, since it's usually a header or page number
                    rows.append((path.stem, 'p.{}'.format(page_no), idx, piece, tag))
                    idx += 1
        for i in range(0, len(rows), 64): #Batching means fewer API calls
            batch = rows[i:i + 64]
            vectors = embed([r[3] for r in batch])
            with conn.cursor() as cur:
                cur.executemany(
                    'INSERT INTO chunks (doc_name, location, chunk_index, content, config_tag, embedding) ' \
                    'VALUES (%s, %s, %s, %s, %s, %s)',
                    [r + (np.array(v),) for r, v in zip(batch, vectors)])
        print(path.name, len(rows), 'chunks')
    print('done', tag)

if __name__ == '__main__':
    ingest(int(sys.argv[1]), int(sys.argv[2]))