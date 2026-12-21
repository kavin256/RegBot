import numpy as np
from openai import OpenAI
from src.config import OPENAI_API_KEY, EMBED_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)

texts = [
    'A bank must let customers share account data with licensed third parties.',
    'Payment institutions need consent before accessing a customer account.',
    'The recipe calls for two cups of flour.',
]

vecs = [np.array(d.embedding) for d in client.embeddings.create(model=EMBED_MODEL, input=texts).data]

def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

print(len(vecs[0]))
print('1 vs 2:', cos(vecs[0], vecs[1]))
print('1 vs 3:', cos(vecs[0], vecs[2]))
