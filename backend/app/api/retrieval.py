"""
检索 API
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/search")
async def semantic_search():
    """语义检索"""
    pass


@router.post("/hybrid-search")
async def hybrid_search():
    """混合检索 (语义 + 关键词)"""
    pass


@router.get("/suggestions")
async def get_search_suggestions():
    """搜索建议"""
    pass
