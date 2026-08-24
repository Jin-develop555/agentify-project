# Changelog

本文件记录 agentify-project 的迭代历史。格式遵循 [Keep a Changelog](https://keepachangelog.com/)，版本号遵循 [语义化版本](https://semver.org/)。

## [0.1.0] - 2026-08-25

首个公开发布版本。

### 包含

- 完整改造流程（SKILL.md 八步）：目标确认 → 改造前分流 → 轻量探索 → 生成 AGENTS.md → 生成 memory-bank 六件套 → 脚本校验 → 工具适配 → 热启动验收 → 交付报告。
- `templates/`：AGENTS.md 模板（含会话开场/收尾协议与 HANDOFF 生命周期）、HANDOFF.md 三字段模板、memory-bank 六件套独立模板。
- `references/upgrade-mode.md`：已有 AGENTS.md / memory-bank 项目的"盘点 → 差异 → 提案 → 确认 → 合并"升级流程。
- `references/tool-adapters.md`：为不原生读取 AGENTS.md 的工具（Claude Code、Cursor、Cline、Gemini CLI、Aider）追加指针的适配细则。
- `scripts/validate.py`：产物确定性校验（文件齐全性、行数上限、占位符残留、协议结构、热启动成本估算），中英文双语关键字识别。
- `examples/`：脱敏的完整改造产物示例。

### 设计要点

- 敏感文件（凭证、密钥类）硬性禁读；生成物不覆盖用户已有文件。
- 产物语言跟随项目主语言，关键字段使用固定译名以保证校验脚本可识别。
