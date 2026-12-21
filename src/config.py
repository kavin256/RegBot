import os
from dotenv import load_dotenv
load_dotenv()
OPENAI_API_KEY = os.environ['OPENAI_API_KEY']
ANTHROPIC_API_KEY = os.environ['ANTHROPIC_API_KEY']
DATABASE_URL = os.environ['DATABASE_URL']
EMBED_MODEL = 'text-embedding-3-small' # produces 1536 numbers per text
LLM_MODEL = 'claude-sonnet-5-5'
JUDGE_MODEL = 'claude-haiku-5-5'