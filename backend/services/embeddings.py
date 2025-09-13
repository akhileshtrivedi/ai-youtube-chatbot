from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# In-memory FAISS index for demo
_model = SentenceTransformer('all-MiniLM-L6-v2')
_dim = 384
_index = faiss.IndexFlatL2(_dim)
_store = []  # list of tuples: (doc_id, chunk_idx, text)

def _chunk(text: str, n: int = 500):
    return [text[i:i+n] for i in range(0, len(text), n)]

def embed_and_store(text: str, doc_id: str):
    chunks = _chunk(text, 700)
    if not chunks:
        return [], {"doc_id": doc_id, "count": 0}
    emb = _model.encode(chunks, convert_to_numpy=True).astype('float32')
    _index.add(emb)
    _store.extend([(doc_id, i, chunk) for i, chunk in enumerate(chunks)])
    return chunks, {"doc_id": doc_id, "count": len(chunks)}

def search(query: str, top_k: int = 3):
    if _index.ntotal == 0:
        return []
    q = _model.encode([query], convert_to_numpy=True).astype('float32')
    D, I = _index.search(q, min(top_k, _index.ntotal))
    return [_store[i] for i in I[0] if i >= 0]
