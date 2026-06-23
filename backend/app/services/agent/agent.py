"""
RAG Agent - 问答核心
"""
from loguru import logger
from app.services.retrieval.hybrid_search import hybrid_search
from app.services.llm.llm_gateway import llm_gateway


class RAGAgent:
    """
    RAG 问答 Agent
    根据检索结果 + 对话历史 + 用户问题 → 生成精准答案
    """

    async def answer(
        self,
        query: str,
        collection: str,
        conversation_history: list[dict] = None,
        stream: bool = True,
    ):
        """
        RAG 问答流程：
        1. 检索相关文档
        2. 构建 Prompt (系统指令 + 上下文 + 历史 + 问题)
        3. LLM 生成 (流式输出)
        4. 返回结果 (含引用来源)
        """
        # Step 1: 检索
        retrieved = await hybrid_search.search(query=query, collection=collection)
        logger.info(f"Retrieved {len(retrieved)} chunks for query: {query[:50]}...")

        # Step 2: 构建 Prompt
        messages = self._build_prompt(query, retrieved, conversation_history)

        # Step 3: LLM 生成
        async for chunk in llm_gateway.route(
            messages=messages,
            scenario="default",
            stream=stream,
            temperature=0.3,
            max_tokens=2000,
        ):
            yield {"type": "content", "data": chunk}

        # Step 4: 返回引用
        yield {
            "type": "references",
            "data": [
                {
                    "id": r["id"],
                    "score": round(r["score"], 4),
                    "source": r.get("metadata", {}).get("source", ""),
                }
                for r in retrieved
            ],
        }

    def _build_prompt(
        self,
        query: str,
        retrieved: list[dict],
        history: list[dict] = None,
    ) -> list[dict]:
        """构建 RAG Prompt"""
        # 拼接检索上下文
        context = "\n\n---\n\n".join([
            f"[来源 {i+1}]\n{r['metadata'].get('content', '')}"
            for i, r in enumerate(retrieved)
        ])

        system_prompt = f"""你是一个企业知识库问答助手。请严格基于以下检索到的知识内容回答用户问题。

## 规则
- 如果检索内容中有答案，请准确、简洁地回答
- 如果检索内容不足以回答问题，请明确告知用户"当前知识库中没有找到相关信息"
- 回答时引用具体来源编号，如 [来源 1]
- 不要编造检索内容中没有的信息

## 检索内容
{context}"""

        messages = [{"role": "system", "content": system_prompt}]

        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": query})

        return messages


rag_agent = RAGAgent()
