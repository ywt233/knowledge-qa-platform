"""
对话 API
"""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter()


@router.post("/")
async def create_chat():
    """创建新对话"""
    pass


@router.get("/")
async def list_conversations():
    """获取对话列表"""
    pass


@router.post("/{conversation_id}/messages")
async def send_message(conversation_id: int):
    """发送消息 (SSE 流式响应)"""
    pass


@router.get("/{conversation_id}/messages")
async def get_messages(conversation_id: int):
    """获取对话消息历史"""
    pass


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: int):
    """删除对话"""
    pass
