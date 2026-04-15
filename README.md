# QuantSaaS - 量化策略研发平台

全栈量化策略SaaS平台，支持在线编写Python策略代码、回测执行、绩效分析。

## 技术栈

- **后端**: Python FastAPI + SQLAlchemy + Celery + Redis
- **前端**: React + TypeScript + Ant Design + Monaco Editor + ECharts
- **部署**: Docker + GitHub Actions + AWS ECS (Terraform)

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

### Docker Compose
```bash
docker-compose up --build
```

## 功能

- 用户注册登录 (JWT)
- 策略在线编辑 (Monaco Editor, Python语法高亮)
- 策略模板市场 (均线交叉、动量策略)
- 异步回测执行 (Celery + Redis, 无Redis时同步fallback)
- 回测报告 (收益曲线、夏普比率、最大回撤等)
- 深色Dashboard主题UI

## 脚本命令

```bash
./scripts/setup.sh
./scripts/check.sh
./scripts/dev.sh
```
