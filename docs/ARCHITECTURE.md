# 系统架构设计文档

> 企业级知识库问答平台 - 详细架构设计

---

## 一、架构总览

### 1.1 分层架构

```
┌──────────────────────────────────────────────────────────────────┐
│                         前端展示层                                 │
│     Vue 3 + Element Plus + Pinia + Vite                          │
│                                                                   │
│  ┌───────────┐ ┌───────────┐ ┌──────────┐ ┌──────────┐ ┌──────┐ │
│  │ 对话界面   │ │ 文档管理   │ │ 知识库   │ │ 仪表盘    │ │系统  │ │
│  │ (SSE流式) │ │ (上传/列表)│ │ (CRUD)  │ │ (ECharts) │ │管理  │ │
│  └───────────┘ └───────────┘ └──────────┘ └──────────┘ └──────┘ │
└─────────────────────────────┬────────────────────────────────────┘
                              │ HTTP/SSE (RESTful API)
┌─────────────────────────────▼────────────────────────────────────┐
│                         Nginx 网关层                               │
│         反向代理 / 静态资源 / SSL终结 / 限流 / SSE透传              │
└─────────────────────────────┬────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────┐
│                       后端服务层 (FastAPI)                         │
│                                                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │
│  │ 认证服务  │ │ 对话服务  │ │ 文档服务  │ │ 知识库   │ │ 系统   │ │
│  │ JWT/OAuth│ │ SSE流式  │ │ 上传解析  │ │ 管理服务  │ │ 管理   │ │
│  └──────────┘ └────┬─────┘ └────┬─────┘ └──────────┘ └────────┘ │
│                    │             │                                 │
│  ┌─────────────────▼─────────────▼─────────────────────────────┐ │
│  │                    RAG 引擎层                                 │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐   │ │
│  │  │ 检索服务  │ │ LLM网关   │ │ Agent   │ │ 重排序服务    │   │ │
│  │  │ 混合检索  │ │ 多模型路由 │ │ 问答编排 │ │ Reranker     │   │ │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘   │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────┬────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────┐
│                     AI 基础设施层                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐    │
│  │ DeepSeek │ │ 千问Qwen3 │ │ bge-m3   │ │ bge-reranker     │    │
│  │ 主力问答  │ │ 私有部署  │ │ Embedding│ │ 重排序           │    │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘    │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │        文档解析引擎: MinerU + Unstructured + PaddleOCR     │    │
│  └──────────────────────────────────────────────────────────┘    │
└─────────────────────────────┬────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────┐
│                      数据存储层                                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │
│  │ ChromaDB/│ │  MySQL   │ │  Redis   │ │  MinIO   │ │   ES   │ │
│  │ Milvus   │ │ 8.0+     │ │  7.x     │ │  (S3)    │ │  8.x   │ │
│  │ 向量存储  │ │ 业务数据  │ │ 缓存/队列 │ │ 文件存储  │ │ 关键词  │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

### 1.2 部署架构

```
                   ┌──────────────┐
                   │   用户浏览器   │
                   └──────┬───────┘
                          │ HTTPS
                   ┌──────▼───────┐
                   │  Nginx:80    │
                   │  (静态资源 +   │
                   │   API 代理)   │
                   └──┬──────┬────┘
                      │      │
            ┌─────────▼┐  ┌──▼──────────┐
            │ Frontend │  │  Backend     │
            │ (静态文件) │  │  FastAPI:8000│
            └──────────┘  └──┬───┬───┬──┘
                             │   │   │
              ┌──────────────┘   │   └──────────────┐
              │                  │                  │
    ┌─────────▼────┐  ┌─────────▼────┐  ┌─────────▼────┐
    │ Celery Worker│  │  Celery Beat │  │  Redis:6379  │
    │ (文档处理)    │  │  (定时任务)   │  │  (Broker)    │
    └──────────────┘  └──────────────┘  └──────────────┘
