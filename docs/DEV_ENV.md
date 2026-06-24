# 开发环境搭建指南

> 企业级知识库问答平台 - 本地开发环境配置

---

## 一、环境要求

| 工具 | 版本要求 | 用途 |
|------|----------|------|
| **Python** | 3.10+ | 后端开发 |
| **Node.js** | 18.x / 20.x LTS | 前端开发 |
| **pnpm** | 8.x+ (推荐) / npm 9.x+ | 前端包管理 |
| **MySQL** | 8.0+ | 业务数据库 |
| **Redis** | 7.x | 缓存 + Celery Broker |
| **MinIO** | latest | 对象存储 (可选，开发阶段可用本地文件) |
| **Git** | 2.x+ | 版本管理 |

> 💡 MinIO 和 Elasticsearch 在开发初期非必须，可后续接入。

---

## 二、后端环境搭建

### 2.1 创建 Python 虚拟环境

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活 (Windows)
venv\Scripts\activate

# 激活 (macOS/Linux)
source venv/bin/activate
```

### 2.2 安装依赖

```bash
pip install -r requirements.txt
```

### 2.3 配置环境变量

```bash
# 复制配置模板
cp .env .env.local

# 编辑 .env.local，修改以下必填项：
#   DB_PASSWORD      - MySQL 密码
#   LLM_DEFAULT_API_KEY - DeepSeek API Key
#   JWT_SECRET_KEY   - 随机字符串
```

### 2.4 初始化 MySQL 数据库

```sql
-- 登录 MySQL
mysql -u root -p

-- 创建数据库
CREATE DATABASE IF NOT EXISTS knowledge_qa
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

-- 创建用户 (可选)
CREATE USER IF NOT EXISTS 'kqa_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON knowledge_qa.* TO 'kqa_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 2.5 运行数据库迁移

```bash
# 初始化 Alembic (仅首次)
alembic init migrations

# 编辑 alembic.ini → 修改 sqlalchemy.url
# sqlalchemy.url = mysql+aiomysql://root:password@127.0.0.1:3306/knowledge_qa

# 生成迁移脚本
alembic revision --autogenerate -m "init: create all tables"

# 执行迁移
alembic upgrade head
```

### 2.6 安装和启动 Redis

```bash
# Windows (使用 WSL 或 Docker)
docker run -d --name redis -p 6379:6379 redis:7-alpine

# macOS
brew install redis && brew services start redis

# Linux
sudo apt install redis-server && sudo systemctl start redis
```

### 2.7 启动后端服务

```bash
# 终端 1: 启动 FastAPI (开发模式，热重载)
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 终端 2: 启动 Celery Worker (文档异步处理)
cd backend
celery -A app.tasks.celery_app worker --loglevel=info -Q document,index

# 终端 3: 启动 Celery Beat (定时任务，可选)
cd backend
celery -A app.tasks.celery_app beat --loglevel=info
```

### 2.8 验证

```bash
# 检查 API 是否正常
curl http://localhost:8000/api/v1/docs

# 浏览器打开 Swagger 文档
# http://localhost:8000/api/v1/docs
```

---

## 三、前端环境搭建

### 3.1 安装依赖

```bash
cd frontend

# 使用 pnpm (推荐)
pnpm install

# 或使用 npm
npm install
```

### 3.2 配置环境变量

创建 `frontend/.env.development`：

```env
VITE_APP_TITLE=知识库问答平台(开发)
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### 3.3 启动开发服务器

```bash
pnpm dev
# 浏览器打开 http://localhost:3000
```

### 3.4 验证

- 页面正常加载，侧边栏可切换
- API 代理正确转发到 `http://localhost:8000`
- 上传文档功能可用（依赖后端 MinIO 配置）

---

## 四、可选服务

### 4.1 MinIO (对象存储)

```bash
docker run -d --name minio \
  -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"

# 管理后台: http://localhost:9001
# 创建 Bucket: knowledge-docs
```

不启动 MinIO 时的降级方案：文件直接存本地 `backend/data/files/`。

### 4.2 ChromaDB (向量数据库)

无需额外部署，代码自动使用持久化模式：

```python
# 数据存储位置: backend/data/chromadb/
# 首次启动自动创建
```

### 4.3 Elasticsearch (BM25 检索)

```bash
docker run -d --name elasticsearch \
  -p 9200:9200 -p 9300:9300 \
  -e "discovery.type=single-node" \
  -e "xpack.security.enabled=false" \
  elasticsearch:8.12.0

# 验证
curl http://localhost:9200
```

> 不启动 ES 时，BM25 降级为内存中的简单 TF-IDF 实现。

### 4.4 Embedding 模型下载

首次运行时会自动下载 bge-m3 模型（约 2GB），也可手动预下载：

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"
```

---

## 五、DeepSeek API 配置

### 5.1 获取 API Key

1. 访问 [https://platform.deepseek.com](https://platform.deepseek.com)
2. 注册并进入「API Keys」页面
3. 创建 API Key，复制

### 5.2 配置到项目

```bash
# 编辑 backend/.env.local
LLM_DEFAULT_API_KEY=sk-your-deepseek-api-key
```

### 5.3 千问本地部署 (可选)

如有 GPU 服务器，使用 vLLM 部署千问：

```bash
# 在 GPU 服务器上
pip install vllm
vllm serve Qwen/Qwen3-235B-Instruct --port 8001 --tensor-parallel-size 4
```

然后在 `.env.local` 中配置：

```bash
LLM_LOCAL_BASE_URL=http://your-gpu-server:8001/v1
```

---

## 六、Docker 一键启动（推荐）

创建 `docker-compose.yml`：

```yaml
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: root123
      MYSQL_DATABASE: knowledge_qa
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - mysql
      - redis
      - minio
    environment:
      DB_HOST: mysql
      REDIS_HOST: redis
      MINIO_ENDPOINT: minio:9000
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  mysql_data:
  minio_data:
```

```bash
# 一键启动全部服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

---

## 七、常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| `ModuleNotFoundError: No module named 'xxx'` | 虚拟环境未激活 | `source venv/bin/activate` 或 `venv\Scripts\activate` |
| `Can't connect to MySQL` | MySQL 未启动或密码错误 | 检查 `.env.local` 配置，确保 MySQL 运行 |
| `Connection refused` (Redis) | Redis 未启动 | `docker start redis` 或启动本地 Redis |
| embedding 模型下载慢 | 网络问题 | 使用 `HF_ENDPOINT=https://hf-mirror.com` 镜像 |
| ChromaDB 报错 | 数据目录权限 | `mkdir -p backend/data/chromadb` |
| DeepSeek API 401 | API Key 无效 | 检查 `.env.local` 中的 `LLM_DEFAULT_API_KEY` |
| 前端代理 404 | Vite 代理未运行 | 确保后端 8000 端口已启动 |
| Celery 任务不执行 | Worker 未启动或队列不匹配 | 检查 `celery -A app.tasks.celery_app worker -Q document,index` |

---

> 📅 创建日期：2026-06-24  
> 📝 版本：v0.6 - 开发环境搭建
