"""BM25 关键词检索（内存版，生产可换 ES）"""
import re
import math
from collections import defaultdict
from loguru import logger


class BM25Scorer:
    """BM25 评分器"""

    def __init__(self, k1: float = 1.2, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.documents: dict[str, dict] = {}          # id -> {content, metadata}
        self.term_freqs: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))  # id -> {term: count}
        self.doc_freq: dict[str, int] = defaultdict(int)   # {term: doc count}
        self.avg_dl: float = 0
        self.total_docs: int = 0

    def add(self, doc_id: str, content: str, metadata: dict = None):
        terms = self._tokenize(content)
        self.documents[doc_id] = {"content": content, "metadata": metadata or {}}
        for term in set(terms):
            self.doc_freq[term] += 1
        for term in terms:
            self.term_freqs[doc_id][term] += 1
        self.total_docs += 1

    def finalize(self):
        """批量添加后调用，计算平均文档长度"""
        self.avg_dl = sum(len(self._tokenize(d["content"])) for d in self.documents.values()) / max(self.total_docs, 1)

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        if self.total_docs == 0: return []
        query_terms = self._tokenize(query)
        if not query_terms: return []

        scores = {}
        for doc_id, doc in self.documents.items():
            dl = len(self._tokenize(doc["content"]))
            score = 0.0
            for term in query_terms:
                tf = self.term_freqs[doc_id].get(term, 0)
                if tf == 0: continue
                df = max(self.doc_freq.get(term, 0), 1)
                idf = math.log((self.total_docs - df + 0.5) / (df + 0.5) + 1)
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * dl / max(self.avg_dl, 1))
                score += idf * numerator / max(denominator, 1e-9)
            scores[doc_id] = score

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [
            {"id": doc_id, "score": round(score, 4),
             "metadata": self.documents[doc_id].get("metadata", {})}
            for doc_id, score in ranked[:top_k]
        ]

    def _tokenize(self, text: str) -> list[str]:
        # 简单分词：字母数字 + 中文字符
        tokens = re.findall(r'[一-鿿]+|[a-zA-Z0-9]+', text.lower())
        return [t for t in tokens if len(t) > 1]


class Bm25Service:
    """BM25 检索服务（ES 就绪接口）"""

    def __init__(self):
        self._scorers: dict[str, BM25Scorer] = {}  # collection -> scorer

    def index_collection(self, collection: str, chunks: list[dict]):
        """增量索引：新 chunk 追加到已有 scorer，不覆盖"""
        scorer = self._scorers.get(collection)
        if scorer is None:
            scorer = BM25Scorer()
            self._scorers[collection] = scorer
        for chunk in chunks:
            scorer.add(
                doc_id=chunk["id"],
                content=chunk.get("metadata", {}).get("content", ""),
                metadata=chunk.get("metadata", {}),
            )
        scorer.finalize()
        logger.info(f"BM25 indexed {collection}: {scorer.total_docs} docs (+{len(chunks)} chunks)")

    def search(self, collection: str, query: str, top_k: int = 10) -> list[dict]:
        scorer = self._scorers.get(collection)
        if scorer is None: return []
        return scorer.search(query, top_k)


bm25_service = Bm25Service()
