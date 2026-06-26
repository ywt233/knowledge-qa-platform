# 启动指南

## 前置条件

| 服务 | 说明 |
|------|------|
| MySQL 8.0+ | 数据库 `knowledge_qa` 已创建 |
| Redis | 端口 6379 |
| Ollama | 模型 `qwen3-embedding:0.6b` 已拉取 |
| Python 3.11 | Conda 环境 `knowledge_qa_system` |
| Node.js 18+ | 前端依赖 |

---

## 启动步骤

### 1. MySQL

```bash
# 确保已创建数据库
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS knowledge_qa CHARSET utf8mb4"
```

### 2. Redis（Docker）

```bash
docker start redis
# 如果没有：docker run -d --name redis -p 6379:6379 redis:7-alpine
```

### 3. Ollama

确保 Ollama 在后台运行，模型已加载。

### 4. 配置

编辑 `backend/.env`：DB_PASSWORD、DEEP_SEEK_API_KEY 等。

### 5. 安装依赖

```bash
cd backend
pip install -r requirements.txt

cd ../frontend
npm install
```

### 6. 启动后端（终端 1）

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. 启动 Celery（终端 2）

```bash
cd backend
celery -A app.tasks.celery_app worker -l info -P solo
```

### 8. 启动前端（终端 3）

```bash
cd frontend
npm run dev
```

---

## 验证

| 地址 | 说明 |
|------|------|
| http://localhost:8000/api/v1/docs | 后端 API 文档 |
| http://localhost:3000 | 前端页面 |

登录：`admin / 123456`
