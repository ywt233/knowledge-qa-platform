"""对话 API（SSE 流式问答）"""
import json, time
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_auth
from app.models.chat import Conversation, Message
from app.schemas.common import APIResponse
from app.services.agent.agent import rag_agent

router = APIRouter()


@router.post("/")
async def create_conv(db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    conv = Conversation(title="新对话", user_id=int(user["user_id"]), model_name="deepseek-chat")
    db.add(conv); await db.flush(); await db.refresh(conv)
    return APIResponse(code=201, data={"id": conv.id, "title": conv.title, "model_name": conv.model_name, "message_count": 0, "created_at": conv.created_at.isoformat()})


@router.get("/")
async def list_conv(page: int = Query(1), page_size: int = Query(20),
                    db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    q = select(Conversation).where(Conversation.user_id == int(user["user_id"]), Conversation.is_deleted == False)
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar()
    result = await db.execute(q.order_by(Conversation.updated_at.desc()).offset((page - 1) * page_size).limit(page_size))
    items = [{"id": c.id, "title": c.title, "kb_id": c.kb_id, "model_name": c.model_name,
              "message_count": c.message_count, "created_at": c.created_at.isoformat(), "updated_at": c.updated_at.isoformat()}
             for c in result.scalars().all()]
    return APIResponse(data={"items": items, "total": total, "page": page, "page_size": page_size})


@router.post("/{conv_id}/messages")
async def send_msg(conv_id: int, body: dict, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    content = body.get("content", "").strip()
    if not content: raise HTTPException(400, detail="消息不能为空")
    conv = await db.get(Conversation, conv_id)
    if conv is None or conv.user_id != int(user["user_id"]):
        raise HTTPException(404, detail="对话不存在")

    # 保存用户消息 + 解析知识库
    kb_id = body.get("knowledge_base_id") or conv.kb_id
    collection = "kb_default_知识库问答平台"
    if kb_id:
        from app.models.knowledge_base import KnowledgeBase
        kb = await db.get(KnowledgeBase, kb_id)
        if kb: collection = kb.collection_name; conv.kb_id = kb_id

    db.add(Message(conversation_id=conv_id, role="user", content=content)); await db.flush()

    # 获取历史 + 超长自动压缩
    total_msgs = conv.message_count or 0
    if total_msgs > 20:  # > 10轮，压缩早期消息
        hr = await db.execute(
            select(Message).where(Message.conversation_id == conv_id).order_by(Message.created_at.desc()).limit(4)
        )
        history = list(reversed(hr.scalars().all()))
        # 用 LLM 摘要早期对话
        early = await db.execute(
            select(Message).where(Message.conversation_id == conv_id).order_by(Message.created_at).limit(total_msgs - 4)
        )
        early_msgs = early.scalars().all()
        if early_msgs:
            summary = await _compress_history(early_msgs)
            history = [{"role": "system", "content": f"[对话历史摘要] {summary}"}] + [
                {"role": m.role, "content": m.content} for m in history
            ]
    else:
        hr = await db.execute(
            select(Message).where(Message.conversation_id == conv_id).order_by(Message.created_at.desc()).limit(6)
        )
        history = [{"role": m.role, "content": m.content} for m in reversed(hr.scalars().all())]

    async def gen():
        full = ""; refs = []
        try:
            yield _sse("thinking", "正在检索...")
            t0 = time.time()
            async for evt in rag_agent.answer(query=content, collection=collection, history=history):
                if evt["type"] == "content": full += evt["data"]; yield _sse("content", evt["data"])
                elif evt["type"] == "retrieval": yield _sse("retrieval", evt["data"])
                elif evt["type"] == "references": refs = evt["data"]; yield _sse("references", evt["data"])
            yield _sse("usage", {"took_ms": int((time.time() - t0) * 1000), "chars": len(full)})
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield _sse("error", {"message": str(e)}); yield "data: [DONE]\n\n"

        # 保存助手消息
        db.add(Message(conversation_id=conv_id, role="assistant", content=full,
                        references_=json.dumps(refs, ensure_ascii=False) if refs else None))
        conv.message_count = (conv.message_count or 0) + 2
        if conv.title == "新对话": conv.title = content[:30] + ("..." if len(content) > 30 else "")
        conv.updated_at = datetime.now(timezone.utc)
        await db.commit()

    return StreamingResponse(gen(), media_type="text/event-stream",
                              headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})


@router.get("/{conv_id}/messages")
async def get_msgs(conv_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    conv = await db.get(Conversation, conv_id)
    if conv is None or conv.user_id != int(user["user_id"]): raise HTTPException(404)
    result = await db.execute(select(Message).where(Message.conversation_id == conv_id).order_by(Message.created_at))
    msgs = result.scalars().all()
    return APIResponse(data={"items": [{"id": m.id, "role": m.role, "content": m.content,
            "references": json.loads(m.references_) if m.references_ else None, "feedback": m.feedback,
            "created_at": m.created_at.isoformat()} for m in msgs], "total": len(msgs)})


@router.delete("/{conv_id}")
async def delete_conv(conv_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    conv = await db.get(Conversation, conv_id)
    if conv is None or conv.user_id != int(user["user_id"]): raise HTTPException(404)
    conv.is_deleted = True; await db.commit()
    return APIResponse(message="删除成功")


def _sse(t: str, d) -> str:
    return f"data: {json.dumps({'type': t, 'data': d}, ensure_ascii=False)}\n\n"


async def _compress_history(messages: list[Message]) -> str:
    """用 LLM 将早期对话压缩为摘要"""
    from app.services.llm.llm_gateway import llm_gateway
    text = "\n".join([f"{'用户' if m.role == 'user' else '助手'}: {m.content[:200]}" for m in messages])
    prompt = [{"role": "user", "content": f"请用一段话（不超过100字）概括以下对话的关键信息：\n\n{text}"}]
    result = ""
    async for chunk in llm_gateway.chat(prompt, provider="deepseek", temperature=0.2, max_tokens=150):
        result += chunk
    return result.strip()


@router.post("/{conv_id}/messages/{msg_id}/feedback")
async def feedback(conv_id: int, msg_id: int, body: dict, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    msg = await db.get(Message, msg_id)
    if msg is None or msg.conversation_id != conv_id:
        raise HTTPException(404, detail="消息不存在")
    fb = body.get("feedback")
    msg.feedback = fb if fb != msg.feedback else None
    await db.commit()
    return APIResponse(message="反馈成功")
