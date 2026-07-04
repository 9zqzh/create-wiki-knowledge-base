---
name: ingest
description: 将 raw/ 目录下的原始资料编译到 wiki/ 中。处理完成后，将源文件自动移动到 raw/09-archive/ 归档。支持 `/ingest` (扫描 raw/ 处理所有未归档文件) 或 `/ingest <path>` (处理指定文件)。当用户提到"读取"、"编译"、"处理"资料，或需要将文件转化为知识库时也应触发此技能。处理完成后移动至 raw/09-archive/ 目录。
user-invocable: true
---

# ingest 技能

## 核心概念：收件箱与档案 (Inbox & Archive)

你正在维护一个 **LLM Wiki**（Obsidian 知识库），`raw/` 目录是"资料收件箱"，`wiki/` 是"知识编译层"。

**目录结构约束：**
- `raw/01-articles/` — 网页剪藏的 Markdown 文件
- `raw/02-papers/` — 论文和 PDF 文档
- `raw/03-transcripts/` — 视频转录文本
- `raw/04-meeting_notes/` — 会议纪要等
- `raw/09-archive/` — **已处理文件的归档目录，禁止重复处理**
- `wiki/sources/` — 来源摘要
- `wiki/entities/` — 实体（人物、公司、工具、产品）
- `wiki/concepts/` — 概念（框架、方法论、理论）

## 触发逻辑

1. **用户执行 `/ingest`**：扫描 `raw/` 所有子目录（排除 `09-archive/`），找到并处理所有未归档文件
2. **用户执行 `/ingest <path>`**：仅处理指定的文件
3. **隐式触发**：用户说"帮我把这篇文章编译到知识库"或"处理这篇论文"时，自动执行 ingest

## 处理流水线

对每个待处理的源文件，按以下步骤严格执行：

### 步骤 1：读取源文件

- **对于 `.md` 文件**：使用读取工具直接获取内容。
- **对于 `.pdf` 文件**：使用读取工具获取文本。如无法读取，内容为空，仅记录文件元信息（文件名、页数）在 sources 页面中。

### 步骤 2：提取核心要素

从源文件中提取：
- **核心主旨**：这篇文章到底讲什么（1-2 句话）
- **实体**：人物、公司、工具、产品等值得建页的对象
- **概念**：框架、方法论、理论等抽象概念

判断是否值得新建内容，因人而异。

### 步骤 3：创建来源摘要

在 `wiki/sources/` 创建 Markdown 文件

```markdown
---
title: "摘要-文件slug"
type: source
tags: [来源, 原始文件]
sources: [raw/01-articles/xxx.md]
last_updated: YYYY-MM-DD
---

## 核心摘要
[3-5句话的核心总结]

## 关联连接
- [[EntityName]] — 关联实体
- [[ConceptName]] — 关联概念
```

文件名使用 kebab-case：`摘要-{文件slug}.md`

### 步骤 4：知识图谱编织（创建实体/概念页面）

对于步骤 2 中提取的每个实体和概念：

**目标目录：**
- 实体 → `wiki/entities/`
- 概念 → `wiki/concepts/`

**创建逻辑：**
1. 页面不存在 → 创建新页面，遵循 CLAUDE.md 的 Frontmatter 规范，填充页面
2. 页面已存在 → 读取现有内容，**增量合并**信息
3. **发现冲突** → **暂停处理**，提示用户存在冲突内容，询问处置方式后再继续

**页面模板：**

```markdown
---
title: "页面标题"
type: entity | concept
tags: [标签]
sources: [关联的源文件]
last_updated: YYYY-MM-DD
---

## 定义
[对该实体/概念的定义]

## 关键信息
[从源文件中提取的详细信息]

## 关联连接
- [[摘要-source-slug]] — 来源
- [[RelatedEntity]] — 关联实体
```

### 步骤 5：更新全局索引

**更新 `wiki/index.md`：**
按照 CLAUDE.md 规定的格式，将新页面添加到相应分类下：
- Sources: `[[摘要-source-slug]] — 该资料的核心主旨摘要`
- Entities: `[[EntityName]] — 该实体的身份定义或核心功能`
- Concepts: `[[ConceptName]] — 该概念或框架的核心定义`

**更新 `wiki/log.md`：**
追加操作日志（Append-only）：
```markdown
## [YYYY-MM-DD] ingest | 处理了文件名
- **变更**: 新增 [[PageName]]; 更新 [[index.md]]
- **冲突**: 无 (或: 冲突 [[ConflictingPage]], 已暂停等待处理)
```

### 步骤 6：归档源文件

确认所有步骤完整无误后，将源文件移动到 `raw/09-archive/`目录：
- sources 页面已创建
- 实体/概念页面已创建或更新
- index.md 已更新
- log.md 已更新

**绝对禁止修改源文件的内容或文件名。**

## 冲突处理流程

当发现新知识与旧知识冲突时：

1. **暂停**：停止当前 ingest 流程
2. **报告**：向用户说明冲突的内容：哪个页面、冲突点是什么
3. **询问**：让用户选择处理方式：
   - A) 保留新知识，旧知识标注为"知识冲突"
   - B) 保留旧知识，忽略新知识
   - C) 取消本次 ingest
4. **执行**：按用户选择继续或终止

## 注意事项

- 绝对不重复处理 `raw/09-archive/` 下的任何文件
- 每个 wiki 页面必须有 `## 关联连接` 区域，不能产生孤岛页面
- 使用简洁明了的中文编写内容
- 实体命名使用 TitleCase，概念命名也使用 TitleCase，来源使用 kebab-case
