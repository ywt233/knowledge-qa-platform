# Phase 2 发布说明 — 核心功能完善

**日期：** 2026-06-25  
**基于：** Phase 1 MVP  
**仓库：** https://github.com/ywt233/knowledge-qa-platform

---

## 新增功能

### 1. 知识库管理（Sprint 4）

#### 后端
- 新增 `backend/app/services/knowledge_base/kb_service.py`
  - `create()` — 创建知识库，自动生成唯一 collection_name，同步创建 ChromaDB 向量集合
  - `get()` — 获取知识库（含权限校验：公开/私有/管理员）
  - `update()` — 更新知识库名称/描述/公开状态
  - `delete()` — 级联删除：清理 ChromaDB 向量集合 → 删除 kb_documents 关联 → 删除 KB 记录
  - `add_documents()` — 批量添加文档（仅已解析文档，自动去重）
  - `remove_document()` — 从知识库移除单个文档

- 重写 `backend/app/api/knowledge_base.py`
  ```python
  POST   /knowledge-bases/                  # 创建，校验 name 非空
  GET    /knowledge-bases/                  # 列表，admin 看全部/user 看公开和自己
  GET    /knowledge-bases/{id}              # 详情 + 已关联文档 ID 列表
  PUT    /knowledge-bases/{id}              # 更新
  DELETE /knowledge-bases/{id}              # 级联删除
  POST   /knowledge-bases/{id}/documents    # 批量添加文档
  DELETE /knowledge-bases/{id}/documents/{did}  # 移除文档
  ```

- 更新 `backend/app/api/chat.py` — 对话支持 `knowledge_base_id` 参数，自动查找对应 ChromaDB collection
- 更新 `backend/app/api/retrieval.py` — 检索支持 `knowledge_base_id` 范围限定

#### 前端
- 重写 `frontend/src/views/knowledge-base/index.vue`
  - 卡片网格展示知识库列表（名称/描述/文档数/切片数/公开状态）
  - 创建/编辑对话框（名称必填、描述选填、公开开关）
  - 详情抽屉（Descriptions 组件 + 编辑/删除操作）
- 更新 `frontend/src/views/chat/index.vue` — 输入区上方新增知识库下拉选择器
- 更新 `frontend/src/pinia/modules/knowledgeBase.ts` — 完整 CRUD store

### 2. 混合检索（Sprint 5）

#### 新增文件
- `backend/app/services/retrieval/bm25.py`
  - `BM25Scorer` — BM25 评分器（k1=1.2, b=0.75），支持中英混合分词
  - `Bm25Service` — 增量索引管理，多 collection 隔离
  - `index_collection()` — 追加而非覆盖，文档入库时自动调用
  - `search()` — 返回带分数的检索结果列表

- `backend/app/services/retrieval/hybrid_search.py`
  - `HybridSearchService` — 双路检索编排
  - `search()` 流程：
    1. ChromaDB 向量检索 → top_k × 2 候选
    2. BM25 关键词检索 → top_k 候选
    3. RRF (Reciprocal Rank Fusion, k=60) 融合排序
    4. 返回 top_k 结果

- `backend/app/services/reranker/reranker.py`
  - `RerankerService` — bge-reranker-v2-m3 Cross-Encoder
  - `rerank()` — 对候选结果逐对评分 → 归一化 → 过滤 <0.2 → top_k 返回

#### 修改文件
- 重写 `backend/app/services/agent/agent.py`
  ```python
  # 升级前：向量检索 → LLM
  # 升级后：混合检索(向量+BM25) → Reranker精排(15→5) → LLM
  yield {"type": "retrieval", "data": {"took_ms": 120, "count": 5}}  # 新增检索事件
  ```
- 更新 `backend/app/services/document_processing/pipeline.py`
  ```python
  # Step 5: 向量入库后同步构建 BM25 索引
  bm25_service.index_collection(collection_name, chunks)
  ```

### 3. 多轮对话优化（Sprint 6）

- 更新 `backend/app/api/chat.py`
  - 对话压缩：消息数 > 20（10轮）时，调用 LLM 将早期对话压缩为 ≤100 字摘要
  - 新增 `POST /chat/{conv_id}/messages/{msg_id}/feedback` — 消息点赞/取消反馈

- 更新 `frontend/src/views/chat/index.vue`
  - 每条助手消息下新增 👍👎 反馈按钮（高亮当前状态）
  - 对话列表侧边栏新增关键词搜索框

- 更新 `frontend/src/composables/useSSE.ts`
  - Callbacks 接口新增 `onRetrieval` — 展示检索耗时和命中数量

---

## Bug 修复（7 个）

| 问题 | 修复 |
|------|------|
| BM25 `index_collection` 每次新建 scorer 覆盖旧数据 | 改为增量 add + finalize() |
| Agent `retrieval` SSE 事件被 chat.py 和前端两侧丢弃 | 后端 switch + 前端 case 均补上 |
| KB 文档添加/移除缺少权限校验 | `add_docs()` 和 `remove_doc()` 增加 `kb_service.get()` 鉴权 |
| KB 创建时 `body["name"]` 为空导致 KeyError | 增加 `not body.get("name","").strip()` 校验 |
| `kb_service.create()` 访问私有属性 `_model` | 规范调用 |
| `kb_service.update()` flush 后无 refresh | 已补 `await db.refresh(kb)` |
| Celery 顶层 import 阻塞启动 + `.delay()` 无保护 | 改为 lazy import + try/except |

---

## 部署步骤

```bash
# 1. 拉取代码
git pull origin master

# 2. 安装新依赖（如有）
cd backend
pip install FlagEmbedding -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. 数据库迁移（KB 相关新增 knowledge_bases / kb_documents 表）
alembic upgrade head  # 或执行 scripts/init_db.sql

# 4. 重启后端
uvicorn app.main:app --reload --port 8000

# 5. 前端
cd frontend && npm run dev
```

---

## 测试要点

1. 创建知识库 → 上传文档 → 查看 KB 详情确认文档已关联
2. 对话页选择知识库 → 提问 → 确认检索范围限定在所选 KB
3. 对话超过 10 轮 → 确认早期对话被压缩为摘要
4. 消息反馈点赞 → 刷新确认状态保持
5. 混合检索确认：日志中应有 `BM25 indexed` 输出