```

---

## 二、模块划分

### 2.1 前端模块

```
frontend/src/
├── api/                    # API 请求层
│   └── index.ts           # Axios 实例 + 拦截器
│
├── views/                  # 页面视图 (6个模块)
│   ├── chat/              # 模块1: AI 问答
│   │   └── index.vue      #   对话界面 (会话列表 + 消息区 + 输入框)
│   ├── document/          # 模块2: 文档管理
│   │   └── index.vue      #   文档上传/列表/搜索/删除
│   ├── knowledge-base/    # 模块3: 知识库管理
│   │   └── index.vue      #   知识库CRUD/文档关联/索引重建
│   ├── dashboard/         # 模块4: 数据仪表盘
│   │   └── index.vue      #   统计卡片 + 趋势图表
│   ├── system/            # 模块5: 系统管理
│   │   ├── users.vue     #   用户管理
│   │   ├── roles.vue     #   角色权限
│   │   ├── logs.vue      #   审计日志
│   │   └── settings.vue  #   系统配置
│   └── error/             # 错误页
│       └── 404.vue
│
├── components/             # 公共组件
│   ├── common/            # 通用组件 (文件上传器/状态标签等)
│   ├── chat/              # 对话组件 (消息气泡/引用卡片/流式打字)
│   ├── document/          # 文档组件 (预览器/解析状态)
│   └── knowledge-base/    # 知识库组件 (卡片/选择器)
│
├── pinia/modules/          # 状态管理
│   ├── auth.ts            # 认证状态
│   ├── chat.ts            # 对话状态 (含 SSE 流式)
│   ├── document.ts        # 文档状态
│   └── knowledgeBase.ts   # 知识库状态
│
├── composables/            # 组合式函数
│   └── useSSE.ts          # SSE 流式接收 Hook
│
├── router/                 # 路由配置
├── i18n/                   # 国际化
├── utils/                  # 工具函数
└── assets/                 # 静态资源
```

### 2.2 后端模块

```
backend/app/
├── api/                    # API 路由层 (RESTful Endpoints)
│   ├── auth.py            # 认证模块:    POST /auth/login, /auth/me
│   ├── chat.py            # 对话模块:    POST /chat/{id}/messages (SSE)
│   ├── document.py        # 文档模块:    POST /documents/upload, GET /documents/
│   ├── knowledge_base.py  # 知识库模块:  CRUD /knowledge-bases/
│   ├── retrieval.py       # 检索模块:    POST /retrieval/search
│   └── system.py          # 系统模块:    GET /system/stats, /system/audit-logs
│
├── services/               # 业务逻辑层
│   ├── agent/             # RAG Agent - 问答编排
│   │   └── agent.py       #   检索→构建Prompt→LLM生成→引用拼接
│   ├── document_processing/ # 文档处理
│   │   ├── parser.py      #   多格式解析 (PDF/Word/Excel/MD/HTML)
│   │   └── splitter.py    #   智能切片 (语义边界/固定大小)
│   ├── embedding/         # 向量化
│   │   └── embedding.py   #   bge-m3 文本转向量
│   ├── retrieval/         # 检索引擎
│   │   ├── vector_db.py   #   向量库抽象接口
│   │   ├── chroma_client.py  # ChromaDB 实现
│   │   ├── milvus_client.py  # Milvus 实现
│   │   └── hybrid_search.py  # 混合检索 (向量+BM25+Rerank)
│   ├── reranker/          # 重排序
│   │   └── reranker.py    #   bge-reranker-v2-m3 精排
│   └── llm/               # LLM 网关
│       └── llm_gateway.py  #   多模型路由 (DeepSeek/千问)
│
├── models/                 # 数据模型层 (SQLAlchemy ORM)
│   ├── user.py            # 用户表
│   ├── document.py        # 文档表 + 切片表
│   ├── knowledge_base.py  # 知识库表 + 关联表
│   ├── chat.py            # 对话表 + 消息表
│   └── system.py          # 审计日志表 + 配置表
│
├── tasks/                  # 异步任务 (Celery)
│   ├── celery_app.py      # Celery 配置
│   ├── document.py        # 文档解析流水线任务
│   ├── index.py           # 索引重建任务
│   └── cleanup.py         # 定时清理任务
│
├── core/                   # 核心基础设施
│   ├── config.py          # Pydantic Settings 配置中心
│   ├── security.py        # JWT + 密码哈希
│   ├── middleware.py      # 请求日志 + 异常处理
│   └── dependencies.py    # DB会话/认证依赖注入
│
└── schemas/                # Pydantic 请求/响应模型
```

### 2.3 模块依赖关系

```
┌──────────────────────────────────────────────┐
│                    api/                       │
│         (路由层，仅调用 services)              │
│         依赖: services + schemas + core       │
└──────────────────┬───────────────────────────┘
                   │
    ┌──────────────┼──────────────┐
    │              │              │
    ▼              ▼              ▼
