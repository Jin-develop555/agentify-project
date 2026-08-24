#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agentify-project 产物校验脚本。

用法：
    python validate.py <目标项目目录>

校验项：
    1. 文件齐全性：AGENTS.md + memory-bank/ 六件套
    2. 行数上限：AGENTS.md <= 200 行，记忆文件与 HANDOFF.md <= 80 行
    3. 占位符残留：目标文件中不得出现模板 {{占位符}}（含改了一半的残余）
    4. 「最后更新」字段：每个记忆文件头部应有（警告级）
    5. 协议结构：AGENTS.md 应含开场/收尾协议章节（警告级）
    6. HANDOFF.md 三字段结构（文件存在时，警告级）
    7. 热启动成本估算：开场三文件（AGENTS.md + activeContext + progress）token 数

退出码：0 = 通过（允许有警告）；1 = 存在错误。
"""

import re
import sys
from pathlib import Path

AGENTS_MAX_LINES = 200
MEMO_MAX_LINES = 80
MEMORY_FILES = [
    "projectbrief.md",
    "productContext.md",
    "activeContext.md",
    "systemPatterns.md",
    "techContext.md",
    "progress.md",
]
# HANDOFF 三字段的中英文固定译名（语言规则见 SKILL.md 第 3 步），任一对命中即可
HANDOFF_FIELDS = [
    ("正在进行的工作", "Work in Progress"),
    ("当前状态验证方式", "Current State Verification"),
    ("下个会话的确切指令", "Next Session Instructions"),
]
PLACEHOLDER_RE = re.compile(r"\{\{[^{}\n]*\}\}")
SKILL_DIR = Path(__file__).resolve().parent.parent


def collect_template_tokens():
    """从本 skill 的模板目录收集全部占位符，用于区分未填充项与框架语法。"""
    tokens = set()
    tdir = SKILL_DIR / "templates"
    if tdir.is_dir():
        for f in tdir.rglob("*.md"):
            try:
                tokens.update(PLACEHOLDER_RE.findall(f.read_text(encoding="utf-8")))
            except OSError:
                pass
    return tokens


def read_text(path):
    try:
        return path.read_text(encoding="utf-8"), None
    except OSError as e:
        return None, str(e)


def is_template_placeholder(m, template_tokens):
    """精确匹配，或与某模板占位符互为前缀（捕获改了一半的残余占位符）。"""
    if m in template_tokens:
        return True
    inner = m[2:-2].strip()
    if len(inner) < 2:
        return False
    for t in template_tokens:
        t_inner = t[2:-2].strip()
        if len(t_inner) < 2:
            continue
        if t_inner.startswith(inner) or inner.startswith(t_inner):
            return True
    return False


def check_placeholders(name, text, template_tokens, errors, warnings):
    for m in PLACEHOLDER_RE.findall(text):
        if not template_tokens or is_template_placeholder(m, template_tokens):
            errors.append(f"[占位符] {name} 存在未填充模板占位符 {m}")
        else:
            warnings.append(
                f"[疑似] {name} 出现 {m}（非模板占位符，若为前端框架语法请人工确认后忽略）"
            )


def check_lines(name, text, limit, errors):
    n = len(text.splitlines())
    if n > limit:
        errors.append(f"[超限] {name} 共 {n} 行，超过上限 {limit} 行")
    return n


def estimate_tokens(text):
    """粗估 token 数：中文 1 字 ≈ 1 token，其他 4 字符 ≈ 1 token。"""
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    return int(cjk + (len(text) - cjk) / 4)


def main():
    if len(sys.argv) < 2:
        print("用法: python validate.py <目标项目目录>")
        return 1
    target = Path(sys.argv[1]).resolve()
    if not target.is_dir():
        print(f"[错误] 目标目录不存在: {target}")
        return 1

    errors = []
    warnings = []
    template_tokens = collect_template_tokens()
    opening_texts = []

    agents = target / "AGENTS.md"
    agents_text, _ = read_text(agents)
    if agents_text is None:
        errors.append("[缺失] AGENTS.md")
    else:
        n = check_lines("AGENTS.md", agents_text, AGENTS_MAX_LINES, errors)
        check_placeholders("AGENTS.md", agents_text, template_tokens, errors, warnings)
        if not any(k in agents_text for k in ("开场协议", "Opening Protocol")):
            warnings.append("[结构] AGENTS.md 未检出「会话开场协议」章节")
        if not any(k in agents_text for k in ("收尾协议", "Closing Protocol")):
            warnings.append("[结构] AGENTS.md 未检出「会话收尾协议」章节")
        opening_texts.append(agents_text)
        print(f"AGENTS.md: {n} 行")

    mb = target / "memory-bank"
    if not mb.is_dir():
        errors.append("[缺失] memory-bank/ 目录")
    else:
        for name in MEMORY_FILES:
            f = mb / name
            text, _ = read_text(f)
            if text is None:
                errors.append(f"[缺失] memory-bank/{name}")
                continue
            n = check_lines(f"memory-bank/{name}", text, MEMO_MAX_LINES, errors)
            check_placeholders(f"memory-bank/{name}", text, template_tokens, errors, warnings)
            if not any(k in text for k in ("最后更新", "Last updated")):
                warnings.append(f"[字段] memory-bank/{name} 头部缺少「最后更新」")
            if name in ("activeContext.md", "progress.md"):
                opening_texts.append(text)
            print(f"memory-bank/{name}: {n} 行")

    handoff = target / "HANDOFF.md"
    if handoff.exists():
        text, _ = read_text(handoff)
        if text is None:
            errors.append("[缺失] HANDOFF.md 存在但不可读")
        else:
            n = check_lines("HANDOFF.md", text, MEMO_MAX_LINES, errors)
            check_placeholders("HANDOFF.md", text, template_tokens, errors, warnings)
            for cn, en in HANDOFF_FIELDS:
                if cn not in text and en not in text:
                    warnings.append(f"[结构] HANDOFF.md 缺少字段「{cn} / {en}」")
            print(f"HANDOFF.md: {n} 行")
    else:
        print("HANDOFF.md: 不存在（可选文件）")

    if opening_texts:
        combined = "\n".join(opening_texts)
        est = estimate_tokens(combined)
        print(f"热启动成本估算：开场三文件共 {len(combined)} 字符，约 {est} token")

    print()
    for w in warnings:
        print(f"警告  {w}")
    for e in errors:
        print(f"错误  {e}")
    print()
    if errors:
        print(f"校验未通过：{len(errors)} 项错误，{len(warnings)} 项警告")
        return 1
    print(f"校验通过：0 项错误，{len(warnings)} 项警告")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    sys.exit(main())
