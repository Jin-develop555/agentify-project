# 系统模式（systemPatterns）

> 最后更新：2026-08-25
> 项目自身的架构模式与关键设计决策。（Agent 记忆机制的规范见 AGENTS.md，此处不重复，80 行预算留给项目本体。）

## 项目架构

三层结构：`routes/`（HTTP 接入，只做参数校验与响应组装）→ `services/`（业务逻辑）→ `db/`（SQL 与迁移）。请求自路由进入，业务一律下沉到 services，数据库访问只经 db/ 封装。

## 关键设计决策

| 决策 | 理由 |
|---|---|
| SQLite（better-sqlite3）同步 API | 单进程本地场景，同步调用代码更简单、无连接池管理成本 |
| 迁移脚本手工编号（db/migrations/0001_*.sql） | 无 ORM，启动时按序补齐，简单可控 |
| CommonJS 而非 ESM | better-sqlite3 生态与现有代码一致，迁移成本高收益低 |

## 已知陷阱与失效模式

- `data/` 目录下的 SQLite 文件被占用时启动会报 SQLITE_BUSY——先确认没有其他进程在跑
- 全文检索走 LIKE 实现，数据量大时明显变慢（见 activeContext 待办）
