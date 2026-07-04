# create-wiki-knowledge-base

A [QoderWork](https://docs.qoder.com/qoderwork/introduction) Agent Skill that creates a complete [Karpathy-style LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) personal knowledge base from scratch — with full Obsidian vault structure, five Agent Skills, and optional configuration migration from an existing vault.

## What it does

Instead of RAG (rediscovering knowledge from scratch on every query), this skill creates a vault where the LLM **incrementally builds and maintains a persistent wiki** — a structured, interlinked collection of markdown files that sits between you and your raw sources. The wiki is a compounding artifact: cross-references are already there, contradictions are flagged, and synthesis reflects everything you've read.

You curate sources and ask questions. The LLM does the bookkeeping.

## Features

- **One-command vault creation** — full directory structure, CLAUDE.md schema, Obsidian config, and 5 Agent Skills
- **Five sub-skills included**: `ingest` (compile sources → wiki), `query` (search + synthesize), `lint` (health-check), `obsidian-cli` (REST API), `defuddle` (web clipping)
- **Config migration** — copy appearance, plugins, skills, and scripts from an old Obsidian vault without touching content files
- **Git-ready** — initialize and push to GitHub in one workflow

## Installation

### As a QoderWork Skill

Clone this repo into your QoderWork skills directory:

```bash
git clone https://github.com/9zqzh/create-wiki-knowledge-base.git ~/.qoderworkcn/skills/create-wiki-knowledge-base
```

### As a standalone tool

Clone anywhere and use the script directly:

```bash
git clone https://github.com/9zqzh/create-wiki-knowledge-base.git
cd create-wiki-knowledge-base
python3 scripts/create-wiki-files.py ~/my-wiki --vault-name "My Knowledge Base"
```

## Usage

### Create a new vault

```bash
python3 scripts/create-wiki-files.py /path/to/vault --vault-name "Research Notes"
```

### Create and migrate from an existing vault

```bash
python3 scripts/create-wiki-files.py /path/to/new-vault --migrate-from /path/to/old-vault
```

Migration copies:
- `.obsidian/` — appearance, plugins, themes, hotkeys, snippets
- `.claude/` — Claude Code skills and settings
- `skills/` — custom Agent Skills
- `scripts/`, `tools/`, `bin/` — custom tooling
- Root config files (`.gitignore`, etc.)

Migration does NOT copy (content-specific to each vault):
- `assets/` — media files
- `raw/` — source documents
- `wiki/` — compiled wiki content
- `CLAUDE.md` — new vault's schema takes precedence

### Initialize Git and push

```bash
cd /path/to/vault
git init
git add -A
git commit -m "feat: initialize LLM Wiki knowledge base"
git remote add origin https://github.com/username/repo.git
git push -u origin main
```

## Vault structure

```
your-vault/
├── CLAUDE.md              ← Wiki schema (LLM behavior rules)
├── README.md              ← Project documentation
├── .gitignore
├── .obsidian/             ← Obsidian config
├── assets/                ← Media attachments
├── raw/                   ← Immutable source layer
│   ├── 01-articles/       ← Web clippings
│   ├── 02-papers/         ← Papers, PDFs
│   ├── 03-transcripts/    ← Video/podcast transcripts
│   ├── 04-meeting_notes/  ← Meeting notes
│   └── 09-archive/        ← Post-ingest archive
├── wiki/                  ← Compiled knowledge (LLM-owned)
│   ├── index.md           ← Global catalog
│   ├── log.md             ← Append-only changelog
│   ├── concepts/          ← Frameworks, methodologies
│   ├── entities/          ← People, companies, tools
│   ├── sources/           ← Source summaries
│   └── syntheses/         ← Deep analyses
├── skills/                ← Agent Skills
│   ├── ingest/            ← Compile raw → wiki
│   ├── query/             ← Search and answer
│   ├── lint/              ← Health check
│   ├── obsidian-cli/      ← Obsidian API
│   └── defuddle/          ← Web clipping
└── .claude/skills/        ← Claude Code registrations
```

## Three core operations

After the vault is created, the LLM maintains it through three operations:

| Command | Description |
|---|---|
| `/ingest` or `/ingest <path>` | Read raw sources, extract entities/concepts, write wiki pages, update index + log, archive source |
| `/query <question>` | Search wiki/index, read relevant pages, synthesize answer with [[wikilink]] citations |
| `/lint` | Scan for dead links, orphan pages, unsynced index, knowledge conflicts |

## Recommended Obsidian plugins

| Plugin | Purpose |
|---|---|
| Dataview | Dynamic queries over YAML frontmatter |
| Local REST API | HTTP API for LLM Agent integration |
| Marp | Markdown slide decks from wiki content |
| Web Clipper | Browser extension for web → Markdown |

See [reference/obsidian-setup.md](reference/obsidian-setup.md) for detailed setup instructions.

## Repo contents

```
create-wiki-knowledge-base/
├── SKILL.md                          ← QoderWork skill definition
├── README.md                         ← This file
├── scripts/
│   └── create-wiki-files.py          ← Vault creation script
├── templates/                        ← Template files (read by the script)
│   ├── CLAUDE.md                     ← Wiki schema template
│   ├── vault-readme.md               ← Vault README template
│   ├── vault-gitignore               ← Vault .gitignore template
│   ├── wiki-index.md                 ← wiki/index.md template
│   ├── wiki-log.md                   ← wiki/log.md template
│   ├── concept-template.md           ← wiki/concepts/_template.md
│   ├── entity-template.md            ← wiki/entities/_template.md
│   ├── source-template.md            ← wiki/sources/_template.md
│   ├── synthesis-template.md         ← wiki/syntheses/_template.md
│   ├── ingest-skill.md               ← skills/ingest/SKILL.md
│   ├── query-skill.md                ← skills/query/SKILL.md
│   ├── lint-skill.md                 ← skills/lint/SKILL.md
│   ├── obsidian-cli-skill.md         ← skills/obsidian-cli/SKILL.md
│   └── defuddle-skill.md             ← skills/defuddle/SKILL.md
└── reference/                        ← Reference documentation
    ├── karpathy-llm-wiki.md          ← Original Karpathy gist (full text)
    └── obsidian-setup.md             ← Detailed Obsidian setup guide
```

## Credits

- [Karpathy's LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) — the core concept and architecture
- [jason-effi-lab/karpathy-llm-wiki-vault](https://github.com/jason-effi-lab/karpathy-llm-wiki-vault) — reference implementation with detailed sub-skill content

## License

MIT
