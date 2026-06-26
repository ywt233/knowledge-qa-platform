"""RAG Agent — 混合检索 + Reranker + LLM 生成"""
import time
from datetime import datetime
from loguru import logger
from app.core.config import settings
from app.services.retrieval.hybrid_search import hybrid_search
from app.services.llm.llm_gateway import llm_gateway

SYSTEM = """你是一个企业知识库问答助手。严格基于下方【参考资料】回答问题。
- 资料有答案则准确简洁回答，引用[来源X]
- 资料不足则告知"当前知识库中未找到相关信息"
- 禁止编造

当前时间: {time}
参考资料:
{refs}"""


class RAGAgent:

    async def answer(self, query: str, collection: str, history: list[dict] = None):
        # Step 1: 混合检索
        t0 = time.time()
        retrieved = await hybrid_search.search(query=query, collection=collection, top_k=15)
        logger.info(f"Retrieved {len(retrieved)} chunks")

        # Step 2: Reranker 精排（不可用时跳过）
        try:
            from app.services.reranker.reranker import reranker_service
            if retrieved:
                retrieved = await reranker_service.rerank(query=query, candidates=retrieved, top_k=5)
        except Exception as e:
            logger.warning(f"Reranker unavailable: {e}, using raw results")
            retrieved = retrieved[:5]

        yield {"type": "retrieval", "data": {"took_ms": int((time.time() - t0) * 1000), "count": len(retrieved)}}

        # Step 3: 构建 Prompt
        parts = [f"[来源{i+1}]\n{r['metadata'].get('content', '')[:1200]}" for i, r in enumerate(retrieved)]
        refs_text = "\n\n---\n\n".join(parts) if parts else "（暂无参考资料）"
        msgs = [{"role": "system", "content": SYSTEM.format(time=datetime.now().strftime("%Y-%m-%d %H:%M"), refs=refs_text)}]
        if history: msgs.extend(history[-6:])
        msgs.append({"role": "user", "content": query})

        # Step 4: LLM
        if not settings.LLM_DEFAULT_API_KEY:
            yield {"type": "content", "data": "[提示] LLM API Key 未配置，请在环境变量中设置 DEEP_SEEK_API_KEY"}
            return
        async for chunk in llm_gateway.chat(msgs, provider="deepseek", temperature=0.3, max_tokens=2000):
            yield {"type": "content", "data": chunk}

        # Step 5: 引用
        yield {"type": "references", "data": [
            {"id": r["id"], "score": round(r.get("rerank_score", r.get("score", 0)), 4),
             "doc": r["metadata"].get("document_name", ""),
             "preview": r["metadata"].get("content", "")[:200]
            } for r in retrieved]}


rag_agent = RAGAgent()
