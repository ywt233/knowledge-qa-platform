# 数据库表结构设计

> 企业级知识库问答平台 - MySQL 8.0+ 数据库设计

---

## 一、设计规范

| 规范项 | 说明 |
|--------|------|
| 字符集 | `utf8mb4` — 支持 emoji 和生僻汉字 |
| 排序规则 | `utf8mb4_unicode_ci` |
| 存储引擎 | `InnoDB` — 支持事务、行锁、外键 |
| 时间字段 | 统一使用 `DATETIME`，存储 UTC 时间 |
| 主键策略 | 自增 `BIGINT`，业务 ID 用 UUID |
| 软删除 | 关键表用 `is_deleted` 标记 |
| 索引命名 | `idx_{表名}_{字段名}` 普通索引，`uk_{表名}_{字段名}` 唯一索引 |
| 外键 | 开发阶段使用，生产可按需去掉 |
| 分表 | 审计日志、消息按时间分表 |

---

## 二、ER 图

```
┌──────────────────┐       ┌──────────────────┐
│     users        │       │   audit_logs     │
├──────────────────┤       ├──────────────────┤
│ id (PK)          │◄──────│ user_id (FK)     │
│ username (UK)    │       │ action           │
│ email (UK)       │       │ resource         │
│ hashed_password  │       │ detail           │
│ display_name     │       │ ip_address       │
│ role             │       │ created_at       │
│ is_active        │       └──────────────────┘
│ avatar_url       │
│ last_login       │       ┌──────────────────┐
│ created_at       │       │ system_configs   │
│ updated_at       │       ├──────────────────┤
└──────┬───────────┘       │ id (PK)          │
       │                   │ key (UK)         │
       │ 1:N               │ value            │
       ▼                   │ description      │
┌──────────────────┐       │ updated_at       │
│  conversations   │       └──────────────────┘
├──────────────────┤
│ id (PK)          │       ┌──────────────────┐
│ title            │       │  documents       │
│ user_id (FK)     │       ├──────────────────┤
│ kb_id (FK)       │       │ id (PK)          │
│ model_name       │       │ filename         │
│ message_count    │       │ original_name    │
│ is_deleted       │       │ file_type        │
│ created_at       │       │ file_size        │
│ updated_at       │       │ file_path        │
└──────┬───────────┘       │ status (ENUM)    │
       │                   │ chunk_count      │
       │ 1:N               │ error_message    │
       ▼                   │ uploader_id (FK) │
┌──────────────────┐       │ created_at       │
│    messages      │       │ updated_at       │
├──────────────────┤       └──────┬───────────┘
│ id (PK)          │              │
│ conversation_id  │              │ 1:N
│ role             │              ▼
│ content          │       ┌──────────────────┐
│ references_ (JSON│       │ document_chunks  │
│ token_usage (JSON│       ├──────────────────┤
│ feedback         │       │ id (PK)          │
│ created_at       │       │ document_id (FK) │
└──────────────────┘       │ chunk_index      │
                           │ content          │
┌──────────────────┐       │ metadata_ (JSON) │
│ knowledge_bases  │       │ vector_id        │
├──────────────────┤       │ created_at       │
│ id (PK)          │       └──────────────────┘
│ name (UK)        │
│ description      │       ┌──────────────────┐
│ collection_name  │       │  kb_documents    │
│ doc_count        │       ├──────────────────┤
│ chunk_count      │       │ id (PK)          │
│ embedding_model  │       │ kb_id (FK)       │
│ is_public        │       │ document_id (FK) │
│ created_by (FK)  │       │ added_at         │
│ created_at       │       └──────────────────┘
│ updated_at       │
└──────────────────┘
```

## 三、完整表结构

### 3.1 users — 用户表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 用户ID |
| `username` | `VARCHAR(50)` | NOT NULL, UNIQUE | 登录名 |
| `email` | `VARCHAR(100)` | NOT NULL, UNIQUE | 邮箱 |
| `hashed_password` | `VARCHAR(255)` | NOT NULL | bcrypt 哈希密码 |
| `display_name` | `VARCHAR(50)` | NOT NULL | 显示名称 |
| `role` | `ENUM('admin','user','readonly')` | NOT NULL, DEFAULT 'user' | 角色 |
| `is_active` | `TINYINT(1)` | NOT NULL, DEFAULT 1 | 是否启用 |
| `avatar_url` | `VARCHAR(500)` | NULL | 头像URL |
| `last_login` | `DATETIME` | NULL | 最后登录时间 |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE | 更新时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `uk_users_username` | `username` | 唯一 |
| `uk_users_email` | `email` | 唯一 |
| `idx_users_role_is_active` | `role, is_active` | 联合 |

