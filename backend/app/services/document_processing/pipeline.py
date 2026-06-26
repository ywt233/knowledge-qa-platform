"""文档处理流水线"""
import uuid
from loguru import logger
from app.services.document_processing.parser import parser as doc_parser
from app.services.document_processing.splitter import splitter as chunk_splitter
from app.services.embedding.embedding import embedding_service
from app.services.retrieval.vector_db import vector_db
from app.services.retrieval.bm25 import bm25_service


class DocumentPipeline:

    async def process(self, document_id: int, file_path: str, file_type: str, collection_name: str, document_name: str = "") -> dict:
        try:
            logger.info(f"Step1: parsing doc {document_id}")
            paragraphs = await doc_parser.parse(file_path, file_type)
            if not paragraphs: return {"chunk_count": 0, "vector_ids": [], "status": "failed", "error": "解析结果为空"}

            logger.info(f"Step2: splitting ({len(paragraphs)} paragraphs)")
            chunks = chunk_splitter.split(paragraphs)
            logger.info(f"  -> {len(chunks)} chunks")

            logger.info(f"Step3: embedding {len(chunks)} chunks")
            vectors = await embedding_service.embed([c["content"] for c in chunks])

            logger.info(f"Step4: storing to ChromaDB/{collection_name}")
            vids = [f"chunk_{uuid.uuid4().hex[:12]}" for _ in chunks]
            metadatas = []
            for i, c in enumerate(chunks):
                metadatas.append({
                    "document_id": str(document_id), "chunk_index": i,
                    "document_name": document_name or str(document_id),
                    "content": c["content"],
                    **{k: str(v) for k, v in c.get("metadata", {}).items()},
                })
            await vector_db.add_vectors(collection=collection_name, ids=vids, vectors=vectors, metadatas=metadatas)

            # Step5: 同步构建 BM25 索引
            logger.info(f"Step5: indexing to BM25")
            bm25_chunks = [{"id": vids[i], "metadata": metadatas[i]} for i in range(len(vids))]
            bm25_service.index_collection(collection_name, bm25_chunks)

            logger.info(f"Pipeline done: {len(vids)} vectors + BM25")
            return {"chunk_count": len(chunks), "vector_ids": vids, "status": "parsed", "error": None}
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            return {"chunk_count": 0, "vector_ids": [], "status": "failed", "error": str(e)}


document_pipeline = DocumentPipeline()
