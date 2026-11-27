import json
import re
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi     #keyword search

from gemini import embed

RRF_K = 60
#find the document parts that best match the question
#match by meaning and keywords -> semantic_scores, keyword_scores


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())    #splits the text into words, all lowercase


# Save all parts - index.json
class DocumentIndex:
    def __init__(self, path: Path):      #save everything to a file
        self.path = path
        self.chunks = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        self.rebuild()

    def rebuild(self):     #search preparation
        if self.chunks:
            self.vectors = np.array([c["embedding"] for c in self.chunks])
            self.bm25 = BM25Okapi([tokenize(c["text"]) for c in self.chunks])

    def add(self, document: str, chunks: list[dict]):
        if chunks:
            vectors = embed([c["text"] for c in chunks], "RETRIEVAL_DOCUMENT")
            for chunk, vector in zip(chunks, vectors):
                chunk["embedding"] = vector.tolist()
        self.chunks = [c for c in self.chunks if c["document"] != document] + chunks
        self.path.write_text(json.dumps(self.chunks), encoding="utf-8")
        self.rebuild()

    def documents(self) -> list[str]:
        return sorted({c["document"] for c in self.chunks})

    def search(self, question: str, top_k: int = 8) -> list[dict]:     #find the 8 most relevant text parts
        if not self.chunks:
            return []
        semantic_scores = self.vectors @ embed([question], "RETRIEVAL_QUERY")[0]       #get a similarity score for each part
        keyword_scores = self.bm25.get_scores(tokenize(question))     

        scores = np.zeros(len(self.chunks))     #start with 0
        for ranking in (semantic_scores, keyword_scores):
            for rank, i in enumerate(np.argsort(-ranking)):
                scores[i] += 1 / (RRF_K + rank + 1)

        best = np.argsort(-scores)[:top_k]
        return [{k: v for k, v in self.chunks[i].items() if k != "embedding"} for i in best]