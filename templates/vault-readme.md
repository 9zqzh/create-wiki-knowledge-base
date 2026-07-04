# {VAULT_NAME}

基于 [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) 理念构建的个人知识库系统。

## 核心理念

将碎片化的信息编译成结构化、高度相互链接的知识网络，便于 AI 辅助学习和研究。LLM 负责所有的编写、交叉引用和维护工作；你负责策展来源、探索方向和提出好问题。

## 目录结构

```
{VAULT_NAME}/
├── assets/                ← 媒体附件（图片、PDF）
├── raw/                   ← 原始资料（只读，LLM 不可修改）
│   ├── 01-articles/       ← 网页剪藏、技术文章
│   ├── 02-papers/         ← 论文、研报
│   ├── 03-transcripts/    ← 视频/播客转录
│   ├── 04-meeting_notes/  ← 会议纪要
│   └── 09-archive/        ← 已归档（ingest 处理后移动至此）
├── wiki/                  ← 编译输出（LLM 拥有写权限）
│   ├── index.md           ← 全局目录
│   ├── log.md             ← 操作日志
│   ├── concepts/          ← 概念、框架、方法论
│   ├── entities/          ├── 人物、公司、工具
│   ├── sources/           │   └── 来源摘要
│   └── syntheses/         └── 深度分析报告
├── skills/                ← Agent Skills
│   ├── ingest/            ← 编译 raw → wiki
│   ├── query/             ← 检索与回答
│   ├── lint/              ← 健康检查
│   ├── obsidian-cli/      ← Obsidian API 集成
│   └── defuddle/          ← 网页剪藏
├── CLAUDE.md              ← Wiki 架构规范
└── .obsidian/             ← Obsidian 配置
```

## 使用方式

在 Obsidian 中打开此目录作为 vault，配合 Claude Code 或 Claudian 插件使用。

### 常用命令

- `/ingest` — 将 raw/ 中的新资料编译到知识库
- `/ingest <path>` — 编译指定文件
- `/query <问题>` — 在知识库中搜索并回答
- `/lint` — 检查知识库健康度

### 推荐插件

- **Dataview** — 基于 frontmatter 查询生成动态表格
- **Local REST API** — 提供 API 供 Agent 调用
- **Marp** — Markdown 演示文稿

## 知识来源

- [Karpathy LLM Wiki Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [karpathy-llm-wiki-vault](https://github.com/jason-effi-lab/karpathy-llm-wiki-vault)

---

*创建日期：{DATE}*
