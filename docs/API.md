# API 接口设计文档

> 企业级知识库问答平台 - RESTful API 规格

---

## 一、约定规范

### 1.1 基础信息

| 项目 | 值 |
|------|-----|
| Base URL | `/api/v1` |
| 认证方式 | `Authorization: Bearer <JWT>` |
| 请求格式 | `application/json` |
| 响应格式 | `application/json` |
| 流式响应 | `text/event-stream` (SSE) |
| 文件上传 | `multipart/form-data` |
| 字符编码 | `UTF-8` |

### 1.2 统一响应格式

```json
// 成功 - 单个对象
{ "code": 200, "data": {...}, "message": "ok" }

// 成功 - 列表
{ "code": 200, "data": { "items": [...], "total": 100, "page": 1, "page_size": 20 } }

// 创建成功
{ "code": 201, "data": {...}, "message": "创建成功" }

// 无内容
{ "code": 204, "data": null }

// 业务错误
{ "code": 400, "message": "参数校验失败", "detail": [{ "field": "email", "msg": "邮箱格式不正确" }] }

// 认证错误
{ "code": 401, "message": "未认证或 Token 已过期" }

// 权限错误
{ "code": 403, "message": "无权限执行此操作" }

// 资源不存在
{ "code": 404, "message": "资源不存在" }

// 服务端错误
{ "code": 500, "message": "服务器内部错误" }
```

### 1.3 错误码枚举

| Code | 说明 | 处理建议 |
|------|------|----------|
| 200 | 成功 | — |
| 201 | 创建成功 | — |
| 204 | 删除成功(无返回体) | — |
| 400 | 参数错误 | 检查请求参数 |
| 401 | 未认证 | 重新登录 |
| 403 | 无权限 | 联系管理员 |
| 404 | 资源不存在 | 检查资源ID |
| 409 | 资源冲突(重复) | 检查唯一字段 |
| 413 | 文件过大 | 减小文件或分片上传 |
| 422 | 业务逻辑错误 | 检查业务状态 |
| 429 | 请求频率限制 | 稍后重试 |
| 500 | 服务端错误 | 联系管理员 |

---

## 二、认证模块 `/auth`

### 2.1 登录

```
POST /api/v1/auth/login
```

**Request:**
```json
{
  "username": "admin",
  "password": "Admin@123"
}
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "username": "admin",
      "display_name": "管理员",
      "email": "admin@example.com",
      "role": "admin",
      "avatar_url": null
    }
  }
}
```

### 2.2 获取当前用户

```
GET /api/v1/auth/me
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "username": "admin",
    "display_name": "管理员",
    "email": "admin@example.com",
    "role": "admin",
    "is_active": true,
    "avatar_url": null,
    "last_login": "2026-06-24T09:00:00Z",
    "created_at": "2026-06-01T00:00:00Z"
  }
}
```

### 2.3 修改密码

```
PUT /api/v1/auth/password
Authorization: Bearer <token>
```

**Request:**
```json
{
  "old_password": "Admin@123",
  "new_password": "NewPass@456"
}
```

**Response (200):**
```json
{ "code": 200, "message": "密码修改成功" }
```

### 2.4 登出

```
POST /api/v1/auth/logout
Authorization: Bearer <token>
```

**Response (200):**
```json
{ "code": 200, "message": "已登出" }
```

---

## 三、对话模块 `/chat`

### 3.1 创建对话

```
POST /api/v1/chat/
Authorization: Bearer <token>
```

**Request:**
```json
{
  "title": "关于年假政策的咨询",        // 可选，默认"新对话"
  "knowledge_base_id": 1               // 可选，绑定知识库
}
```

**Response (201):**
```json
{
  "code": 201,
  "data": {
    "id": 42,
    "title": "关于年假政策的咨询",
    "kb_id": 1,
    "model_name": "deepseek-chat",
    "message_count": 0,
    "created_at": "2026-06-24T10:00:00Z"
  }
}
```

### 3.2 对话列表

```
GET /api/v1/chat/?page=1&page_size=20
Authorization: Bearer <token>
```

