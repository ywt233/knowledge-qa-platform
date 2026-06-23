# 企业级知识库问答平台

基于 RAG 技术的企业级知识库问答平台，支持多格式文档上传、智能解析、向量检索、精准问答。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Pinia |
| 后端 | Python FastAPI + Celery |
| LLM | DeepSeek-V3 (主力) + 千问 Qwen3 (私有部署) |
| 向量库 | ChromaDB (开发) → Milvus (生产) |
| 数据库 | MySQL 8.0+ |
| RAG 框架 | LlamaIndex + 自研 Agent |

## 项目结构

```
knowledge_qa_system/
├── frontend/                # 前端项目 (Vue 3)
├── backend/                 # 后端项目 (FastAPI)
├── deploy/                  # 部署配置
└── docs/                    # 文档
```

## 快速开始

### 前端

```bash
cd frontend
npm install
npm run dev
```

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
