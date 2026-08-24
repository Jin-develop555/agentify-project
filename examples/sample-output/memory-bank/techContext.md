# 技术环境（techContext）

> 最后更新：2026-08-25
> 技术栈、运行环境、约束与依赖。

## 运行环境

- 操作系统：Windows / macOS / Linux 均可
- 包管理器：pnpm（≥ 9）
- 运行时版本：Node ≥ 20（package.json engines 声明）

## 技术栈与依赖

- 语言：JavaScript（CommonJS）
- 框架：Express 5
- 关键依赖：better-sqlite3（存储）、Vitest（测试）、ESLint + Prettier（质量）

## 构建与测试

- 构建：无构建步骤，直接运行源码
- 测试：`pnpm test`（Vitest，tests/ 目录）

## 约束

- 不引入 ORM；SQL 统一写在 db/ 层
- 提交遵循 Conventional Commits