**Query Parameters:**
| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `page` | int | 1 | 页码 |
| `page_size` | int | 20 | 每页条数(max 50) |
| `keyword` | string | — | 搜索标题 |

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 42,
        "title": "关于年假政策的咨询",
        "kb_id": 1,
        "kb_name": "HR制度库",
        "model_name": "deepseek-chat",
        "message_count": 6,
        "last_message": "年假申请需要提前3天在OA系统提交...",
        "created_at": "2026-06-24T10:00:00Z",
        "updated_at": "2026-06-24T10:15:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20
  }
}
```

### 3.3 发送消息 (SSE 流式)

这是系统最核心的接口，使用 Server-Sent Events 实现打字机效果。

```
POST /api/v1/chat/{conversation_id}/messages
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream
```

**Request:**
```json
{
  "content": "公司年假怎么申请？",
  "knowledge_base_id": 1,               // 可选，覆盖对话级知识库
  "model": "deepseek-chat",             // 可选，覆盖默认模型
  "search_type": "hybrid",              // 可选: vector | keyword | hybrid
  "temperature": 0.3                    // 可选，0-1
}
```

**Response (SSE Stream):**
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive

data: {"type":"thinking","data":"正在检索相关知识..."}

data: {"type":"retrieval","data":{"took_ms":120,"count":5}}

data: {"type":"content","data":"根据"}

data: {"type":"content","data":"公司"}

data: {"type":"content","data":"考勤"}

data: {"type":"content","data":"管理制度"}

data: {"type":"content","data":"，"}

data: {"type":"content","data":"年假"}

data: {"type":"content","data":"申请"}

data: {"type":"content","data":"流程"}

data: {"type":"content","data":"如下"}

data: {"type":"content","data":"："}

...
data: {"type":"content","data":"。"}

data: {"type":"references","data":[
  {
    "id": "chunk_12345",
    "document_id": 10,
    "document_name": "考勤管理制度.pdf",
    "chunk_index": 5,
    "score": 0.95,
    "content_preview": "第三条 年假申请流程..."
  },
  {
    "id": "chunk_12346",
    "document_id": 12,
    "document_name": "员工手册.docx",
    "chunk_index": 18,
    "score": 0.87,
    "content_preview": "员工每年享有5天带薪年假..."
  }
]}

data: {"type":"usage","data":{"prompt_tokens":1520,"completion_tokens":280,"total_tokens":1800}}

data: [DONE]
```

**SSE 事件类型：**

| type | 含义 | 何时发送 |
|------|------|----------|
| `thinking` | 系统状态提示 | 开始检索时 |
| `retrieval` | 检索结果元信息 | 检索完成后 |
| `content` | 答案 token | 流式逐字输出 |
| `references` | 引用来源 | 输出结束后 |
| `usage` | Token 用量 | 输出结束后 |
| `[DONE]` | 流结束标记 | 最后 |

### 3.4 消息历史

```
GET /api/v1/chat/{conversation_id}/messages
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 201,
        "role": "user",
        "content": "公司年假怎么申请？",
        "references": null,
        "token_usage": null,
        "feedback": null,
        "created_at": "2026-06-24T10:14:00Z"
      },
      {
        "id": 202,
        "role": "assistant",
        "content": "根据《考勤管理制度》，年假申请流程如下：...",
        "references": [
          { "document_name": "考勤管理制度.pdf", "score": 0.95, "content_preview": "第三条..." }
        ],
        "token_usage": { "prompt_tokens": 1520, "completion_tokens": 280, "total_tokens": 1800 },
        "feedback": null,
        "created_at": "2026-06-24T10:14:15Z"
      }
    ],
    "total": 2
  }
}
```

### 3.5 消息反馈

```
POST /api/v1/chat/{conversation_id}/messages/{message_id}/feedback
Authorization: Bearer <token>
```

**Request:**
```json
{
  "feedback": "like"        // like | dislike
}
```

**Response (200):**
```json
{ "code": 200, "message": "反馈成功" }
```

### 3.6 删除对话

```
DELETE /api/v1/chat/{conversation_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{ "code": 200, "message": "删除成功" }
```

---

## 四、文档模块 `/documents`

### 4.1 上传文档

