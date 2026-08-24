---
name: "agentify-project"
description: "将现有项目智能体化改造：轻量探索项目后生成 AGENTS.md（含会话开场/收尾协议）与 memory-bank 六件套，实现新会话热启动、免全量浏览。当用户要求智能体化改造、生成 AGENTS.md、初始化记忆库、为项目配置 Agent 上下文时调用。"
---

# 项目智能体化改造（Agentify Project）

把任意现有项目改造成"Agent 热启动"工作区：改造一次之后，每个新会话用约 3k token 的固定上下文即可开工，替代每次数十万 token 的全量浏览。本 skill 落地三层上下文架构的前两层（静态说明层 + 结构化记忆层）。

## 本 skill 的文件结构

```text
agentify-project/
├── SKILL.md                       # 本文件：主流程
├── templates/
│   ├── AGENTS-template.md         # AGENTS.md 模板（占位符待填）
│   ├── HANDOFF-template.md        # HANDOFF.md 三字段结构模板（结构已内嵌于 AGENTS 模板，目标项目自包含）
│   └── memory-bank/               # 六个独立记忆文件模板（每文件一个，逐个读取）
├── references/
│   ├── upgrade-mode.md            # 升级模式操作细则（已有 AGENTS.md/memory-bank 时启用）
│   └── tool-adapters.md           # 工具适配层：各工具指针条目写法
└── scripts/
    └── validate.py                # 产物机器校验（第 5 步调用）
```

## 产出清单

| 文件 | 行数上限 | 作用 |
|---|---|---|
| `AGENTS.md` | 200 | 项目概览、常用命令、规范、会话开场/收尾协议（含 HANDOFF 生命周期） |
| `memory-bank/projectbrief.md` | 80 | 项目地基：定位、目标、范围 |
| `memory-bank/productContext.md` | 80 | 项目存在理由、解决什么问题 |
| `memory-bank/activeContext.md` | 80 | 当前焦点、近期变更、下一步（每会话更新） |
| `memory-bank/systemPatterns.md` | 80 | 项目自身架构、关键设计决策、已知陷阱（记忆机制规范归 AGENTS.md，不写入此文件） |
| `memory-bank/techContext.md` | 80 | 技术栈、运行环境、约束 |
| `memory-bank/progress.md` | 80 | 里程碑、待办、已知问题 |

每个记忆文件头部有「最后更新」日期字段。`HANDOFF.md` 不在初始化时生成——仅当首个未完成工作出现时由收尾协议创建（固定三字段结构，已内嵌于生成的 AGENTS.md 收尾条款），工作完成后由收尾协议删除。视用户所用工具，第 6 步可能追加工具指针文件（见 references/tool-adapters.md）。

## 执行流程

### 第 0 步：确认目标目录

目标项目可能是当前工作区，也可能是用户指定的其他路径。不明确时先向用户确认。所有后续操作均针对目标目录。

### 第 1 步：改造前检查 → 分流

在目标目录检查是否已存在 `AGENTS.md`、`memory-bank/`、`CLAUDE.md`、`.cursorrules`、`.cursor/rules/`、`.clinerules`：

- **存在 AGENTS.md 或 memory-bank/ → 升级模式**：读取 `references/upgrade-mode.md` 并按其执行（盘点 → 差异分析 → 提案 → 用户确认 → 合并），完成后跳到第 5 步。禁止直接覆盖。
- **不存在，全新改造**：继续第 2 步。
- **存在 CLAUDE.md / .cursorrules 等其他工具配置**：不读取、不改动；是否在其中追加 AGENTS.md 指针由第 6 步决定（这些文件是适配对象，不是合并对象）。

### 第 2 步：轻量探索（禁止全量浏览）

探索本身必须践行省 token 原则。只读以下内容：

**必读（按存在性）：**

- 根目录第一层文件与目录列表（含隐藏目录名，不深入）
- `README.md` 或 `README_*.md`
- 包管理 / 构建配置（存在哪个读哪个）：`package.json`、`pnpm-workspace.yaml`、`requirements.txt`、`pyproject.toml`、`setup.py`、`pom.xml`、`build.gradle`、`go.mod`、`Cargo.toml`、`composer.json`、`Gemfile`、`*.csproj` / `*.sln`、`Makefile`、`CMakeLists.txt`
- `.gitignore`（了解忽略约定与生成物位置）
- CI 配置：`.github/workflows/` 下文件名、`.gitlab-ci.yml`
- 代码项目额外抽查：最多 2–3 个核心源码目录（如 `src/`）的**一级子目录名**，用于绘制目录地图

