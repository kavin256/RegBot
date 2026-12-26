def chunk_text(text, size=1000, overlap=150):
    text = ' '.join(text.split()) # normalise whitespace
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = text.rfind('. ', start + size // 2, end) # prefer to end on a sentence
            if cut != -1:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
