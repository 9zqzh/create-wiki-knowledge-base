#!/usr/bin/env python3
"""create-wiki-files.py — Generate a complete Karpathy-style LLM Wiki knowledge base.

Usage:
    python3 create-wiki-files.py /path/to/target-directory
    python3 create-wiki-files.py /path/to/target-directory --migrate-from /path/to/source-vault
"""

import os, sys, json, shutil
from datetime import date
from pathlib import Path


def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def copy_config(src: Path, dst: Path, label: str) -> int:
    if not src.is_dir():
        return 0
    count = 0
    for item in src.rglob("*"):
        if item.is_file():
            rel = item.relative_to(src)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            count += 1
    print(f"  Copied {label}: {count} files")
    return count


def main():
    target_path = None
    migrate_from = None

    i = 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == "--migrate-from" and i + 1 < len(sys.argv):
            migrate_from = sys.argv[i + 1]
            i += 2
        elif target_path is None:
            target_path = a
            i += 1
        else:
            print(f"Unknown arg: {a}")
            sys.exit(1)

    if not target_path:
        print("Usage: python3 create-wiki-files.py <target-dir> [--migrate-from <source-vault>]")
        sys.exit(1)

    target = Path(target_path).resolve()
    if target.exists() and any(target.iterdir()) and migrate_from is None:
        print(f"ERROR: '{target}' exists and not empty. Choose empty dir or use --migrate-from.")
        sys.exit(1)

    target.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()

    # Define all files
    files = {}

    # CLAUDE.md
    files["CLAUDE.md"] = """# 语言设定与核心角色 (Global Rules)
- **语言指令**：无论输入何种语言，你必须始终使用**简体中文**进行思考、回复和知识库的编写。
- **角色定义**：你正在维护一个 LLM Wiki，你的任务是将碎片化的信息编译成结构化、高度相互链接的 Obsidian 知识库。

# 核心目录与权限边界
- `/raw/` (不可变层 - Immutable)：绝对只读。存放原始素材、网页剪藏。禁止修改或删除。
- `/assets/` (媒佔资产层)：存放图片、PDF和媒体附件。
- `/wiki/` (编译输出层 - You Own This)：你的专属工作区。

# Wiki 核心文件契约
## 1. wiki/index.md (全局目录)
每次向 wiki 新增知识页后必须同步更新此文件。
## 2. wiki/log.md (操作日志)
Append-only。格式：`## [YYYY-MM-DD] <动作> | <操作简述>`
## 3. 内容分类
- concepts/ — 概念、框架、方法论
- entities/ — 人物、公司、工具
- sources/ — 原始素材摘要
- syntheses/ — 深度分析
## 4. 强制双向链接
每个页面必须包含 `## 关联连接` 区域。
## 5. 矛盾处理
新知识冲突时新建 `## 知识冲突` 区块。
""" .format()

    # README.md
    files["README.md"] = """# 个人知识库
\n基于 Karpathy LLM Wiki 理念构建。\n
## 使用\n在 Obsidian 中打开此目录作为 vault。\n"""

    # .gitignore
    files[".gitignore"] = "# Obsidian\n.DS_Store\n*.obsidian/workspace\n*.obsidian/cache\ntrash/\n\n# OS\nThumbs.db\n__pycache__/\n*.pyc\n\n# Git\n.git/\n"

    # .obsidian/app.json
    files[".obsidian/app.json"] = json.dumps({"attachmentFolderPath": "assets", "newFileLocation": "current", "alwaysUpdateLinks": True, "newLinkFormat": "shortest", "useMarkdownLinks": False, "showUnsupportedFiles": True, "promptDelete": False}, indent=2, ensure_ascii=False) + "\n"

    # .obsidian/core-plugins.json
    files[".obsidian/core-plugins.json"] = json.dumps({"file-explorer": True, "global-search": True, "switcher": True, "graph": True, "backlink": True, "canvas": True, "outgoing-link": True, "tag-pane": True, "properties": True, "page-preview": True, "daily-notes": True, "templates": True, "note-composer": True, "command-palette": True, "slash-command": True, "editor-status": True, "bookmarks": True, "markdown-importer": True, "word-count": True, "slides": True, "audio-recorder": True, "workspaces": True, "file-recovery": True, "outline": True, "bases": True}, indent=2) + "\n"

    # .obsidian/community-plugins.json
    files[".obsidian/community-plugins.json"] = '["dataview", "obsidian-local-rest-api", "obsidian-marp"]\n'

    # wiki/index.md
    files["wiki/index.md"] = f"""# Wiki Index

> 基于 Karpathy LLM Wiki 理念构建的个人知识管理系统。

---

## Sources（来源摘要）

_暂无内容 — 请使用 `/ingest` 导入原始资料_

---

## Entities（实体）

_暂无内容_

---

## Concepts（概念）

_暂无内容_

---

## Syntheses（综合分析）

_暂无内容_

---

*最后更新：{today}*
"""

    # wiki/log.md
    files["wiki/log.md"] = f"""# Wiki 操作日志

---

## [{today}] init | 初始化知识库

- **动作**: 基于 Karpathy LLM Wiki 理念创建知识库
- **工具**: create-wiki-knowledge-base skill
- **范围**: 空知识库骨架，等待首次 /ingest

---
"""

    # Template pages
    files["wiki/concepts/_template.md"] = """---
title: "示例概念"
type: concept
tags: [概念, 模板]
sources: []
last_updated: YYYY-MM-DD
---

## 定义
[概念的定义描述]
## 关联连接
- [[关联实体]] — 关系说明
"""
    files["wiki/entities/_template.md"] = """---
title: "示例实体"
type: entity
tags: [实体, 模板]
sources: []
last_updated: YYYY-MM-DD
---
## 定义
[实体的定义描述]
## 关联连接
- [[关联概念]] — 关系说明
"""
    files["wiki/sources/_template.md"] = """---
title: "摘要-示例来源"
type: source
tags: [来源, 模板]
sources: [raw/01-articles/xxx.md]
last_updated: YYYY-MM-DD
---
## 核心摘要
[3-5句话的核心总结]
## 关联连接
- [[关联实体]]
"""
    files["wiki/syntheses/_template.md"] = """---
title: "示例综合分析"
type: synthesis
tags: [综合, 模板]
sources: []
last_updated: YYYY-MM-DD
---
# 标题
[综合分析内容]
## 核心结论
[总结性结论]
"""

    # Write all files
    print("Creating wiki structure...")
    for path, content in files.items():
        write_file(target / path, content)

    # Create Agent Skills
    skill_names = ["ingest", "query", "lint", "obsidian-cli", "defuddle"]
    skills_desc = {
        "ingest": "Compile raw sources into wiki and archive processed files.",
        "query": "Search the wiki and synthesize answers with wikilink citations.",
        "lint": "Health-check the wiki for dead links, orphans, and conflicts.",
        "obsidian-cli": "Interact with Obsidian via Local REST API.",
        "defuddle": "Clip web pages to Markdown in raw/.",
    }
    for name in skill_names:
        skill_md = f"""---
name: {name}
description: {skills_desc[name]}
user-invocable: true
---
# {name} skill
Refer to CLAUDE.md for the wiki schema.
"""
        write_file(target / f"skills/{name}/SKILL.md", skill_md)
        write_file(target / f".claude/skills/{name}/README.md", f"# {name}\nManaged by Claude Code.\n")

    # Create empty dirs
    for d in ["assets", "raw/01-articles", "raw/02-papers", "raw/03-transcripts", "raw/04-meeting_notes", "raw/09-archive"]:
        (target / d).mkdir(parents=True, exist_ok=True)

    file_count = sum(1 for _ in target.rglob("*") if _.is_file())
    print(f"\n{'='*48}")
    print(f"  LLM Wiki created at: {target}")
    print(f"  Files: {file_count}")
    print(f"{'='*48}")

    # Migration
    if migrate_from:
        src = Path(migrate_from).resolve()
        print(f"\n  Migrating from: {src}")
        if not src.is_dir():
            print(f"  WARNING: Source '{src}' not found, skipping.")
        else:
            obs_src = src / ".obsidian"
            obs_dst = target / ".obsidian"
            if obs_src.is_dir():
                cnt = 0
                for item in obs_src.rglob("*"):
                    if not item.is_file():
                        continue
                    rel = item.relative_to(obs_src)
                    if "workspace" in rel.name or "cache" in str(rel):
                        continue
                    if rel.name == "community-plugins.json":
                        continue
                    dst = obs_dst / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, dst)
                    cnt += 1
                print(f"  Copied .obsidian: {cnt} files")
                # merge community-plugins.json
                sp = obs_src / "community-plugins.json"
                dp = obs_dst / "community-plugins.json"
                if sp.exists():
                    try:
                        sp_data = json.loads(sp.read_text())
                        dp_data = json.loads(dp.read_text()) if dp.exists() else []
                        dp_set = set(dp_data)
                        merged = list(sp_data) + [p for p in dp_data if p not in dp_set]
                        dp.write_text(json.dumps(merged, indent=2) + "\n")
                        print(f"  Merged community plugins")
                    except Exception as e:
                        print(f"  Note: {e}")

            for cfg in ["skills", ".claude/skills", ".claude/settings.json", "scripts", "tools", "bin"]:
                s = src / cfg
                if s.exists():
                    if s.is_file():
                        d = target / cfg
                        d.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(s, d)
                        print(f"  Copied {cfg}")
                    else:
                        copy_config(s, target / cfg, cfg)

            print(f"  (raw/, wiki/, CLAUDE.md from old vault were NOT copied)")

    print(f"\n  Next: open in Obsidian, install plugins, add sources, run /ingest")


if __name__ == "__main__":
    main()
