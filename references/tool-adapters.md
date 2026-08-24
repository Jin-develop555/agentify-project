# 工具适配层操作细则

> AGENTS.md 并非所有编码工具都自动读取。本细则定义如何让开场协议在各类工具中生效：向用户实际使用的工具配置追加一条指向 AGENTS.md 的指针。核心原则：**只追加或新建，绝不重写用户已有内容；每次写入前向用户展示精确内容并征得同意。**

## 工具读取机制速查

| 工具 | 读取 AGENTS.md | 指针方案 |
|---|---|---|
| OpenAI Codex / Google Jules / Amp / Factory / opencode / Zed / Warp / Devin / Junie / VS Code / GitHub Copilot Coding Agent / Cursor / Windsurf / RooCode / Kilo Code | 原生支持（以 agents.md 官方生态列表为准，列表持续演进） | 无需处理 |
| Claude Code | 否，读 CLAUDE.md | CLAUDE.md 追加 `@AGENTS.md` 导入行 |
| Gemini CLI | 需配置 | .gemini/settings.json 设置 context.fileName |
| Aider | 需配置 | .aider.conf.yml 添加 `read: AGENTS.md` |
| Cline | 否，读 .clinerules | .clinerules 末尾追加指针小节 |

判定原则：**不确定某工具是否原生读取时，默认补指针**——指针无害，原生读取的工具遇到指针也只是多读一次 AGENTS.md。

## 第一步：检测用户实际使用的工具

1. 查看目标项目中的配置痕迹：`.cursor/`、`.cursorrules`、`.clinerules`、`CLAUDE.md`、`.claude/`、`.gemini/`、`.aider.conf.yml`、`.windsurf/` 等——存在说明该工具曾被用于本项目。痕迹只是参考。
2. 直接询问用户："你在这个项目上用哪些 AI 编码工具？"（当前执行环境本身也是一种）。
3. 仅对用户确认的工具做适配，不做全量适配。

## 第二步：征得同意后写入指针

### Claude Code（CLAUDE.md）

- 不存在 → 新建，内容一行：`@AGENTS.md`（Claude Code 官方文档支持的导入语法，可再附一行工具专属补充）。
- 已存在 → 在文件末尾追加一行 `@AGENTS.md`，不动其余内容。

### Cursor（.cursor/rules/）

新建 `.cursor/rules/agents-md-pointer.mdc`（新文件，不动已有规则）：

```markdown
---
description: 开工前先读 AGENTS.md
alwaysApply: true
---

每个会话开始时，先完整读取项目根目录的 AGENTS.md 并遵循其全部规范（含会话开场协议）。
```

### Cline（.clinerules）

不存在 → 新建；已存在 → 末尾追加：

```markdown
<!-- agentify-project pointer -->
## AGENTS.md 指针
每个任务开始时，先读取项目根目录 AGENTS.md 并遵循其开场协议与全部规范。
```

### Gemini CLI（.gemini/settings.json）

JSON 合并须保真：读取现有配置，合并 `"context": { "fileName": "AGENTS.md" }`，保留其余全部键值后写回；无该文件则新建最小配置。合并结果先展示给用户确认再写盘。

### Aider（.aider.conf.yml）

末尾追加一行：`read: AGENTS.md`。

## 写入纪律

- 写入前展示将追加的精确内容，征得同意后执行。
- 追加内容带来源注释（如 `<!-- agentify-project pointer -->`），便于日后识别与回滚。
- 不修改、不删除配置文件中的任何既有内容；JSON/YAML 合并必须保留原有全部键。
- 完成后在交付报告登记：已适配工具 + 指针文件路径；未适配的工具明确提示"热启动协议不会自动生效"。
