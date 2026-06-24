"""
快速检查依赖安装和代码导入 - 右键 Run 即可
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

print("=" * 50)
print("  Phase 1 启动检查")
print("=" * 50)

checks = []

# 核心框架
for name in ["fastapi", "uvicorn", "pydantic", "sqlalchemy", "aiomysql", "pymysql", "alembic",
             "celery", "redis", "jose", "passlib", "openai", "loguru", "httpx"]:
    try:
        __import__(name.replace("-", "_"))
        checks.append((name, "✅"))
    except Exception as e:
        checks.append((name, f"❌ {str(e)[:40]}"))

# 重型包（可能安装慢）
for name, pkg in [("chromadb", "chromadb"), ("pymupdf", "fitz"), ("docx", "docx"),
                   ("openpyxl", "openpyxl"), ("bs4", "bs4"), ("sentence_transformers", "sentence_transformers")]:
    try:
        __import__(pkg)
        checks.append((name, "✅"))
    except Exception as e:
        checks.append((name, f"⚠️ {str(e)[:40]}"))

print("\n依赖检查:")
print("-" * 50)
for n, s in checks: print(f"  {s}  {n}")

# 代码导入检查
print("\n代码导入:")
print("-" * 50)
try:
    from app.core.config import settings
    print(f"  ✅ config (APP={settings.APP_NAME})")
    from app.core.security import create_access_token
    print(f"  ✅ security (JWT={create_access_token('1')[:30]}...)")
    from app.models.base import Base
    from app.models import User, Document, Conversation
    print(f"  ✅ models ({len(Base.metadata.tables)} tables)")
    from app.schemas.user import UserLogin
    print(f"  ✅ schemas")
    from app.main import app
    routes = [r.path for r in app.routes if hasattr(r, "path")]
    print(f"  ✅ FastAPI app ({len(routes)} routes)")
    print(f"\n  所有检查通过 ✅")
    print(f"  API 文档: http://localhost:8000/api/v1/docs")
except Exception as e:
    print(f"  ❌ {e}")
