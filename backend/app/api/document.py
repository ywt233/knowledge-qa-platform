"""
文档管理 API
"""
from fastapi import APIRouter, UploadFile, File

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """上传单个文档"""
    pass


@router.post("/batch-upload")
async def batch_upload_documents():
    """批量上传文档"""
    pass


@router.get("/")
async def list_documents():
    """文档列表"""
    pass


@router.get("/{document_id}")
async def get_document(document_id: int):
    """文档详情"""
    pass


@router.delete("/{document_id}")
async def delete_document(document_id: int):
    """删除文档"""
    pass


@router.post("/{document_id}/reparse")
async def reparse_document(document_id: int):
    """重新解析文档"""
    pass
