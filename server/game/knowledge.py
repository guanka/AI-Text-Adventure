import math
import re
from typing import List, Dict, Optional


class GameKnowledgeBase:
    def __init__(self):
        self._docs: List[Dict] = []  # each doc: {'id','text','meta','tokens','tf','dl'}
        self._df: Dict[str, int] = {}  # term -> document frequency
        self._N: int = 0
        self._avgdl: float = 0.0
        self._k1: float = 1.5
        self._b: float = 0.75
        self._token_cache: Dict[str, List[str]] = {}

    def index_content(self, content_id: str, text: str, meta: Optional[Dict] = None):
        if text is None:
            return
        tokens = self._tokenize(text)
        tf: Dict[str, int] = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        dl = len(tokens)
        seen = set(tokens)
        for t in seen:
            self._df[t] = self._df.get(t, 0) + 1
        doc = {
            "id": content_id,
            "text": text,
            "meta": meta or {},
            "tokens": tokens,
            "tf": tf,
            "dl": dl,
        }
        self._docs.append(doc)
        self._N += 1
        self._avgdl = sum(d["dl"] for d in self._docs) / self._N if self._N > 0 else 0.0

    def index_batch(self, entries: List[Dict]):
        for e in entries:
            content_id = e.get("id") or e.get("content_id") or ""
            text = e.get("text") or ""
            meta = e.get("meta") or {}
            if not content_id:
                continue
            self.index_content(content_id, text, meta)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        if self._N == 0:
            return []
        q_tokens = self._tokenize(query)
        scores: List[Dict] = []
        for doc in self._docs:
            score = 0.0
            for t in q_tokens:
                df = self._df.get(t, 0)
                if df == 0:
                    continue
                N = self._N
                idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)  # Okapi BM25 IDF
                tf = doc["tf"].get(t, 0)
                if tf == 0:
                    continue
                dl = doc["dl"]
                denom = tf + self._k1 * (1.0 - self._b + self._b * dl / self._avgdl if self._avgdl > 0 else 0.0)
                term_score = idf * ((tf * (self._k1 + 1.0)) / (denom if denom != 0 else 1.0))
                score += term_score
            if score > 0.0:
                scores.append({"id": doc["id"], "text": doc["text"], "meta": doc["meta"], "score": score})
        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores[:top_k]

    def _tokenize(self, text: str) -> List[str]:
        if text is None:
            return []
        raw_tokens = re.findall(r'[a-zA-Z0-9]+|[\u4e00-\u9fff]', text)
        tokens: List[str] = []
        for tok in raw_tokens:
            if tok.strip() == "":
                continue
            if re.match(r'^[a-zA-Z0-9]+$', tok):
                tokens.append(tok.lower())
            else:
                tokens.append(tok)
        return tokens


# Singleton accessor
_KNOWLEDGE_BASE: Optional[GameKnowledgeBase] = None


def get_knowledge_base() -> GameKnowledgeBase:
    global _KNOWLEDGE_BASE
    if _KNOWLEDGE_BASE is None:
        try:
            from server.game.knowledge_data import KNOWLEDGE_ENTRIES  # type: ignore
        except Exception:
            KNOWLEDGE_ENTRIES = []
        _KNOWLEDGE_BASE = GameKnowledgeBase()
        if isinstance(KNOWLEDGE_ENTRIES, list):
            _KNOWLEDGE_BASE.index_batch(KNOWLEDGE_ENTRIES)  # type: ignore[arg-type]
    return _KNOWLEDGE_BASE
