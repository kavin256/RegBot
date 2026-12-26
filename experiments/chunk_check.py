from pypdf import PdfReader
from src.chunking import chunk_text

reader = PdfReader('data/raw/psd2.pdf')
page_no = 5                      # pick any page with a full page of text
text = reader.pages[page_no].extract_text() or ''
print('page characters:', len(text))

chunks = chunk_text(text, size=1000, overlap=150)
print('number of chunks:', len(chunks))
for i, c in enumerate(chunks):
    print(f'chunk {i}: {len(c)} chars')

for i in range(min(3, len(chunks))):
    print(f'\n--- chunk {i} ---')
    print(chunks[i])

# Overlap check: does the start of each chunk appear inside the previous one?
for i in range(len(chunks) - 1):
    print(f'overlap {i} -> {i+1}:', chunks[i + 1][:40] in chunks[i])