**敏感文件禁读清单（红线，与质量红线联动）：**

- `.env`、`.env.*`、`*secret*`、`*credential*`、`*.pem`、`*.key`、`*.p12`、`*.pfx`、`id_rsa*`、`*.token`、`*auth*` 配置文件
- 误触敏感内容时的处置：不记录、不复述、不写入任何生成文件；若发现疑似凭证被提交进仓库，提醒用户移除，但不抄录内容本身

**禁止：**

- 递归遍历全部文件
- 进入 `node_modules/`、`dist/`、`build/`、`vendor/`、`target/`、`.git/`、`__pycache__/`、`venv/` 等目录
- 读取上述敏感文件禁读清单中的任何文件
- 读取数据文件、二进制文件、锁文件全文（锁文件只看文件名判断包管理器）

**探索结论须包含四项：** 项目类型（代码工程 / 文档工作区 / 混合）、技术栈与语言、真实构建测试命令、目录组织方式（含 monorepo 判断）。

### 第 3 步：生成 AGENTS.md

读取 `templates/AGENTS-template.md`，按探索结论填充全部 `{{占位符}}`，写入目标目录根。填充规则：

- **常用命令必须来自真实配置**（package.json 的 scripts、Makefile、CI workflow），读不到就不写，禁止编造或猜测。该节是完全开放的清单：有几条写几条，文档工作区可以为零条。
- **目录结构**画一级目录 + 关键二级，每个附一句话说明；monorepo 则列出各子包及其职责。
- **规范一节**从 lint/formatter 配置、现有代码风格、README 约定中提炼；无据可依时只写通用规范。
- **语言跟随项目主语言**：中文项目直接使用中文模板；英文（或其他语言）项目将模板内容翻译后输出，翻译时**保留文件结构、章节顺序、协议条款编号与全部语义**，仅译文不同，禁止借翻译增删条款。关键字段用固定译名（第 5 步校验脚本据此识别）：开场协议 → Opening Protocol，收尾协议 → Closing Protocol，最后更新 → Last updated，HANDOFF 三字段 → Work in Progress / Current State Verification / Next Session Instructions。
- 整体控制在 200 行以内；塞不下就删细节，把详细内容外链到 docs/ 下。开场/收尾协议条款是不可裁减项。

### 第 4 步：生成 memory-bank 六件套

逐个读取 `templates/memory-bank/` 下的六个模板文件，分别填充后写入目标目录 `memory-bank/` 对应文件名（文件名保持英文固定名，不翻译）。填充规则：

- 初始内容基于探索事实；探索无法覆盖的部分（如 productContext 的业务背景）用一到两句占位说明并标注"待用户补充"，禁止虚构业务背景。
- 每个文件头部「最后更新」填改造当天日期。
- `activeContext.md` 初始焦点写"智能体化改造刚完成，等待首个任务"。
- `progress.md` 首条里程碑登记本次改造完成。
- 每个文件不超过 80 行；超限拆分外链。
- 语言规则同第 3 步（文件名不翻译，正文跟随项目主语言）。

### 第 5 步：机器校验（scripts/validate.py）

生成物质量不靠 LLM 自查，运行确定性脚本：

```powershell
python "<本 skill 目录>/scripts/validate.py" "<目标目录>"
```

脚本校验七项：文件齐全性（AGENTS.md + 六件套）、行数上限（AGENTS.md ≤ 200、记忆文件与 HANDOFF.md ≤ 80）、未填充占位符残留（含改了一半的残余占位符）、「最后更新」字段（警告级）、开场/收尾协议章节存在性（警告级）、HANDOFF.md 三字段结构（存在时，警告级）、热启动成本估算（开场三文件 token 数）。退出码 0 为通过。

