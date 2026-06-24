"""RAG Agent"""
from datetime import datetime
from app.services.retrieval.vector_db import vector_db
from app.services.embedding.embedding import embedding_service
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
        # Step 1: 检索
        qv = await embedding_service.embed_query(query)
        retrieved = await vector_db.search(collection=collection, query_vector=qv, top_k=10)
        # Step 2: 构建 Prompt
        parts = [f"[来源{i+1}]\n{r['metadata'].get('content', '')[:1000]}" for i, r in enumerate(retrieved)]
        refs_text = "\n\n---\n\n".join(parts) if parts else "（暂无参考资料）"
        msgs = [{"role": "system", "content": SYSTEM.format(time=datetime.now().strftime("%Y-%m-%d %H:%M"), refs=refs_text)}]
        if history: msgs.extend(history[-6:])
        msgs.append({"role": "user", "content": query})
        # Step 3: LLM 流式生成
        async for chunk in llm_gateway.chat(msgs, provider="deepseek", temperature=0.3, max_tokens=2000):
            yield {"type": "content", "data": chunk}
        # Step 4: 引用
        yield {"type": "references", "data": [{"id": r["id"], "score": round(r["score"], 4),
                "doc": r["metadata"].get("document_name", ""), "preview": r["metadata"].get("content", "")[:200]}
               for r in retrieved]}


rag_agent = RAGAgent()
