# AGENTS.md

本项目的 Agent 工作规范。所有新会话开工前必读本文件。

## 项目概览

- 项目性质：后端服务（笔记管理 REST API）
- 技术栈：Node 20 + Express 5 + SQLite（better-sqlite3）
- 运行环境：Windows / macOS / Linux 均可，pnpm ≥ 9，Node ≥ 20

## 会话开场协议（每个新会话必做）

1. 读本文件（AGENTS.md）。
2. 读 `memory-bank/activeContext.md` 与 `memory-bank/progress.md`，了解当前焦点与状态。
3. 若存在 `HANDOFF.md`，读它获取在途工作的交接信息。
4. 只在接到具体任务后，才按需读取其他文件——禁止全量浏览工作区。

## 会话收尾协议（结束前必做）

1. 更新 `memory-bank/activeContext.md`（当前焦点、近期变更、下一步）。
2. 更新 `memory-bank/progress.md`（里程碑与已知问题）。
3. 同步检查：本次会话是否改动了架构、技术栈或关键约定？
   - 改动架构或模式 → 同步更新 `memory-bank/systemPatterns.md`
   - 改动技术栈或环境 → 同步更新 `memory-bank/techContext.md`
   - 无变化 → 跳过。所有被更新过的记忆文件，须刷新头部「最后更新」日期。
4. HANDOFF.md 生命周期管理：
   - 存在未完成工作 → 写入或更新 `HANDOFF.md`，固定三字段结构：
     1. **正在进行的工作**：做什么、目标与必要上下文（两三句，不依赖本会话隐含信息）。
     2. **当前状态验证方式**：可执行的验证命令或检查步骤，证明进行到哪一步。
     3. **下个会话的确切指令**：逐条可独立执行的指令清单。
   - HANDOFF.md 记录的工作已全部完成 → 删除 `HANDOFF.md`，并在 `progress.md` 登记完成。
   - 禁止保留过期的 HANDOFF.md——开场协议会无条件读取它，过期内容会误导新会话。

## 目录结构

```text
notes-api/
├── src/
│   ├── routes/       # Express 路由，按资源分文件（notes.js、tags.js）
│   ├── services/     # 业务逻辑层，路由层不放业务逻辑
│   ├── db/           # SQLite 连接与迁移脚本
│   └── app.js        # 应用装配入口
├── tests/            # Vitest 单元与集成测试
├── data/             # SQLite 数据文件（已 gitignore）
├── package.json
└── vitest.config.js
```

## 常用命令

- 安装依赖：`pnpm install`
- 启动开发服务：`pnpm dev`
- 运行全部测试：`pnpm test`
- 代码检查：`pnpm lint`

## 代码 / 文档规范

- 语言：JavaScript（CommonJS），中文注释、英文标识符
- 风格：ESLint flat config + Prettier，2 空格、单引号、无分号
- 提交：Conventional Commits（feat / fix / chore 前缀）

## 记忆库维护规则

- `memory-bank/` 六个核心文件各有职责，不许混写：
  - `projectbrief.md` 项目地基（80 行以内）
  - `productContext.md` 项目存在的理由
  - `activeContext.md` 当前焦点（每个会话更新）
  - `systemPatterns.md` 架构与模式
  - `techContext.md` 技术栈与环境
  - `progress.md` 状态与里程碑
- 每个记忆文件头部维护「最后更新」日期，收尾时刷新。
- 单文件超过 80 行时，把细节拆到独立文档并从记忆库链接过去，按需读取。
- 更新时机：完成重要节点、方向变化、或用户明确要求时；禁止把记忆库当日志追加。

## 安全与红线

- 不删除、不覆盖用户已有的文件；修改前先读原文。
- 未经用户确认不执行任何破坏性操作（删除文件、重置、强推等）。
- 上传内容到外部服务前须征得用户同意。
- 引用事实必须来自真实检索结果，禁止编造来源与数据。
- 不读取、不记录任何凭证类文件（.env、密钥、token 等）的内容。

## 冲突处理

- 本文件与 memory-bank 内容冲突时，以 memory-bank 较新的状态为准（本文件偏静态规范）。
- 用户在对话中的明确指令优先级高于本文件的一切规则。