┌────────┐  ┌────────────┐  ┌──────────┐
│ agent  │  │ retrieval  │  │document  │
│ (编排) │◄─┤  (检索)    │  │processing│
└───┬────┘  └─────┬──────┘  └────┬─────┘
    │             │              │
    │    ┌────────┼───────┐      │
    │    ▼        ▼       ▼      │
    │  ┌─────┐┌──────┐┌──────┐  │
    │  │ Vec ││Rerank││Embed │  │
    │  │ DB  ││      ││      │  │
    │  └─────┘└──────┘└──────┘  │
    │                           │
    ▼                           │
┌────────┐                      │
│  LLM   │                      │
│Gateway │                      │
└────────┘                      │
    │                           │
    └───────────┬───────────────┘
                │
                ▼
        ┌──────────────┐
        │   models/    │
        │  (ORM 模型)   │
        └──────────────┘
```

---

## 三、核心数据流设计

### 3.1 文档入库流程 (Document Ingestion Pipeline)

```
用户上传 ──→ API 接收 ──→ 存储原始文件(MinIO) ──→ 创建文档记录(MySQL, status=uploaded)
                                                        │
                                          Celery 异步任务 ▼
┌─────────────────────────────────────────────────────────────────────┐
│  文档处理流水线 (parse_document task)                                 │
│                                                                      │
│  ① 下载文件 ◇──→ ② 格式解析 ◇──→ ③ 文本切片 ◇──→ ④ 向量化 ◇──→ ⑤ 存入向量库  │
│    (MinIO)      (Parser)      (Splitter)     (bge-m3)      (ChromaDB) │
│                                                                      │
│  ⑥ 更新文档状态(status=parsed, chunk_count=N)                        │
│  ⑦ 建立 document↔chunk 关联 (MySQL chunks表)                         │
└─────────────────────────────────────────────────────────────────────┘
```

**详细步骤：**

| 步骤 | 组件 | 输入 | 输出 | 说明 |
|------|------|------|------|------|
| ① 下载 | MinIO Client | file_path | bytes | 从对象存储拉取原始文件 |
| ② 解析 | DocumentParser | bytes + file_type | List[Paragraph] | PDF→MinerU, Word→python-docx |
| ③ 切片 | ChunkSplitter | List[Paragraph] | List[Chunk] | chunk_size=500, overlap=50 |
| ④ 向量化 | EmbeddingService | List[str] | List[vector(1024d)] | bge-m3 批量编码 |
| ⑤ 存向量 | VectorDBClient | vectors + metadata | void | ChromaDB/Milvus add |
| ⑥ 更新DB | DocumentService | doc_id + status | void | UPDATE documents SET status |
| ⑦ 存切片 | DocumentService | chunks | void | INSERT INTO document_chunks |

### 3.2 问答流程 (Q&A Pipeline)

```
用户提问 ──→ API (/chat/{id}/messages) ──→ RAG Agent
                                               │
                    ┌──────────────────────────┘
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  RAG 问答流程                                                      │
│                                                                    │
│  Step 1: 检索 (Retrieval)                                         │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ 用户问题 ──┬──→ Embedding(bge-m3) ──→ 向量检索(ChromaDB)   │   │
│  │           │                          top_k*2 候选           │   │
│  │           ├──→ 关键词提取 ──→ BM25检索(ES) ──→ top_k 候选   │   │
│  │           │                                            │    │   │
│  │           └────────── 加权融合 ──→ Reranker精排 ──→ top_5 │   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                     │
│  Step 2: 生成 (Generation)                                        │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ System Prompt (检索上下文 + 规则)                            │   │
│  │     + 对话历史 (近N轮)                                       │   │
│  │     + 用户问题                                               │   │
│  │         │                                                    │   │
│  │         ▼                                                    │   │
│  │   LLM Gateway ──→ DeepSeek-V3 (默认) / 千问 (敏感)           │   │
│  │         │                                                    │   │
│  │         ▼                                                    │   │
│  │   SSE 流式输出 ──→ 前端打字机效果                              │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                     │
│  Step 3: 后处理                                                   │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  → 引用来源拼接 (来源编号 + 文档名 + 相关度分数)              │   │
│  │  → 保存对话记录 (MySQL messages表)                           │   │
│  │  → 记录审计日志 (MySQL audit_logs表)                         │   │
│  └────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