```sql
CREATE TABLE `users` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `username` VARCHAR(50) NOT NULL,
    `email` VARCHAR(100) NOT NULL,
    `hashed_password` VARCHAR(255) NOT NULL,
    `display_name` VARCHAR(50) NOT NULL,
    `role` ENUM('admin','user','readonly') NOT NULL DEFAULT 'user',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `avatar_url` VARCHAR(500) NULL,
    `last_login` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_users_username` (`username`),
    UNIQUE KEY `uk_users_email` (`email`),
    KEY `idx_users_role_is_active` (`role`, `is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.2 documents — 文档表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 文档ID |
| `filename` | `VARCHAR(255)` | NOT NULL | 存储文件名(UUID) |
| `original_name` | `VARCHAR(255)` | NOT NULL | 原始文件名 |
| `file_type` | `VARCHAR(20)` | NOT NULL | 扩展名(.pdf/.docx) |
| `file_size` | `BIGINT UNSIGNED` | NOT NULL, DEFAULT 0 | 字节数 |
| `file_path` | `VARCHAR(500)` | NOT NULL | MinIO 对象路径 |
| `status` | `ENUM('uploaded','parsing','parsed','failed')` | NOT NULL, DEFAULT 'uploaded' | 处理状态 |
| `chunk_count` | `INT UNSIGNED` | NOT NULL, DEFAULT 0 | 切片数量 |
| `error_message` | `TEXT` | NULL | 解析失败原因 |
| `uploader_id` | `BIGINT UNSIGNED` | NOT NULL | 上传者ID |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE | 更新时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `idx_documents_status` | `status` | 普通 |
| `idx_documents_uploader` | `uploader_id` | 普通 |
| `idx_documents_file_type` | `file_type` | 普通 |
| `idx_documents_created` | `created_at` | 普通 |

```sql
CREATE TABLE `documents` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `filename` VARCHAR(255) NOT NULL,
    `original_name` VARCHAR(255) NOT NULL,
    `file_type` VARCHAR(20) NOT NULL,
    `file_size` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `file_path` VARCHAR(500) NOT NULL,
    `status` ENUM('uploaded','parsing','parsed','failed') NOT NULL DEFAULT 'uploaded',
    `chunk_count` INT UNSIGNED NOT NULL DEFAULT 0,
    `error_message` TEXT NULL,
    `uploader_id` BIGINT UNSIGNED NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_documents_status` (`status`),
    KEY `idx_documents_uploader` (`uploader_id`),
    KEY `idx_documents_file_type` (`file_type`),
    KEY `idx_documents_created` (`created_at`),
    CONSTRAINT `fk_documents_uploader` FOREIGN KEY (`uploader_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.3 document_chunks — 文档切片表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 切片ID |
| `document_id` | `BIGINT UNSIGNED` | NOT NULL | 所属文档ID |
| `chunk_index` | `INT UNSIGNED` | NOT NULL | 切片序号(从0起) |
| `content` | `MEDIUMTEXT` | NOT NULL | 切片文本内容 |
| `metadata_` | `JSON` | NULL | 元数据(page/section/title) |
| `vector_id` | `VARCHAR(100)` | NULL | 向量库中对应的ID |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `idx_chunks_document` | `document_id` | 普通 |
| `idx_chunks_vector` | `vector_id` | 普通 |

```sql
CREATE TABLE `document_chunks` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT UNSIGNED NOT NULL,
    `chunk_index` INT UNSIGNED NOT NULL,
    `content` MEDIUMTEXT NOT NULL,
    `metadata_` JSON NULL,
    `vector_id` VARCHAR(100) NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_chunks_document` (`document_id`),
    KEY `idx_chunks_vector` (`vector_id`),
    CONSTRAINT `fk_chunks_document` FOREIGN KEY (`document_id`) REFERENCES `documents` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.4 knowledge_bases — 知识库表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 知识库ID |
| `name` | `VARCHAR(100)` | NOT NULL, UNIQUE | 名称 |
| `description` | `TEXT` | NULL | 描述 |
| `collection_name` | `VARCHAR(100)` | NOT NULL, UNIQUE | 向量库集合名 |
| `doc_count` | `INT UNSIGNED` | NOT NULL, DEFAULT 0 | 文档数量 |
| `chunk_count` | `INT UNSIGNED` | NOT NULL, DEFAULT 0 | 切片总数 |
| `embedding_model` | `VARCHAR(100)` | NOT NULL, DEFAULT 'BAAI/bge-m3' | 嵌入模型 |
| `is_public` | `TINYINT(1)` | NOT NULL, DEFAULT 0 | 是否公开 |
| `created_by` | `BIGINT UNSIGNED` | NOT NULL | 创建者ID |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE | 更新时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `uk_kb_name` | `name` | 唯一 |
| `uk_kb_collection` | `collection_name` | 唯一 |
| `idx_kb_created_by` | `created_by` | 普通 |

```sql
CREATE TABLE `knowledge_bases` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL,
    `description` TEXT NULL,
    `collection_name` VARCHAR(100) NOT NULL,
    `doc_count` INT UNSIGNED NOT NULL DEFAULT 0,
    `chunk_count` INT UNSIGNED NOT NULL DEFAULT 0,
    `embedding_model` VARCHAR(100) NOT NULL DEFAULT 'BAAI/bge-m3',
    `is_public` TINYINT(1) NOT NULL DEFAULT 0,
    `created_by` BIGINT UNSIGNED NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_kb_name` (`name`),
    UNIQUE KEY `uk_kb_collection` (`collection_name`),
    KEY `idx_kb_created_by` (`created_by`),
    CONSTRAINT `fk_kb_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.5 kb_documents — 知识库-文档关联表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 关联ID |
| `kb_id` | `BIGINT UNSIGNED` | NOT NULL | 知识库ID |
| `document_id` | `BIGINT UNSIGNED` | NOT NULL | 文档ID |
| `added_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 添加时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `uk_kb_doc` | `kb_id, document_id` | 唯一联合 (防重复) |
| `idx_kb_doc_doc` | `document_id` | 普通 |

```sql
CREATE TABLE `kb_documents` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `kb_id` BIGINT UNSIGNED NOT NULL,
    `document_id` BIGINT UNSIGNED NOT NULL,
    `added_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_kb_doc` (`kb_id`, `document_id`),
    KEY `idx_kb_doc_doc` (`document_id`),
    CONSTRAINT `fk_kb_doc_kb` FOREIGN KEY (`kb_id`) REFERENCES `knowledge_bases` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_kb_doc_doc` FOREIGN KEY (`document_id`) REFERENCES `documents` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.6 conversations — 对话表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 对话ID |
| `title` | `VARCHAR(200)` | NOT NULL | 对话标题(首条消息截取) |
| `user_id` | `BIGINT UNSIGNED` | NOT NULL | 用户ID |
| `kb_id` | `BIGINT UNSIGNED` | NULL | 关联知识库 |
| `model_name` | `VARCHAR(50)` | NULL | 使用的模型 |
| `message_count` | `INT UNSIGNED` | NOT NULL, DEFAULT 0 | 消息数量 |
| `is_deleted` | `TINYINT(1)` | NOT NULL, DEFAULT 0 | 软删除 |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE | 更新时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `idx_conv_user` | `user_id, is_deleted` | 普通联合 |
| `idx_conv_updated` | `updated_at` | 普通 |

```sql
CREATE TABLE `conversations` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `title` VARCHAR(200) NOT NULL,
    `user_id` BIGINT UNSIGNED NOT NULL,
    `kb_id` BIGINT UNSIGNED NULL,
    `model_name` VARCHAR(50) NULL,
    `message_count` INT UNSIGNED NOT NULL DEFAULT 0,
    `is_deleted` TINYINT(1) NOT NULL DEFAULT 0,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_conv_user` (`user_id`, `is_deleted`),
    KEY `idx_conv_updated` (`updated_at`),
    CONSTRAINT `fk_conv_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_conv_kb` FOREIGN KEY (`kb_id`) REFERENCES `knowledge_bases` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.7 messages — 消息表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 消息ID |
| `conversation_id` | `BIGINT UNSIGNED` | NOT NULL | 所属对话ID |
| `role` | `ENUM('user','assistant','system')` | NOT NULL | 角色 |
| `content` | `MEDIUMTEXT` | NOT NULL | 消息内容 |
| `references_` | `JSON` | NULL | 引用来源 |
| `token_usage` | `JSON` | NULL | Token用量(prompt+completion) |
| `feedback` | `ENUM('like','dislike')` | NULL | 用户反馈 |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 创建时间 |

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `idx_msg_conv` | `conversation_id, created_at` | 联合 (按时间序查询) |
| `idx_msg_feedback` | `feedback` | 普通 |

```sql
CREATE TABLE `messages` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `conversation_id` BIGINT UNSIGNED NOT NULL,
    `role` ENUM('user','assistant','system') NOT NULL,
    `content` MEDIUMTEXT NOT NULL,
    `references_` JSON NULL,
    `token_usage` JSON NULL,
    `feedback` ENUM('like','dislike') NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_msg_conv` (`conversation_id`, `created_at`),
    KEY `idx_msg_feedback` (`feedback`),
    CONSTRAINT `fk_msg_conv` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 3.8 audit_logs — 审计日志表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 日志ID |
| `user_id` | `BIGINT UNSIGNED` | NULL | 用户ID(未登录可空) |
| `username` | `VARCHAR(50)` | NULL | 用户名 |
| `action` | `VARCHAR(50)` | NOT NULL | 操作类型 |
| `resource` | `VARCHAR(100)` | NULL | 操作资源 |
| `detail` | `JSON` | NULL | 详细信息 |
| `ip_address` | `VARCHAR(45)` | NULL | IP地址(IPv6兼容) |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 操作时间 |

**action 枚举值：** `login` | `logout` | `query` | `upload` | `delete` | `create_kb` | `delete_kb` | `update_config`

**索引：**

| 索引名 | 字段 | 类型 |
|--------|------|------|
| `PRIMARY` | `id` | 主键 |
| `idx_audit_user` | `user_id, created_at` | 联合 |
| `idx_audit_action` | `action, created_at` | 联合 |
| `idx_audit_created` | `created_at` | 普通 (用于按时间清理) |

```sql
CREATE TABLE `audit_logs` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `user_id` BIGINT UNSIGNED NULL,
    `username` VARCHAR(50) NULL,
    `action` VARCHAR(50) NOT NULL,
    `resource` VARCHAR(100) NULL,
    `detail` JSON NULL,
    `ip_address` VARCHAR(45) NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_audit_user` (`user_id`, `created_at`),
    KEY `idx_audit_action` (`action`, `created_at`),
    KEY `idx_audit_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

**分表策略（大流量时启用）：**

```sql
-- 按月分表示例
CREATE TABLE `audit_logs_202606` LIKE `audit_logs`;
CREATE TABLE `audit_logs_202607` LIKE `audit_logs`;
```

### 3.9 system_configs — 系统配置表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `BIGINT UNSIGNED` | PK, AUTO_INCREMENT | 配置ID |
| `key` | `VARCHAR(100)` | NOT NULL, UNIQUE | 配置键 |
| `value` | `TEXT` | NULL | 配置值 |
| `description` | `VARCHAR(255)` | NULL | 配置说明 |
| `updated_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE | 更新时间 |

```sql
CREATE TABLE `system_configs` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    `key` VARCHAR(100) NOT NULL,
    `value` TEXT NULL,
    `description` VARCHAR(255) NULL,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_config_key` (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 初始配置
INSERT INTO `system_configs` (`key`, `value`, `description`) VALUES
('default_model', 'deepseek-chat', '默认LLM模型'),
('chunk_size', '500', '文档切片大小'),
('chunk_overlap', '50', '切片重叠字符数'),
('retrieval_top_k', '10', '检索候选数'),
('rerank_top_k', '5', '重排序返回数'),
('hybrid_search_weight', '0.7', '混合检索向量权重'),
('max_upload_size_mb', '100', '最大上传文件大小(MB)');
```

---

## 四、完整 DDL 执行顺序

```sql
-- 1. 创建数据库
CREATE DATABASE IF NOT EXISTS `knowledge_qa`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `knowledge_qa`;

-- 2. 执行建表 (按依赖顺序)
-- users (无依赖)
-- documents (依赖 users)
-- document_chunks (依赖 documents)
-- knowledge_bases (依赖 users)
-- kb_documents (依赖 knowledge_bases, documents)
-- conversations (依赖 users, knowledge_bases)
-- messages (依赖 conversations)
-- audit_logs (无依赖)
-- system_configs (无依赖)
```

---

## 五、数据迁移（Alembic）

项目使用 Alembic 管理数据库迁移：

```bash
# 初始化 (仅首次)
cd backend
alembic init migrations

# 配置 alembic.ini → 指向 MySQL
# sqlalchemy.url = mysql+aiomysql://root:@127.0.0.1:3306/knowledge_qa

# 自动生成迁移脚本
alembic revision --autogenerate -m "init: create all tables"

# 执行迁移
alembic upgrade head

# 回滚
alembic downgrade -1
```

---

## 六、表大小预估

| 表名 | 日均增量 | 一年后预估 | 备注 |
|------|----------|------------|------|
| users | ~5 条 | ~2K | 企业用户有限 |
| documents | ~50 条 | ~18K | 每个约 10-50 chunks |
| document_chunks | ~1000 条 | ~365K | 主要增长点 |
| knowledge_bases | ~1 条 | ~365 | 知识库数量少 |
| kb_documents | ~50 条 | ~18K | 与文档增量同步 |
| conversations | ~100 条 | ~36K | 平均每用户 5 次/天 |
| messages | ~500 条 | ~182K | 每对话约 5 轮 |
| audit_logs | ~200 条 | ~73K | 每操作记一条 |
| system_configs | <1 条 | ~50 | 几乎不增长 |

**1年总数据量预估：约 70 万条记录，单表最大 ~36万，MySQL 单表轻松支撑，无需分表。**

---

> 📅 创建日期：2026-06-24  
> 📝 版本：v0.3 - 数据库设计阶段
