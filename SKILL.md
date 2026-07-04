---
name: create-wiki-knowledge-base
description: |
  Create a complete Karpathy-style LLM Wiki personal knowledge base from scratch on disk, with full Obsidian vault structure, Agent Skills (ingest/query/lint/obsidian-cli/defuddle), and Git deployment. Also supports migrating custom configurations (appearance, plugins, skills, scripts) from an existing Obsidian vault into the new one — without copying any content files (assets/, raw/, wiki/).

  Trigger when the user says ANY of:
  - "create a knowledge base" / "build a wiki" / "set up a personal wiki"
  - "Karpathy LLM wiki" / "LLM wiki" / "knowledge base"
  - "create-wiki-knowledge-base" (the skill name)
  - "从零搭建知识库" / "创建个人知识库" / "建 wiki" / "迁移知识库" / "迁移配置"
  - starting a new research project that needs persistent knowledge
  - wants to organize scattered notes/articles into a structured wiki
  - wants to migrate their old vault/config to a new wiki structure

  Do NOT trigger for one-off document summaries, reading a single article, or editing existing wiki pages — those are ingest/query/lint operations handled by the sub-skills after the vault is created.
user-invocable: true
---

# create-wiki-knowledge-base

Create a Karpathy-style LLM Wiki knowledge base from scratch on disk, then deploy it to GitHub. Supports optionally **migrating custom configurations (appearance, plugins, skills, scripts) from an existing Obsidian vault** into the new one.

## The Karpathy LLM Wiki Pattern

Most people use LLMs with documents like RAG: upload files, retrieve chunks at query time, generate an answer. The LLM rediscovers knowledge from scratch every time — no accumulation.

This skill implements a different approach: the LLM **incrementally builds and maintains a persistent wiki** — a structured, interlinked collection of markdown files. When you add a new source, the LLM reads it, extracts key information, and integrates it into the existing wiki — updating entity pages, revising summaries, flagging contradictions. The knowledge is compiled once and kept current, not re-derived on every query.

The wiki is a **persistent, compounding artifact**. You curate sources and ask questions; the LLM does all the bookkeeping — summarizing, cross-referencing, filing, and maintaining consistency.

Three layers:
- **Raw sources** (`raw/`) — immutable source documents, LLM reads but never modifies
- **The wiki** (`wiki/`) — LLM-generated markdown files, LLM owns this entirely
- **The schema** (`CLAUDE.md`) — tells the LLM how the wiki is structured and what workflows to follow

For the full original concept, see [reference/karpathy-llm-wiki.md](reference/karpathy-llm-wiki.md).

## What this skill creates

The output is an Obsidian-compatible vault with this architecture:

```
your-vault/
├── CLAUDE.md              ← Wiki schema: LLM behavior rules, page formats, workflows
├── README.md              ← Project documentation
├── .gitignore
├── .obsidian/             ← Obsidian config (plugins, themes, hotkeys, appearance)
│   ├── app.json           ← Attachment path = assets/, wikilinks enabled
│   ├── appearance.json    ← Theme settings
│   ├── core-plugins.json  ← 25 core plugins enabled
│   ├── community-plugins.json  ← Dataview, Local REST API, Marp
│   ├── hotkeys.json       ← Hotkey bindings
│   └── graph.json         ← Graph view settings
│
├── assets/                ← Media attachments (images, PDFs)
├── raw/                   ← Immutable source layer (read-only for LLM)
│   ├── 01-articles/       ← Web clippings, technical articles (.md)
│   ├── 02-papers/         ← Papers, research reports, PDFs
│   ├── 03-transcripts/    ← Video/podcast transcripts
│   ├── 04-meeting_notes/  ← Meeting notes, brainstorming
│   └── 09-archive/        ← Archived (after ingest, source files moved here)
├── wiki/                  ← Compiled knowledge layer (LLM owns this)
│   ├── index.md           ← Global catalog: all pages with one-line summaries
│   ├── log.md             ← Append-only changelog (grep-friendly format)
│   ├── concepts/          ← Frameworks, methodologies, theories (TitleCase)
│   ├── entities/          ← People, companies, tools, products (TitleCase)
│   ├── sources/           ← Source summaries (kebab-case, 摘要-{slug}.md)
│   └── syntheses/         ← Deep analyses / research reports (kebab-case)
├── skills/                ← Agent Skills (full detailed SKILL.md files)
│   ├── ingest/            ← Compile raw sources into wiki + archive
│   ├── query/             ← Search wiki and synthesize answers with [[wikilinks]]
│   ├── lint/              ← Health-check: dead links, orphans, conflicts
│   ├── obsidian-cli/      ← Obsidian Local REST API integration
│   └── defuddle/          ← Web clipping to Markdown
└── .claude/skills/        ← Claude Code skill registrations
```

## Workflow

### Step 1: Gather parameters