```
POST /api/v1/documents/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Request (multipart/form-data):**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `file` | File | ✅ | 文件（≤100MB） |
| `knowledge_base_id` | int | ❌ | 同时加入知识库 |

**Response (201):**
```json
{
  "code": 201,
  "data": {
    "id": 100,
    "original_name": "考勤管理制度.pdf",
    "filename": "a1b2c3d4-考勤管理制度.pdf",
    "file_type": ".pdf",
    "file_size": 2048576,
    "status": "uploaded",
    "created_at": "2026-06-24T10:30:00Z"
  },
  "message": "上传成功，正在后台解析"
}
```

**支持的文件类型：**
`.pdf` `.doc` `.docx` `.xls` `.xlsx` `.ppt` `.pptx` `.md` `.txt` `.html` `.csv` `.png` `.jpg` `.jpeg`

### 4.2 文档列表

```
GET /api/v1/documents/?page=1&page_size=20&status=parsed&file_type=.pdf&keyword=考勤
Authorization: Bearer <token>
```

**Query Parameters:**
| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `page` | int | 1 | 页码 |
| `page_size` | int | 20 | 每页条数 |
| `status` | string | — | uploaded / parsing / parsed / failed |
| `file_type` | string | — | .pdf / .docx / .md 等 |
| `keyword` | string | — | 模糊搜索原始文件名 |
| `knowledge_base_id` | int | — | 按知识库过滤 |
| `sort_by` | string | created_at | created_at / file_size |
| `order` | string | desc | asc / desc |

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 100,
        "original_name": "考勤管理制度.pdf",
        "file_type": ".pdf",
        "file_size": 2048576,
        "status": "parsed",
        "chunk_count": 25,
        "uploader_name": "管理员",
        "kb_names": ["HR制度库"],
        "created_at": "2026-06-24T10:30:00Z",
        "updated_at": "2026-06-24T10:31:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20
  }
}
```

### 4.3 文档详情

```
GET /api/v1/documents/{document_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "id": 100,
    "original_name": "考勤管理制度.pdf",
    "filename": "a1b2c3d4-考勤管理制度.pdf",
    "file_type": ".pdf",
    "file_size": 2048576,
    "file_path": "documents/2026/06/a1b2c3d4-考勤管理制度.pdf",
    "status": "parsed",
    "chunk_count": 25,
    "error_message": null,
    "uploader_name": "管理员",
    "knowledge_bases": [
      { "id": 1, "name": "HR制度库" }
    ],
    "chunks_preview": [
      { "chunk_index": 0, "content_preview": "第一章 总则...", "vector_id": "chunk_12340" },
      { "chunk_index": 1, "content_preview": "第二章 考勤管理...", "vector_id": "chunk_12341" }
    ],
    "created_at": "2026-06-24T10:30:00Z",
    "updated_at": "2026-06-24T10:31:00Z"
  }
}
```

### 4.4 下载文档

```
GET /api/v1/documents/{document_id}/download
Authorization: Bearer <token>
```

**Response:** 文件流（`Content-Disposition: attachment`）

### 4.5 重新解析

```
POST /api/v1/documents/{document_id}/reparse
Authorization: Bearer <token>
```

**Response (200):**
```json
{ "code": 200, "message": "已提交重新解析任务" }
```

### 4.6 删除文档

```
DELETE /api/v1/documents/{document_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{ "code": 200, "message": "删除成功，已清理向量数据" }
```

> 删除文档会级联：① 删除 MinIO 文件 ② 删除向量库中所有关联向量 ③ 删除 document_chunks 记录 ④ 删除 kb_documents 关联 ⑤ 删除 document 记录

---

## 五、知识库模块 `/knowledge-bases`

### 5.1 创建知识库

```
POST /api/v1/knowledge-bases/
Authorization: Bearer <token>
```

**Request:**
```json
{
  "name": "HR制度库",
  "description": "人力资源相关制度与流程文档",
  "embedding_model": "BAAI/bge-m3",
  "is_public": false
}
```

**Response (201):**
```json
{
  "code": 201,
  "data": {
    "id": 1,
    "name": "HR制度库",
    "description": "人力资源相关制度与流程文档",
    "collection_name": "kb_hr_20260624_a1b2",
    "embedding_model": "BAAI/bge-m3",
    "is_public": false,
    "doc_count": 0,
    "chunk_count": 0,
    "created_at": "2026-06-24T11:00:00Z"
  }
}
```

### 5.2 知识库列表

```
GET /api/v1/knowledge-bases/?page=1&page_size=20&keyword=HR
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1,
        "name": "HR制度库",
        "description": "人力资源相关制度与流程文档",
        "embedding_model": "BAAI/bge-m3",
        "is_public": false,
        "doc_count": 15,
        "chunk_count": 380,
        "created_by_name": "管理员",
        "created_at": "2026-06-24T11:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20
  }
}
```

