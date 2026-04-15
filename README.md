# QuantSaaS - 量化策略研发平台

全栈量化策略 SaaS 平台，支持在线编写 Python 策略代码、A 股日线回测执行、绩效分析与报告查看。

## 技术栈

- **后端**: Python FastAPI + SQLAlchemy + Celery + Redis + AkShare
- **前端**: React + TypeScript + Ant Design + Monaco Editor + ECharts
- **部署**: Docker + GitHub Actions + Vercel + Render/Railway + Postgres + Redis

## 当前版本亮点

- 支持 **A 股单标的日线回测**
- 使用 **AkShare** 获取真实历史行情
- 使用 **子进程沙箱** 执行用户 Python 策略
- 自动记录回测状态：`pending -> running -> completed / failed`
- 报告页展示标的、区间、数据点、失败原因、权益曲线与价格走势
- 默认提供 `demo / demo123456` 演示账号与两套示例策略

## 快速开始

### 后端
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 前端
```bash
cd frontend
npm install
npm run dev
```

### 环境变量

- 后端示例配置见 [backend/.env.example](backend/.env.example)
- 前端示例配置见 [frontend/.env.example](frontend/.env.example)

生产环境最少需要配置：

- `DATABASE_URL`
- `REDIS_URL`
- `FRONTEND_ORIGIN`
- `EXECUTION_TIMEOUT_SECONDS`
- `EXECUTION_MEMORY_MB`
- `VITE_API_BASE_URL`

### Docker Compose
```bash
docker-compose up --build
```

## 功能

- 用户注册登录 (JWT)
- 策略在线编辑 (Monaco Editor, Python语法高亮)
- 策略模板市场 (均线交叉、动量策略)
- A 股真实历史数据接入 (AkShare)
- 异步回测执行 (Celery + Redis, 无 Redis 时同步 fallback)
- 子进程沙箱执行与 AST 语法限制
- 回测报告 (收益曲线、Sharpe / Sortino / Calmar、最大回撤、失败原因等)
- 深色Dashboard主题UI

## 上线建议

- 前端部署到 Vercel，并设置 `VITE_API_BASE_URL`
- 后端 API 部署到 Render 或 Railway
- Worker 独立部署 Celery 服务
- 数据库切换到 Postgres
- 队列切换到 Redis
- CORS 通过 `FRONTEND_ORIGIN` 明确收口

仓库内已经提供：

- [render.yaml](render.yaml)
- [frontend/vercel.json](frontend/vercel.json)
- [docs/deployment.md](docs/deployment.md)
- [scripts/e2e_smoke.py](scripts/e2e_smoke.py)

## 脚本命令

```bash
./scripts/setup.sh
./scripts/check.sh
./scripts/dev.sh
```
