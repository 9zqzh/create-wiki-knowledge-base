---
name: defuddle
description: 将网页 URL 自动清理并转化为 Markdown 存入 raw/ 目录。使用 Obsidian Web Clipper 或 defuddle 工具清除广告、导航等无关内容，提取正文。当用户提供网页链接并要求"剪藏"、"保存网页"、"添加到知识库"时触发。
user-invocable: true
---

# defuddle 技能

## 核心功能

将网页文章清理后保存为 Markdown 文件，存入 `raw/01-articles/` 目录。

## 工作流

1. 用户提供网页 URL
2. 使用 WebFetch 或浏览器工具获取网页内容
3. 清理无关内容（广告、导航、侧边栏、页脚等）
4. 转换为 Markdown 格式
5. 保存到 `raw/01-articles/` 目录，文件名使用文章标题的 slug

## 文件命名规范

- 使用文章标题，转换为 kebab-case
- 示例：`Prompt Engineering in 2025 Complete Guide.md`
- 避免特殊字符：`/ \ : * ? " < > |`

## 输出格式

```markdown
---
title: "文章标题"
source: "原始URL"
clipped: YYYY-MM-DD
---

# 文章标题

[清理后的正文内容]
```

## 注意事项

- 如果网页内容无法获取（404、付费墙等），告知用户并建议手动复制
- 图片链接保留原始 URL，不下载到本地（可后续用 Obsidian 的附件下载功能）
- 保存后提示用户可以运行 `/ingest` 将内容编译到知识库
