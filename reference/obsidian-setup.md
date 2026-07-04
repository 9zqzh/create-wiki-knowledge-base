# Obsidian 配置指南

本指南详细说明 LLM Wiki 知识库所需的 Obsidian 配置。

## 基础设置

### 1. 附件路径

进入 Settings → Files and links：
- **Attachment folder path**: 设为 `assets`
- **Default location for new attachments**: "In the folder specified below"
- **New link format**: "Shortest path when possible"
- **Use [[Wikilinks]]**: 开启

### 2. 外观设置

进入 Settings → Appearance：
- **Base theme**: Dark（推荐，长时间阅读更舒适）
- **Font size**: 根据个人喜好调整

### 3. 热键设置

进入 Settings → Hotkeys，搜索以下功能并绑定：

| 功能 | 推荐快捷键 | 说明 |
|------|-----------|------|
| Download attachments for current file | Ctrl+Shift+D | 下载网页图片到本地 |
| Open graph view | Ctrl+G | 查看知识图谱 |
| Open command palette | Ctrl+P | 快速执行命令 |
| Toggle pin | Ctrl+Shift+P | 固定常用笔记 |

## 推荐插件

### 核心插件（已默认启用）

| 插件 | 用途 |
|------|------|
| File explorer | 文件管理 |
| Search | 全文搜索 |
| Graph view | 知识图谱可视化 |
| Backlinks | 反向链接面板 |
| Outgoing links | 正向链接面板 |
| Tag pane | 标签面板 |
| Outline | 大纲视图 |
| Templates | 模板插入 |

### 社区插件（需手动安装）

| 插件 | 用途 | 必要性 |
|------|------|--------|
| **Dataview** | 基于 YAML frontmatter 的动态查询，生成表格和列表 | 强烈推荐 |
| **Local REST API** | 提供 HTTP API 供 LLM Agent 调用 Obsidian 功能 | 推荐 |
| **Marp** | Markdown 演示文稿，从 wiki 内容生成 PPT | 可选 |
| **Web Clipper** | 浏览器扩展，将网页剪藏为 Markdown 存入 raw/ | 推荐 |
| **Templater** | 高级模板引擎，比核心 Templates 更强大 | 可选 |
| **Excalidraw** | 嵌入式画板，适合手绘流程图和概念图 | 可选 |

### 安装社区插件

1. 进入 Settings → Community plugins
2. 关闭 "Restricted mode"（首次使用时）
3. 点击 "Browse" 搜索插件
4. 安装后启用

## Dataview 查询示例

### 列出所有概念页面
```dataview
TABLE tags, last_updated AS "更新日期"
FROM "wiki/concepts"
WHERE type = "concept"
SORT last_updated DESC
```

### 列出所有来源摘要
```dataview
TABLE sources AS "来源文件", last_updated AS "日期"
FROM "wiki/sources"
WHERE type = "source"
SORT last_updated DESC
```

### 统计各分类页面数
```dataview
TABLE length(rows) AS "数量"
FROM "wiki"
GROUP BY type
```

## Git 集成

知识库本身是一个 Git 仓库，可以利用版本控制：

```bash
# 提交变更
git add -A
git commit -m "ingest: 添加新来源"

# 查看历史
git log --oneline

# 回滚误操作
git checkout -- wiki/concepts/Example.md
```

建议在 `.gitignore` 中排除：
- `.obsidian/workspace.json` — 包含当前窗口状态，频繁变化
- `.obsidian/cache/` — 缓存文件
- `trash/` — Obsidian 回收站

## 与 LLM Agent 协作

### Claude Code / Claudian

1. 在知识库根目录放置 `CLAUDE.md`（已由本 skill 创建）
2. 在 `.claude/skills/` 中放置 Agent Skills（已由本 skill 创建）
3. 在知识库目录下启动 Claude Code

### 其他 Agent

1. 将 `CLAUDE.md` 的内容复制到你的 Agent 的系统提示或配置文件中
2. 将 `skills/` 目录中的 SKILL.md 文件内容提供给 Agent
3. 确保 Agent 有文件读写权限

## 性能建议

- 当 wiki 超过 500 个文件时，考虑使用 [qmd](https://github.com/tobi/qmd) 等本地搜索引擎
- 定期运行 `/lint` 清理死链和孤儿页面
- 大量图片可考虑使用 Git LFS 管理