Ask the user for up to **three** pieces of information:

1. **Target directory** — where to create the knowledge base (absolute path). Default: `~/llm-wiki` or a path relevant to their current project.
2. **GitHub repository URL** — the remote to push to (HTTPS URL like `https://github.com/username/repo.git`). The repo must already exist on GitHub, empty with no initial commit.
3. **(Optional) Source vault for migration** — ask: "Do you have an existing Obsidian vault whose custom configuration (appearance, plugins, skills, scripts) you'd like to copy into the new one? If yes, provide the path." This is optional — if they skip it, just create a fresh vault.

### Step 2: Create the file structure

Run the helper script:

```bash
python3 scripts/create-wiki-files.py /path/to/target-directory --vault-name "Your Vault Name"
```

This creates the full vault: CLAUDE.md (wiki schema), README.md, .gitignore, 6 Obsidian config files, wiki/index.md, wiki/log.md, 4 page templates (concept/entity/source/synthesis), 5 full Agent Skills (each with detailed SKILL.md), 5 Claude Code skill registrations, and all directory structure.

The script reads template files from the `templates/` directory, ensuring all sub-skills (ingest, query, lint) contain the full detailed workflow content — not stubs.

### Step 3: (Optional) Migrate from existing vault

If the user provided a source vault path in step 1, perform migration:

```bash
python3 scripts/create-wiki-files.py /path/to/target-directory --vault-name "Your Vault" --migrate-from /path/to/existing-vault
```

The migration copies **configuration only**, never content:

**Copied (general config, safe to migrate):**

| Source path | Purpose |
|---|---|
| `.obsidian/` (excluding workspace/cache) | Appearance settings, installed plugins, themes, hotkeys, snippets, graph settings |
| `.obsidian/community-plugins.json` | Merged (union of old + new plugin lists) |
| `.claude/` (skills, settings) | Claude Code registered skills and settings |
| `skills/` | Custom Agent Skills (merged, new vault defaults preserved) |
| `scripts/`, `tools/`, `bin/` | Custom tooling and helper scripts |
| Root dotfiles (`.gitignore`, `.editorconfig`, etc.) | General configuration files |

**NOT copied (content-specific, unique to each vault):**

| Excluded path | Why |
|---|---|
| `assets/` | Media files are unique to each knowledge base |
| `raw/` | Source documents are unique to each knowledge base |
| `wiki/` | Compiled wiki content is unique to each knowledge base |
| `.git/` | Version history belongs to the old vault |
| `node_modules/`, `trash/` | Runtime/temporary files |
| `CLAUDE.md` / `AGENTS.md` | New vault's schema takes precedence (do NOT overwrite) |

Report what was migrated: "Copied X Obsidian config files, Y skills, Z scripts from old vault. Merged N community plugins."

### Step 4: Initialize Git and push to GitHub

```bash
cd /path/to/target-directory
git init
git add -A
git commit -m "feat: initialize Karpathy-style LLM Wiki knowledge base"
git branch -M main
git remote add origin <github-repo-url>
git push -u origin main
```

If `git push` fails (e.g. remote has existing content), inform the user and suggest they either use `git push --force` or create a fresh empty repository.

### Step 5: Report summary

Tell the user what was created:

- Full path to the knowledge base
- Total files created
- If migration was performed: what was copied and how many items
- That the vault is ready to open in Obsidian
- Remind them to install recommended Obsidian plugins: Dataview, Local REST API, Marp (if not already migrated)
- Suggest the first action: run `/ingest` after placing source files in `raw/`
- Confirm the GitHub push was successful and provide the repo URL

## Constraints

- Do NOT modify any existing files outside the target directory. This skill creates/extends a new project.
- If the target directory already exists and is non-empty, ask the user whether to (A) overwrite, (B) merge into existing files (additive only), or (C) choose a different directory.
- The CLAUDE.md must specify 简体中文 as the wiki language. The user can change this later.
- All wiki content templates must use YAML frontmatter with `title`, `type`, `tags`, `sources`, `last_updated` fields.
- Migration must NEVER copy `assets/`, `raw/`, or `wiki/` directories — these contain content unique to each knowledge base.
- Migration must NEVER overwrite the new vault's `CLAUDE.md` — the new vault's schema is canonical.

## Bundled resources

- `scripts/create-wiki-files.py` — Python script that creates all directories and files. Reads templates from `templates/` directory. Supports `--vault-name <name>` and `--migrate-from <path>` flags.
- `templates/` — 14 template files: CLAUDE.md schema, wiki index/log, 4 page templates, 5 sub-skill SKILL.md files, vault README, .gitignore.
- `reference/karpathy-llm-wiki.md` — Original Karpathy LLM Wiki gist (full text).
- `reference/obsidian-setup.md` — Detailed Obsidian configuration guide (plugins, hotkeys, Dataview queries, Git integration).
