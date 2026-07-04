---
name: obsidian-cli
description: 通过 Obsidian Local REST API 插件与 Obsidian 交互，支持检索笔记、打开页面、执行命令等操作。需要先在 Obsidian 中安装 "Local REST API" 社区插件并启用。当用户需要通过 API 操作 Obsidian 或提及 REST API 时触发。
user-invocable: true
---

# obsidian-cli 技能

## 前置条件

1. 在 Obsidian 中安装 "Local REST API" 社区插件
2. 在插件设置中启用 API 并记录 API Key
3. 默认端点：`https://127.0.0.1:27124`（HTTPS）或 `http://127.0.0.1:27123`（HTTP）

## 可用操作

### 搜索笔记
```bash
curl -s -H "Authorization: Bearer <API_KEY>" \
  "https://127.0.0.1:27124/search/?query=<关键词>&vault=<vault名称>"
```

### 打开笔记
```bash
curl -s -X POST -H "Authorization: Bearer <API_KEY>" \
  -H "Content-Type: application/vnd.olrapi.note+json" \
  "https://127.0.0.1:27124/open/<文件路径>"
```

### 执行命令
```bash
curl -s -X POST -H "Authorization: Bearer <API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"command":"<命令名>"}' \
  "https://127.0.0.1:27124/commands/"
```

## 注意事项
- API Key 存储在 `.obsidian/plugins/obsidian-local-rest-api/data.json` 中
- 首次使用时需要确认 API Key 和端点地址
- 本 skill 仅作为 API 调用参考，具体操作根据用户需求灵活组合