- Python 不可用时依次回退：`python` → `python3` → 人工逐项核对（核对项与脚本一致，逐文件数行数、全文搜索 `{{`），并在交付报告注明"未机器校验"。
- 脚本报出的**错误必须修复后重跑**，直到退出码为 0；警告项逐条人工判断（如前端项目文档中出现 `{{ msg }}` 属框架语法，确认后可忽略）。

### 第 6 步：工具适配（可选，按用户实际工具执行）

AGENTS.md 并非所有工具自动读取（Claude Code 读 CLAUDE.md、Cline 读 .clinerules 等）——不适配则开场协议在这些工具中不会触发，改造等于白做。按 `references/tool-adapters.md` 执行：

1. **检测**：先看目标项目的工具配置痕迹（.cursor/、.clinerules、CLAUDE.md、.gemini/ 等），再直接询问用户实际使用哪些工具。
2. **适配**：仅对用户确认且不原生读取 AGENTS.md 的工具，征得同意后追加指针条目（Claude Code 用 `@AGENTS.md` 导入、Cursor 新建 .mdc、Cline 追加 .clinerules 小节等）。**只追加或新建，绝不重写已有内容。**
3. 用户拒绝适配或工具原生支持（Codex、Jules、opencode、Zed、Warp 等）则跳过。

### 第 7 步：热启动验收（可选，强烈建议）

模拟零上下文新会话，验证生成物真能支撑"约 3k token 开工"：

1. 以新会话视角**只读**目标项目的三份开场文件：`AGENTS.md` + `memory-bank/activeContext.md` + `memory-bank/progress.md`，刻意不引用本次探索的记忆。
2. 仅凭这三份文件回答三问：**① 项目技术栈是什么？② 当前焦点是什么？③ 下一步是什么？**
3. 任一问答不全或无依据 → 回补对应生成文件 → 重跑第 5 步校验 → 重新验收。
4. 验收结果（三问答案 + 脚本输出的开场文件 token 估算）写入交付报告，作为热启动成立的证据。

### 第 8 步：交付报告

向用户报告，必须包含：

1. 生成的文件清单与各文件职责一句话说明。
2. 校验结果（脚本输出摘要：行数、错误数、警告数及处置）与热启动验收结果（三问答案 + token 估算）。
3. 工具适配结果：哪些工具原生读取 AGENTS.md、哪些已写入指针（路径）、哪些未适配（须明确提示热启动协议在该工具中不会自动生效）。
4. 新会话如何热启动（开场协议生效方式）。
5. 收尾协议何时触发、HANDOFF.md 的创建（三字段结构）与销毁条件。
6. 若为代码工程：建议配置忽略清单（依赖/构建产物目录），说明这是进一步降低起始上下文的最大单项优化。
7. 若为 monorepo：说明子包可后续放置各自的 AGENTS.md（就近优先）。

## 项目类型适配

| 项目类型 | 常用命令一节 | 特别动作 |
|---|---|---|
| 代码工程（npm 系） | 来自 package.json scripts | 建议忽略 node_modules、dist |
| 代码工程（Python） | 安装、运行、测试、lint | 建议忽略 venv、__pycache__ |
| 代码工程（JVM 等） | 构建测试命令来自构建文件 | 建议忽略 build、target |
| 文档工作区 | 目录列举、全文检索命令（可为零条） | 无构建体系，progress 中登记"无测试体系" |
| monorepo | 根级统一命令 + 子包过滤命令 | 目录地图标注各子包；提示嵌套 AGENTS.md |

## 质量红线

- **敏感文件禁读**：第 2 步禁读清单中的文件一律不读；生成物中不得出现凭证、密钥、内部地址、隐私数据。
- 不覆盖、不删除用户已有文件；升级模式必须先读后改、经用户确认（细则见 references/upgrade-mode.md）。
- 工具适配只追加或新建指针条目，绝不重写用户已有配置（细则见 references/tool-adapters.md）；未适配的工具须在交付报告中明确提示热启动不生效。
- 所有命令、技术栈、目录描述必须来自探索所见，禁止编造。
- 体积红线由脚本把关：AGENTS.md ≤ 200 行、记忆文件 ≤ 80 行，超限即拆分外链；协议条款（开场/收尾）不可裁减。
- 语言红线：翻译模板时保留结构与全部条款，禁止增删。
