# 示例：notes-api 的改造产物

> 本目录是**虚构项目 `notes-api`**（一个 Node.js 笔记 REST API）被本技能改造后的完整产物快照，用于展示改造结果长什么样。所有内容已脱敏，不代表任何真实项目。

## 背景设定

- 改造前：新会话每次都让 Agent 全量浏览 `src/` 与配置文件，开场上下文消耗约 8 万 token。
- 改造后：开场只读三份文件（见下方校验输出），成本降到 3k token 量级。

## 目录

```text
sample-output/
├── AGENTS.md                # 生成物（含开场/收尾协议）
└── memory-bank/             # 六件套
    ├── projectbrief.md
    ├── productContext.md
    ├── activeContext.md
    ├── systemPatterns.md
    ├── techContext.md
    └── progress.md
```

## 校验结果

对 `sample-output/` 按 `scripts/validate.py` 的七项校验逻辑逐项核对（示例制作机器无 Python 环境，人工核对，未机器校验）：

```text
AGENTS.md: 86 行（≤ 200 ✓）
memory-bank/projectbrief.md: 23 行（≤ 80 ✓）
memory-bank/productContext.md: 17 行（≤ 80 ✓）
memory-bank/activeContext.md: 22 行（≤ 80 ✓）
memory-bank/systemPatterns.md: 21 行（≤ 80 ✓）
memory-bank/techContext.md: 26 行（≤ 80 ✓）
memory-bank/progress.md: 21 行（≤ 80 ✓）
HANDOFF.md: 不存在（可选文件，无在途工作时正常）

校验项结果：
  1. 文件齐全性（AGENTS.md + 六件套）           ✓ 无错误
  2. 行数上限                                      ✓ 无错误
  3. 占位符残留（全文无 {{…}}）                    ✓ 无错误，无警告
  4. 「最后更新」字段（六个记忆文件均有）         ✓ 无警告
  5. 开场/收尾协议章节（AGENTS.md）                ✓ 无警告
  6. HANDOFF.md 三字段结构                        不适用（文件不存在）
  7. 热启动成本估算：开场三文件约 4.2k 字符，约 3.6k token

校验通过：0 项错误，0 项警告。
```

## 热启动验收三问（模拟零上下文会话）

1. **项目技术栈是什么？** → Node 20 + Express 5 + SQLite（better-sqlite3），pnpm 管理，来源：AGENTS.md 项目概览。
2. **当前焦点是什么？** → 智能体化改造刚完成，等待首个任务，来源：activeContext.md。
3. **下一步是什么？** → 候选：配置忽略清单（已有 .gitignore 覆盖）、验证热启动效果，来源：activeContext.md 与 progress.md 待办。
