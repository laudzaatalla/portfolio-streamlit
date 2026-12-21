"""Demo tanya-jawab sejarah kemerdekaan: pencarian dokumen tanpa LLM.

Versi ringan dari proyek Chatbot RAG: knowledge base yang sama dipecah per kalimat,
diindeks dengan TF-IDF, lalu kalimat paling relevan ditampilkan beserta sumbernya.
Tidak butuh API key atau model embedding, jadi bisa jalan di Streamlit Community Cloud.
"""
import json
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import DATA_DIR

KB_PATH = DATA_DIR / "sejarah_kb.json"
MIN_SCORE = 0.10      # skor kemiripan minimum kalimat teratas
MIN_COVERAGE = 0.5    # minimal separuh kata kunci pertanyaan harus dikenal knowledge base

STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "dalam", "itu", "ini", "atau",
    "adalah", "apa", "siapa", "kapan", "mengapa", "bagaimana", "berapa", "mana", "tahun", "oleh",
    "sebagai", "juga", "tersebut", "akan", "telah", "sudah", "para", "se", "nya", "kah", "dimaksud",
}


def _sentences(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])(?<![A-Z]\.)\s+(?=[A-Z0-9\"(])", text) if len(s.strip()) > 20]


class SejarahSearch:
    def __init__(self, path=KB_PATH):
        kb = json.loads(path.read_text(encoding="utf-8"))
        self.rows = []
        for doc_id, doc in kb.items():
            sents = _sentences(doc["text"])
            for i, s in enumerate(sents):
                # Konteks: kalimat itu sendiri + judul dokumen agar kata kunci topik ikut terindeks.
                self.rows.append({"doc_id": doc_id, "title": doc["title"], "sentence": s,
                                  "index_text": f"{doc['title']}. {s}"})
        self.docs = kb
        self.vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words=list(STOPWORDS),
                                   token_pattern=r"(?u)\b[\w-]+\b")
        self.matrix = self.vec.fit_transform([r["index_text"] for r in self.rows])

    def search(self, question: str, k: int = 3):
        scores = cosine_similarity(self.vec.transform([question]), self.matrix)[0]
        top = np.argsort(scores)[::-1][:k]
        return [{**self.rows[i], "score": float(scores[i])} for i in top]

    def coverage(self, question: str) -> float:
        """Porsi kata kunci pertanyaan (tanpa stopword) yang muncul di knowledge base."""
        analyze = self.vec.build_analyzer()
        terms = {t for t in analyze(question) if " " not in t}
        if not terms:
            return 0.0
        vocab = self.vec.vocabulary_
        return sum(t in vocab for t in terms) / len(terms)

    def answer(self, question: str, k: int = 3):
        hits = self.search(question, k)
        found = bool(hits) and hits[0]["score"] >= MIN_SCORE and self.coverage(question) >= MIN_COVERAGE
        return {"found": found, "hits": hits if found else []}