### 3.3 混合检索详细流程

```
用户查询: "公司考勤制度是什么"

Step 1 ── 向量语义检索 ──────────────────────────────
  query ──→ bge-m3 ──→ [0.12, -0.34, ...]  (1024维)
  ChromaDB.search(top_k=20) → [chunk_a(0.92), chunk_b(0.87), ...]

Step 2 ── BM25 关键词检索 ──────────────────────────────
  query ──→ 分词(考勤, 制度) ──→ ES BM25 → [chunk_c(8.5), chunk_a(6.2), ...]

Step 3 ── 加权融合 ──────────────────────────────────
  scores[chunk_id] = vector_score * 0.7 + bm25_normalized * 0.3
  合并去重排序 → top_10 candidates

Step 4 ── Reranker 精排 ─────────────────────────────
  bge-reranker-v2-m3([query, chunk_content] for each candidate)
  → [chunk_a(0.95), chunk_c(0.88), chunk_b(0.81), ...]
  → return top_5

最终检索结果: chunk_a, chunk_c, chunk_b, chunk_d, chunk_e
```

### 3.4 用户认证流程

```
┌──────────┐         ┌──────────┐         ┌──────────┐
│  前端     │         │  API     │         │  MySQL   │
└────┬─────┘         └────┬─────┘         └────┬─────┘
     │                     │                    │
     │  POST /auth/login   │                    │
     │  {username, pwd}    │                    │
     │────────────────────►│                    │
     │                     │  SELECT user       │
     │                     │───────────────────►│
     │                     │◄───────────────────│
     │                     │  verify_password   │
     │                     │  create_jwt(user)  │
     │  {access_token}     │                    │
     │◄────────────────────│                    │
     │                     │                    │
     │  后续请求             │                    │
     │  Authorization:      │                    │
     │  Bearer <token>      │                    │
     │────────────────────►│                    │
     │                     │  decode_jwt        │
     │                     │  → user_id, role   │
```

---

## 四、接口定义

### 4.1 接口总览

| 模块 | 方法 | 路径 | 说明 | SSE |
|------|------|------|------|-----|
| **认证** | `POST` | `/api/v1/auth/login` | 登录获取Token | |
| | `POST` | `/api/v1/auth/logout` | 登出 | |
| | `GET` | `/api/v1/auth/me` | 当前用户信息 | |
| **对话** | `POST` | `/api/v1/chat/` | 创建新对话 | |
| | `GET` | `/api/v1/chat/` | 对话列表 | |
| | `POST` | `/api/v1/chat/{id}/messages` | 发送消息 | ✅ |
| | `GET` | `/api/v1/chat/{id}/messages` | 消息历史 | |
| | `DELETE` | `/api/v1/chat/{id}` | 删除对话 | |
| **文档** | `POST` | `/api/v1/documents/upload` | 上传文档 | |
| | `GET` | `/api/v1/documents/` | 文档列表(分页/筛选) | |
| | `GET` | `/api/v1/documents/{id}` | 文档详情 | |
| | `DELETE` | `/api/v1/documents/{id}` | 删除文档 | |
| | `POST` | `/api/v1/documents/{id}/reparse` | 重新解析 | |
| **知识库** | `POST` | `/api/v1/knowledge-bases/` | 创建知识库 | |
| | `GET` | `/api/v1/knowledge-bases/` | 知识库列表 | |
| | `PUT` | `/api/v1/knowledge-bases/{id}` | 更新知识库 | |
| | `DELETE` | `/api/v1/knowledge-bases/{id}` | 删除知识库 | |
| | `POST` | `/api/v1/knowledge-bases/{id}/rebuild` | 重建索引 | |
| **检索** | `POST` | `/api/v1/retrieval/search` | 语义检索 | |
| **系统** | `GET` | `/api/v1/system/stats` | 系统统计 | |
| | `GET` | `/api/v1/system/audit-logs` | 审计日志 | |

### 4.2 核心接口规格

#### 4.2.1 发送消息 (SSE 流式)

```
POST /api/v1/chat/{conversation_id}/messages
Content-Type: application/json

Request:
{
  "content": "公司年假怎么申请？",
  "knowledge_base_id": 1         // 可选，指定知识库
}

Response (SSE Stream):
Content-Type: text/event-stream

data: {"type":"content","data":"根据"}       // 逐 token 流式输出
data: {"type":"content","data":"公司"}
data: {"type":"content","data":"考勤"}
...
data: {"type":"content","data":"规定。"}
data: {"type":"references","data":[          // 最后返回引用来源
  {"id":"chunk_001","score":0.95,"source":"考勤管理制度.pdf","page":3},
  {"id":"chunk_012","score":0.87,"source":"员工手册.docx","page":12}
]}
data: [DONE]
```

