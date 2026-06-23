"""
文档切片服务
"""
from app.core.config import settings


class ChunkSplitter:
    """文档智能切片器"""

    def __init__(
        self,
        chunk_size: int = settings.CHUNK_SIZE,
        chunk_overlap: int = settings.CHUNK_OVERLAP,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(self, paragraphs: list[dict]) -> list[dict]:
        """
        将解析后的段落切分为固定大小的 chunk
        Returns: [{"content": "...", "metadata": {...}, "chunk_index": 0}, ...]
        """
        chunks = []
        for para in paragraphs:
            para_chunks = self._split_text(
                para["content"],
                para.get("metadata", {}),
            )
            chunks.extend(para_chunks)

        # 重新编号
        for i, chunk in enumerate(chunks):
            chunk["chunk_index"] = i

        return chunks

    def _split_text(self, text: str, metadata: dict) -> list[dict]:
        """文本切分"""
        # TODO: 实现基于语义边界的智能切片
        # 优先在段落/句子边界切分，使用 LangChain 的 RecursiveCharacterTextSplitter
        pass


splitter = ChunkSplitter()
