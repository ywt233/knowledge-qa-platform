"""
知识库管理 API
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/")
async def create_knowledge_base():
    """创建知识库"""
    pass


@router.get("/")
async def list_knowledge_bases():
    """知识库列表"""
    pass


@router.get("/{kb_id}")
async def get_knowledge_base(kb_id: int):
    """知识库详情"""
    pass


@router.put("/{kb_id}")
async def update_knowledge_base(kb_id: int):
    """更新知识库"""
    pass


@router.delete("/{kb_id}")
async def delete_knowledge_base(kb_id: int):
    """删除知识库"""
    pass


@router.post("/{kb_id}/documents/{document_id}")
async def add_document_to_kb(kb_id: int, document_id: int):
    """将文档加入知识库"""
    pass


@router.post("/{kb_id}/rebuild-index")
async def rebuild_index(kb_id: int):
    """重建向量索引"""
    pass