### 5.3 知识库详情

```
GET /api/v1/knowledge-bases/{kb_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "name": "HR制度库",
    "description": "人力资源相关制度与流程文档",
    "collection_name": "kb_hr_20260624_a1b2",
    "embedding_model": "BAAI/bge-m3",
    "is_public": false,
    "doc_count": 15,
    "chunk_count": 380,
    "documents": [
      { "id": 100, "original_name": "考勤管理制度.pdf", "chunk_count": 25 },
      { "id": 101, "original_name": "员工手册.docx", "chunk_count": 42 }
    ],
    "created_by_name": "管理员",
    "created_at": "2026-06-24T11:00:00Z",
    "updated_at": "2026-06-24T11:30:00Z"
  }
}
```

### 5.4 更新知识库

```
PUT /api/v1/knowledge-bases/{kb_id}
Authorization: Bearer <token>
```

**Request:**
```json
{
  "name": "HR制度库（2026版）",
  "description": "更新后的描述",
  "is_public": true
}
```

### 5.5 添加文档到知识库

```
POST /api/v1/knowledge-bases/{kb_id}/documents
Authorization: Bearer <token>
```

**Request:**
```json
{
  "document_ids": [100, 101, 102]
}
```

**Response (200):**
```json
{
  "code": 200,
  "data": { "added": 3, "skipped": 0, "failed": 0 },
  "message": "3个文档已加入知识库，正在后台向量化"
}
```

### 5.6 从知识库移除文档

```
DELETE /api/v1/knowledge-bases/{kb_id}/documents/{document_id}
Authorization: Bearer <token>
```

### 5.7 重建索引

```
POST /api/v1/knowledge-bases/{kb_id}/rebuild
Authorization: Bearer <token>
```

**Request (可选):**
```json
{
  "chunk_size": 500,
  "chunk_overlap": 50
}
```

**Response (200):**
```json
{
  "code": 200,
  "message": "索引重建任务已提交"
}
```

### 5.8 删除知识库

```
DELETE /api/v1/knowledge-bases/{kb_id}
Authorization: Bearer <token>
```

**Response (200):**
```json
{ "code": 200, "message": "知识库已删除，向量数据已清理" }
```

---

## 六、检索模块 `/retrieval`

### 6.1 文档检索

```
POST /api/v1/retrieval/search
Authorization: Bearer <token>
```

**Request:**
```json
{
  "query": "年假申请流程",
  "knowledge_base_ids": [1, 2],        // 可选，不填则检索全部
  "top_k": 5,
  "search_type": "hybrid",             // vector | keyword | hybrid
  "vector_weight": 0.7,                // 混合检索时向量权重
  "filter": {                          // 可选，元数据过滤
    "file_type": ".pdf",
    "date_from": "2026-01-01"
  }
}
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "results": [
      {
        "id": "chunk_12345",
        "document_id": 100,
        "document_name": "考勤管理制度.pdf",
        "chunk_index": 5,
        "content": "第三条 年假申请流程：员工应在OA系统提交年假申请...",
        "score": 0.95,
        "metadata": {
          "page": 3,
          "section": "年假管理",
          "file_type": ".pdf"
        }
      },
      {
        "id": "chunk_12346",
        "document_id": 101,
        "document_name": "员工手册.docx",
        "chunk_index": 18,
        "content": "员工每年享有5天带薪年假，工作满1年后可申请...",
        "score": 0.87,
        "metadata": {
          "page": 12,
          "section": "休假制度",
          "file_type": ".docx"
        }
      }
    ],
    "took_ms": 120
  }
}
```

---

## 七、系统模块 `/system`

### 7.1 系统统计

```
GET /api/v1/system/stats
Authorization: Bearer <token> (Admin only)
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "documents": { "total": 500, "parsed": 480, "parsing": 5, "failed": 15 },
    "chunks": { "total": 12000 },
    "knowledge_bases": { "total": 8 },
    "queries": { "today": 320, "this_week": 2100, "total": 15000 },
    "users": { "total": 50, "active_today": 25 },
    "tokens": { "today": 150000, "total": 5000000 },
    "storage": { "documents_size_mb": 2048, "vectors_size_mb": 512 }
  }
}
```

