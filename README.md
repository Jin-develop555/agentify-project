# agentify-project

**Turn any existing project into an agent-friendly workspace — one refactor, then every new session hot-starts with ~3k tokens instead of re-exploring the whole codebase.**

[![Version](https://img.shields.io/badge/version-0.1.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 中文版见下方 [中文说明](#中文说明)

---

## The Problem

Every time an AI coding agent starts a new session on your project, it burns hundreds of thousands of tokens rediscovering the same things: what the project is, how to build it, what conventions to follow, what was done last time.

## The Solution

`agentify-project` is an **Agent Skill** that performs a one-time, lightweight refactor of your project's *context layer*. It explores your project (without reading every file — that would defeat the purpose), then generates:

| Generated file | Line budget | Purpose |
|---|---|---|
| `AGENTS.md` | ≤ 200 | Project overview, real commands, conventions, **session opening/closing protocols** |
| `memory-bank/projectbrief.md` | ≤ 80 | What the project is and its scope |
| `memory-bank/productContext.md` | ≤ 80 | Why the project exists |
| `memory-bank/activeContext.md` | ≤ 80 | Current focus, recent changes, next steps (updated every session) |
| `memory-bank/systemPatterns.md` | ≤ 80 | Architecture, key design decisions, known pitfalls |
| `memory-bank/techContext.md` | ≤ 80 | Tech stack, environment, constraints |
| `memory-bank/progress.md` | ≤ 80 | Milestones, todos, known issues |

After that, every new session reads only **3 files at opening** (`AGENTS.md` + `activeContext.md` + `progress.md`) — roughly 3k tokens — and gets to work. In-progress work is handed over via a self-destructing `HANDOFF.md` created by the closing protocol.

### Design principles

- **Facts only, never hallucinated**: every command, stack item and directory description must come from what the skill actually saw. Unknowns are marked "to be filled by user", never invented.
- **Deterministic validation**: output quality is checked by a real script (`scripts/validate.py`), not by LLM self-review.
- **Safe by default**: credential files (`.env`, keys, tokens…) are on a hard no-read list; your existing files are never overwritten — an upgrade path with proposal-then-confirm flow handles projects that already have an `AGENTS.md`.
- **Tool-agnostic**: optional adapter step appends pointers so the opening protocol also triggers in tools that don't natively read `AGENTS.md` (Claude Code, Cline, Gemini CLI, Aider, …). Append-only, never rewrite.
- **Language-adaptive**: output follows your project's primary language (fixed English translations are used for key fields so validation keeps working).

## Installation

Copy the `agentify-project` folder into your agent's skill directory. Examples:

| Tool | Skill location |
|---|---|
| Qoder | `~/.qoder/skills/` (global) or `<project>/.qoder/skills/` (per-project) |
| Claude Code | `~/.claude/skills/` |
| Codex / other Agent Skills-compatible tools | their respective skills directory |

Any tool implementing the [Agent Skills](https://agentskills.io) standard can load it — the skill is a plain folder with a `SKILL.md`.

## Usage

Open your target project in your agent and say something like:

> Agentify this project. / 对这个项目做智能体化改造。

The skill will: confirm the target directory → check for existing `AGENTS.md` (upgrade mode if found) → lightweight exploration → generate `AGENTS.md` + memory bank → run `validate.py` → optional tool adapters → optional hot-start acceptance test → delivery report.

Manual validation of any generated output:

```bash
python scripts/validate.py /path/to/target/project
```

See [`examples/`](examples/) for a full sanitized sample of generated artifacts, including the validator output.

## Repository structure

```text
├── SKILL.md               # Main workflow (read by the agent)
├── templates/             # AGENTS.md / HANDOFF.md / memory-bank templates
├── references/            # Upgrade mode & tool-adapter procedures (loaded on demand)
├── scripts/validate.py    # Deterministic output validation
├── examples/              # Sanitized example of generated artifacts
├── CHANGELOG.md           # Version history
└── LICENSE                # MIT
```

## License

[MIT](LICENSE)

---

<a id="中文说明"></a>

## 中文说明

**把任意现有项目改造成"Agent 热启动"工作区：改造一次，此后每个新会话用约 3k token 的固定上下文即可开工，替代每次数十万 token 的全量浏览。**

### 痛点

每个新会话里，AI 编码工具都要花大量 token 重新搞清楚同一件事：项目是什么、怎么构建、有哪些规范、上次做到哪了。

### 方案

`agentify-project` 是一个 Agent Skill，对项目的*上下文层*做一次轻量改造：只读必要文件（禁止全量浏览），然后生成 `AGENTS.md`（≤200 行，含会话开场/收尾协议）与 `memory-bank` 六件套（每个 ≤80 行）。此后每个新会话开场只读三份文件（AGENTS.md + activeContext + progress，约 3k token）；在途工作由收尾协议创建、完工后自动删除的 `HANDOFF.md` 交接。

### 设计原则

- **只讲事实**：命令、技术栈、目录描述全部来自真实探索，未知项标注"待用户补充"，禁止编造。
- **确定性校验**：产物质量由 `scripts/validate.py` 脚本把关，不靠 LLM 自查。
- **默认安全**：凭证类文件硬性禁读；不覆盖用户已有文件，已有 `AGENTS.md` 的项目走"提案-确认"升级模式。
- **工具无关**：可选适配步骤为不原生读取 AGENTS.md 的工具（Claude Code、Cline、Gemini CLI、Aider 等）追加指针，只追加、不重写。
- **语言自适应**：产物跟随项目主语言，关键字段使用固定译名以保证校验脚本可识别。

### 安装

把 `agentify-project` 文件夹复制进你所用工具的 skill 目录，例如 Qoder 的 `~/.qoder/skills/`、Claude Code 的 `~/.claude/skills/`。任何实现了 [Agent Skills](https://agentskills.io) 标准的工具都可以加载。

### 使用

在目标项目中对 Agent 说："对这个项目做智能体化改造"（或 "Agentify this project"）。技能会依次完成：确认目标目录 → 检查已有产物（有则走升级模式）→ 轻量探索 → 生成产物 → 脚本校验 → 可选工具适配 → 可选热启动验收 → 交付报告。

手动校验产物：`python scripts/validate.py <目标目录>`。完整的脱敏示例产物见 [`examples/`](examples/)。

### 许可证

[MIT](LICENSE)