#### 4.2.2 文档上传

```
POST /api/v1/documents/upload
Content-Type: multipart/form-data

Request:
  file: <binary>
  knowledge_base_id: 1           // 可选，同时加入知识库

Response (201):
{
  "code": 201,
  "data": {
    "id": 42,
    "original_name": "考勤管理制度.pdf",
    "file_type": ".pdf",
    "file_size": 2048576,
    "status": "uploaded",
    "created_at": "2026-06-24T10:30:00Z"
  }
}
```

#### 4.2.3 检索

```
POST /api/v1/retrieval/search
Content-Type: application/json

Request:
{
  "query": "年假申请流程",
  "knowledge_base_id": 1,
  "top_k": 5,
  "search_type": "hybrid"       // hybrid | vector | keyword
}

Response (200):
{
  "code": 200,
  "data": {
    "results": [
      {
        "id": "chunk_001",
        "content": "员工每年享有5天带薪年假...",
        "score": 0.95,
        "source": "考勤管理制度.pdf",
        "metadata": { "page": 3, "document_id": 42 }
      }
      // ... 共 top_k 条
    ],
    "took_ms": 120
  }
}
```

### 4.3 统一响应格式

```json
// 成功
{ "code": 200, "data": {...} }

// 创建成功
{ "code": 201, "data": {...}, "message": "创建成功" }

// 分页
{ "code": 200, "data": {"items": [...], "total": 100, "page": 1, "page_size": 20} }

// 错误
{ "code": 400, "message": "参数错误", "detail": "file too large" }
{ "code": 401, "message": "未认证" }
{ "code": 403, "message": "无权限" }
{ "code": 500, "message": "服务器内部错误" }
```

---

## 五、关键设计决策

### 5.1 为什么用 Celery 而不是直接在 API 中处理文档？

- 文档解析(PDF/MinerU)可能耗时数十秒到数分钟
- API 同步处理会阻塞请求，用户等待体验差
- Celery 异步任务队列：API 立即返回 `status=uploaded`，后台处理完后更新为 `parsed`
- 支持重试机制、进度查询、失败告警

### 5.2 为什么 SSE 而不是 WebSocket？

- RAG 问答场景是**单向**流式输出（服务端→客户端），不需要双向通信
- SSE 基于 HTTP，Nginx 代理零配置，穿透防火墙友好
- 断线自动重连（浏览器原生支持）
- 比 WebSocket 更轻量，无需额外协议升级

### 5.3 为什么向量库可切换（ChromaDB → Milvus）？

- 开发阶段：ChromaDB `pip install` 即可，零部署成本
- 生产阶段：数据量增长到百万级以上，迁移到 Milvus
- 通过 `VectorDBClient` 抽象接口，切换只需改配置（`VECTOR_DB_TYPE=milvus`）
- 业务代码零修改

### 5.4 为什么 LLM 网关可插拔？

- 不同场景需要不同模型：默认问答→DeepSeek，敏感数据→千问本地，复杂推理→DeepSeek-R1
- LiteLLM 兼容接口：所有模型统一 OpenAI API 格式
- 支持故障转移：DeepSeek 不可用时自动切换到千问
- 成本追踪：按模型、按用户统计 token 用量

---

## 六、技术风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 文档解析质量差 | 检索准确率低 | MinerU 做主力解析 + PaddleOCR 补充扫描件 |
| 向量检索召回率不足 | 答案不完整 | 混合检索(向量+BM25) + Reranker 精排 |
| LLM 幻觉 | 答案不准确 | System Prompt 约束"仅基于检索内容回答" |
| ChromaDB 规模瓶颈 | 生产不可用 | 预留 Milvus 迁移方案，抽象接口切换 |
| 大文件上传超时 | 上传失败 | 前端分片上传 + 断点续传(Uppy/resumable.js) |
| DeepSeek API 限流 | 服务不可用 | LiteLLM 故障转移→千问 Qwen3 |

---

> 📅 创建日期：2026-06-24  
> 📝 版本：v0.2 - 架构设计阶段
