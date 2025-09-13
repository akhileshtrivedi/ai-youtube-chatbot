from transformers import pipeline
from .embeddings import search

_summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
_t2t = pipeline("text2text-generation", model="google/flan-t5-small")

def summarize(text: str) -> str:
    chunk = text[:2500] or "No transcript available."
    return _summarizer(chunk, max_length=220, min_length=60, do_sample=False)[0]['summary_text']

def answer(question: str):
    results = search(question, top_k=3)
    context = " ".join([r[2] for r in results]) or "No context."
    out = _t2t(f"question: {question} context: {context}", max_length=220)
    citations = [{"chunk_index": r[1], "doc_id": r[0]} for r in results]
    return out[0]['generated_text'], citations
