"""递归语义切片器"""
import re
from app.core.config import settings


class ChunkSplitter:
    SEPARATORS = [
        r"\n\n", r"\n", r"。", r"\.\s", r"；", r"！", r"？", r"，", r"\s",
    ]

    def __init__(self, chunk_size: int = settings.CHUNK_SIZE, chunk_overlap: int = settings.CHUNK_OVERLAP, min_size: int = 100):
        self.chunk_size = chunk_size; self.chunk_overlap = chunk_overlap; self.min_size = min_size

    def split(self, paragraphs: list[dict]) -> list[dict]:
        merged = self._merge(paragraphs)
        chunks = []
        for p in merged:
            for c in self._recursive_split(p["content"], p.get("metadata", {}), 0):
                chunks.append(c)
        for i, c in enumerate(chunks): c["chunk_index"] = i
        return chunks

    def _merge(self, paragraphs: list[dict]) -> list[dict]:
        merged = []; buf = {"content": "", "metadata": {}}
        for p in paragraphs:
            if len(buf["content"]) + len(p["content"]) < self.chunk_size:
                buf["content"] += ("\n" if buf["content"] else "") + p["content"]
                if not buf["metadata"]: buf["metadata"] = p.get("metadata", {})
            else:
                if buf["content"]: merged.append(buf)
                buf = {"content": p["content"], "metadata": p.get("metadata", {})}
        if buf["content"]: merged.append(buf)
        return merged

    def _recursive_split(self, text: str, metadata: dict, sep_idx: int) -> list[dict]:
        if len(text) <= self.chunk_size: return [{"content": text, "metadata": metadata.copy()}]
        if sep_idx < len(self.SEPARATORS):
            parts = re.split(f"({self.SEPARATORS[sep_idx]})", text)
            if len(parts) > 1:
                chunks = []; cur = ""
                for part in parts:
                    if len(cur) + len(part) <= self.chunk_size: cur += part
                    else:
                        if len(cur) >= self.min_size: chunks.append({"content": cur, "metadata": metadata.copy()}); cur = part
                        else: cur += part
                if cur: chunks.append({"content": cur, "metadata": metadata.copy()})
                if self.chunk_overlap > 0:
                    for i in range(len(chunks) - 1):
                        chunks[i + 1]["content"] = chunks[i]["content"][-self.chunk_overlap:] + chunks[i + 1]["content"]
                return chunks
            return self._recursive_split(text, metadata, sep_idx + 1)
        return self._force_split(text, metadata)

    def _force_split(self, text: str, metadata: dict) -> list[dict]:
        chunks = []; start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            t = text[start:end]
            if len(t) >= self.min_size: chunks.append({"content": t, "metadata": metadata.copy()})
            start = end - self.chunk_overlap
        return chunks


splitter = ChunkSplitter()
