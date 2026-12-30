from fastapi import FastAPI
from pydantic import BaseModel
from .answer import answer

app = FastAPI(title='RegBot')

class Ask(BaseModel):
    question: str
    k: int = 4

@app.post('/ask')
def ask(body: Ask):
    return answer(body.question, k=body.k)