**Response (403 - 非管理员):**
```json
{ "code": 403, "message": "需要管理员权限" }
```

### 7.2 审计日志

```
GET /api/v1/system/audit-logs?page=1&page_size=50&action=query&user_id=1&date_from=2026-06-01&date_to=2026-06-30
Authorization: Bearer <token> (Admin only)
```

**Query Parameters:**

| 参数 | 类型 | 说明 |
|------|------|------|
| `page` | int | 页码 |
| `page_size` | int | 每页(≤100) |
| `user_id` | int | 用户ID过滤 |
| `action` | string | 操作类型: login/logout/query/upload/delete/create_kb/delete_kb/update_config |
| `resource` | string | 资源模糊匹配 |
| `date_from` | date | 开始日期 |
| `date_to` | date | 结束日期 |

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 5001,
        "user_id": 1,
        "username": "admin",
        "action": "query",
        "resource": "HR制度库",
        "detail": { "query": "年假申请流程", "model": "deepseek-chat", "took_ms": 2150 },
        "ip_address": "192.168.1.100",
        "created_at": "2026-06-24T10:14:20Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 50
  }
}
```

### 7.3 获取系统配置

```
GET /api/v1/system/configs
Authorization: Bearer <token> (Admin only)
```

### 7.4 更新系统配置

```
PUT /api/v1/system/configs/{key}
Authorization: Bearer <token> (Admin only)
```

**Request:**
```json
{
  "value": "800"
}
```

---

## 八、用户管理 `/users`

> 管理员专属接口

### 8.1 用户列表

```
GET /api/v1/users/?page=1&page_size=20&role=user&is_active=true
Authorization: Bearer <token> (Admin only)
```

**Response (200):**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 2,
        "username": "zhangsan",
        "display_name": "张三",
        "email": "zhangsan@example.com",
        "role": "user",
        "is_active": true,
        "last_login": "2026-06-24T08:00:00Z",
        "created_at": "2026-06-10T00:00:00Z"
      }
    ],
    "total": 1
  }
}
```

### 8.2 创建用户

```
POST /api/v1/users/
Authorization: Bearer <token> (Admin only)
```

**Request:**
```json
{
  "username": "zhangsan",
  "password": "Temp@123",
  "display_name": "张三",
  "email": "zhangsan@example.com",
  "role": "user"
}
```

**Response (201):**
```json
{
  "code": 201,
  "data": { "id": 2, "username": "zhangsan", "display_name": "张三" }
}
```

### 8.3 更新用户

```
PUT /api/v1/users/{user_id}
Authorization: Bearer <token> (Admin only)
```

**Request:**
```json
{
  "role": "admin",
  "is_active": false
}
```

### 8.4 重置密码

```
PUT /api/v1/users/{user_id}/reset-password
Authorization: Bearer <token> (Admin only)
```

**Request:**
```json
{
  "new_password": "NewPass@789"
}
```

---

## 九、权限控制矩阵

| 接口 | admin | user | readonly |
|------|-------|------|----------|
| `POST /auth/login` | ✅ | ✅ | ✅ |
| `GET /auth/me` | ✅ | ✅ | ✅ |
| `POST /chat/` | ✅ | ✅ | ✅ |
| `POST /chat/{id}/messages` | ✅ | ✅ | ✅ |
| `POST /documents/upload` | ✅ | ✅ | ❌ |
| `DELETE /documents/{id}` | ✅ | 仅自己的 | ❌ |
| `POST /knowledge-bases/` | ✅ | 仅自己的 | ❌ |
| `DELETE /knowledge-bases/{id}` | ✅ | 仅自己的 | ❌ |
| `POST /retrieval/search` | ✅ | ✅ | ✅ |
| `GET /system/stats` | ✅ | ❌ | ❌ |
| `GET /system/audit-logs` | ✅ | ❌ | ❌ |
| `PUT /system/configs` | ✅ | ❌ | ❌ |
| `POST /users/` | ✅ | ❌ | ❌ |
| `PUT /users/{id}` | ✅ | ❌ | ❌ |

---

## 十、OpenAPI Schema

项目启动后可访问自动生成的文档：

- **Swagger UI**: `http://localhost:8000/api/v1/docs`
- **ReDoc**: `http://localhost:8000/api/v1/redoc`

---

> 📅 创建日期：2026-06-24  
> 📝 版本：v0.4 - API 设计阶段
