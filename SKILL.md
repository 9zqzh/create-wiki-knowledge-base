---
name: create-wiki-knowledge-base
description: |
  From zero to deployed: create a complete Karpathy-style LLM Wiki personal knowledge base on disk and push it to GitHub. Also supports migrating custom skills/plugins/config from an existing vault into the new one.

  Trigger when the user says ANY of:
  - "create a knowledge base" / "build a wiki" / "set up a personal wiki"
  - "Karpathy LLM wiki" / "LLM wiki" / "knowledge base"
  - "create-wiki-knowledge-base" (the skill name)
  - "从零搭建知识库" / "创建个人知识库" / "建 wiki" / "迁移知识库"
  - starting a new research project that needs persistent knowledge
  - wants to organize scattered notes/articles into a structured wiki
  - wants to migrate their old vault/config to a new wiki structure

  Do NOT trigger for one-off document summaries, reading a single article, or editing existing wiki pages — those are ingest/query/lint operations.
user-invocable: true
---

# create-wiki-knowledge-base

Create a Karpathy-style LLM Wiki knowledge base from scratch on disk, then deploy it to GitHub. Supports optionally **migrating custom configurations (skills, plugins, scripts, etc.) from an existing vault** into the new one.

## Why this approach works

Karpathy's LLM Wiki pattern solves the fundamental problem of personal knowledge bases: maintenance cost. Traditional wikis fail because updating cross-references, keeping summaries current, and maintaining consistency across pages is tedious work that humans abandon. This pattern gives the LLM ownership of the wiki layer — it creates pages, updates them when new sources arrive, maintains cross-references, and keeps everything consistent. You curate sources and ask questions; the LLM does the bookkeeping.

## What this skill creates

The output is an Obsidian-compatible vault with this architecture:

```
your-vault/
├── CLAUDE.md              ← Schema: tells the LLM how to maintain the wiki
├── README.md              ← Project documentation
├── .gitignore
├── .obsidian/             ← Obsidian config (auto-detect as vault)
│
├── assets/                ← Media attachments (images, PDFs)
├── raw/                   ← Immutable source layer (read-only for LLM)
│   ├── 01-articles/
│   ├── 02-papers/
│   ├── 03-transcripts/
│   ├── 04-meeting_notes/
│   └── 09-archive/
├── wiki/                  ← Compiled knowledge layer (LLM owns this)
│   ├── index.md           ← Global catalog
│   ├── log.md             ← Append-only changelog
│   ├── concepts/          ← Frameworks, methodologies, theories
│   ├── entities/          ← People, companies, tools, products
│   ├── sources/           ← Source summaries
│   └── syntheses/         ← Deep analyses / research reports
├── skills/                ← Agent skills for workflows
│   ├── ingest/            ← Compile raw sources into wiki
│   ├── query/             ← Search and synthesize answers
│   ├── lint/              ← Health-check the wiki
│   ├── obsidian-cli/      ← Obsidian REST API integration
│   └── defuddle/          ← Web clipping to Markdown
└── .claude/skills/        ← Reserved for Claude Code
```

## Workflow

### Step 1: Gather parameters

Ask the user for up to **three** pieces of information:

1. **Target directory** — where to create the knowledge base (absolute path). Default: `~/llm-wiki` or a path relevant to their current project.
2. **GitHub repository URL** — the remote to push to (HTTPS URL like `https://github.com/username/repo.git`). The repo must already exist on GitHub, empty with no initial commit.
3. **(Optional) Source vault for migration** — ask: "Do you have an existing Obsidian vault / old LLM wiki whose custom skills, plugins, scripts, or config you'd like to copy into the new one? If yes, provide the path." This is optional — if they skip it, just create a fresh vault.

### Step 2: Create the file structure

Run the helper script:

```bash
python3 scripts/create-wiki-files.py /path/to/target-directory
```

This creates all 22 files: CLAUDE.md, README.md, .gitignore, .obsidian config, wiki/index.md, wiki/log.md, 4 template pages, 5 Agent Skills, and .claude/skills placeholder READMEs.

### Step 3: (Optional) Migrate from existing vault

If the user provided a source vault path in step 1, perform migration:

```bash
python3 scripts/create-wiki-files.py /path/to/target-directory --migrate-from /path/to/existing-vault
```

When this flag is set, the script copies the following from the source vault into the new one (overwriting any conflicting files with the source version):

| Source path in old vault | Destination in new vault | Purpose |
|---|---|---|
| `.obsidian/` config directory | `.obsidian/` | Plugins, themes, hotkeys, snippets |
| `skills/` (if exists) | `skills/` (merged) | Custom Agent Skills |
| `.claude/skills/` (if exists) | `.claude/skills/` (merged) | Claude Code registered skills |
| `.claude/settings.json` | `.claude/settings.json` | Claude Code settings |
| Custom scripts/helpers | — | Scans for any `scripts/`, `tools/`, `bin/` at vault root and copies them |

**Important rules for migration:**
- **Never copy** `raw/`, `wiki/`, `node_modules/`, `.git/`, or any user-generated content — only copy configuration and tooling.
- **The CLAUDE.md** from the new vault always takes precedence (do NOT overwrite it with the old one), because it's the canonical schema for the Karpathy wiki structure.
- **The skills/ directory** is merged: old vault skills are copied in, but new vault default skills (ingest/query/lint/obsidian-cli/defuddle) are NOT removed even if the old vault doesn't have them.
- Report what was migrated: "Copied X skills, Y plugins, Z config files from old vault."

### Step 4: Initialize Git and push to GitHub

```bash
cd <target-directory>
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
- Remind them to install recommended Obsidian plugins: Dataview, Local REST API, Marp
- Suggest the first action: run `/ingest` after placing source files in `raw/`
- Confirm the GitHub push was successful and provide the repo URL

## Constraints

- Do NOT modify any existing files outside the target directory. This skill creates/extends a new project.
- If the target directory already exists and is non-empty, ask the user whether to (A) overwrite, (B) merge into existing files (additive only), or (C) choose a different directory.
- The CLAUDE.md must specify 简体中文 as the wiki language. The user can change this later.
- All wiki content templates must use YAML frontmatter with `title`, `type`, `tags`, `sources`, `last_updated` fields.

## Bundled resources

- `scripts/create-wiki-files.py` — Python script that creates all directories and files. Run with target directory as sole argument. Supports `--migrate-from <path>` for vault migration.
