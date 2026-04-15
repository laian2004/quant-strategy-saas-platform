# TODO - 量化策略SaaS平台

## P0 基础结构
- [x] FastAPI + SQLAlchemy + JWT
- [x] 策略管理、回测提交与报告 API
- [x] Celery 任务框架与 fallback 逻辑
- [x] React UI（策略、编辑器、回测、报告）
- [x] CI 与 Terraform 模板

## P1 构建与联调
- [ ] 前端依赖安装并通过 `npm run build`
- [x] 后端 Python 语法编译通过（compileall）
- [ ] 本地数据库迁移与端到端回测验证

## P2 功能增强
- [ ] 回测数据改为真实历史行情数据源
- [ ] 策略执行沙箱增强（资源限制、安全策略）
- [ ] 报告指标补充（Calmar、Sortino、分年度）

## P3 交付
- [ ] pytest 覆盖核心 API 与任务链路
- [ ] 云端部署参数化（workspace/environment）
