import re
from collections import Counter

_STOP = {"the","and","is","in","to","of","a","that","for","it","on","with","as","this","are","at","be","by","from","you","your","have","has"}

def extract(text: str, top_n: int = 20):
    words = re.findall(r"[a-zA-Z]{4,}", text.lower())
    common = Counter([w for w in words if w not in _STOP]).most_common(top_n)
    return [{"word": w, "count": c} for w, c in common]
