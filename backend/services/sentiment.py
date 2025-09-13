from transformers import pipeline

_classifier = pipeline("sentiment-analysis")

def analyze(text: str):
    window = 400
    chunks = [text[i:i+window] for i in range(0, len(text), window)]
    if not chunks:
        return []
    preds = [_classifier(c[:512])[0] for c in chunks]
    return [{"chunk": i, "label": p["label"], "score": float(p["score"])} for i, p in enumerate(preds)]
