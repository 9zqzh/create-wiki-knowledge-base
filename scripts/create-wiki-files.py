#!/usr/bin/env python3
"""create-wiki-files.py — Generate a complete Karpathy-style LLM Wiki knowledge base.

Creates a full Obsidian vault with:
  - Three-layer architecture (raw/ → wiki/ → CLAUDE.md schema)
  - Five Agent Skills (ingest, query, lint, obsidian-cli, defuddle)
  - Obsidian configuration (.obsidian/ JSON configs)
  - Wiki templates (index, log, concept/entity/source/synthesis page templates)

Optionally migrates configuration from an existing Obsidian vault:
  - Copies .obsidian/ (plugins, themes, hotkeys, snippets, appearance)
  - Copies .claude/ (Claude Code skills and settings)
  - Copies skills/ (custom Agent Skills)
  - Copies scripts/, tools/, bin/ (custom tooling)
  - Does NOT copy assets/, raw/, wiki/ (content-specific to each vault)
  - Does NOT copy CLAUDE.md (new vault's schema takes precedence)

Usage:
    python3 create-wiki-files.py <target-dir> [--vault-name <name>] [--migrate-from <source-vault>]

Examples:
    python3 create-wiki-files.py ~/my-wiki
    python3 create-wiki-files.py ~/my-wiki --vault-name "Research Notes"
    python3 create-wiki-files.py ~/my-wiki --migrate-from ~/old-vault
    python3 create-wiki-files.py ~/my-wiki --vault-name "Research" --migrate-from ~/old-vault
"""

import os
import sys
import json
import shutil
from datetime import date
from pathlib import Path


# ─── Template resolution ───────────────────────────────────────────────────

def get_templates_dir() -> Path:
    """Find the templates directory relative to this script's location."""
    script_dir = Path(__file__).resolve().parent
    templates = script_dir.parent / "templates"
    if not templates.is_dir():
        # Fallback: look for templates/ in the same directory as the script
        templates = script_dir / "templates"
    if not templates.is_dir():
        print(f"ERROR: templates directory not found. Expected at {script_dir.parent / 'templates'}")
        sys.exit(1)
    return templates


def load_template(name: str) -> str:
    """Load a template file by name from the templates directory."""
    tdir = get_templates_dir()
    path = tdir / name
    if not path.exists():
        print(f"ERROR: template '{name}' not found at {path}")
        sys.exit(1)
    return path.read_text(encoding="utf-8")


# ─── File helpers ──────────────────────────────────────────────────────────

def write_file(path: Path, content: str):
    """Write content to a file, creating parent directories as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def copy_tree(src: Path, dst: Path, skip_names: set = None) -> int:
    """Recursively copy a directory tree, returning the number of files copied."""
    skip_names = skip_names or set()
    count = 0
    for item in src.rglob("*"):
        if item.is_file():
            rel = item.relative_to(src)
            if any(part in skip_names for part in rel.parts):
                continue
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            count += 1
    return count


# ─── Obsidian config generation ────────────────────────────────────────────

def gen_obsidian_configs() -> dict:
    """Generate Obsidian JSON configuration files."""
    configs = {}

    # app.json — core app settings
    configs[".obsidian/app.json"] = json.dumps({
        "attachmentFolderPath": "assets",
        "newFileLocation": "current",
        "alwaysUpdateLinks": True,
        "newLinkFormat": "shortest",
        "useMarkdownLinks": False,
        "showUnsupportedFiles": True,
        "promptDelete": False
    }, indent=2, ensure_ascii=False) + "\n"

    # appearance.json — theme settings
    configs[".obsidian/appearance.json"] = json.dumps({
        "baseFontSize": 16,
        "theme": "obsidian",
        "cssTheme": "",
        "interfaceFontFamily": "",
        "monospaceFontFamily": "",
        "textFontFamily": ""
    }, indent=2, ensure_ascii=False) + "\n"

    # core-plugins.json — enable core plugins
    configs[".obsidian/core-plugins.json"] = json.dumps({
        "file-explorer": True,
        "global-search": True,
        "switcher": True,
        "graph": True,
        "backlink": True,
        "canvas": True,
        "outgoing-link": True,
        "tag-pane": True,
        "properties": True,
        "page-preview": True,
        "daily-notes": True,
        "templates": True,
        "note-composer": True,
        "command-palette": True,
        "slash-command": True,
        "editor-status": True,
        "bookmarks": True,
        "markdown-importer": True,
        "word-count": True,
        "slides": True,
        "audio-recorder": True,
        "workspaces": True,
        "file-recovery": True,
        "outline": True,
        "bases": True
    }, indent=2) + "\n"

    # community-plugins.json — recommended community plugins
    configs[".obsidian/community-plugins.json"] = json.dumps(
        ["dataview", "obsidian-local-rest-api", "obsidian-marp"]
    ) + "\n"

    # hotkeys.json — useful hotkey bindings
    configs[".obsidian/hotkeys.json"] = json.dumps({
        "editor:insert-embed": [],
        "editor:open-link-in-new-leaf": [],
        "graph:open": [],
        "markdown-exporter:export-to-pdf": []
    }, indent=2) + "\n"

    # graph.json — graph view settings
    configs[".obsidian/graph.json"] = json.dumps({
        "collapse-filter": True,
        "search": "",
        "showTags": True,
        "showAttachments": False,
        "hideUnresolved": True,
        "collapseOrphans": True,
        "collapse-color-groups": True,
        "colorGroups": [],
        "collapse-display": True,
        "showArrow": True,
        "textFadeMultiplier": 0,
        "nodeSizeMultiplier": 1,
        "lineSizeMultiplier": 1
    }, indent=2) + "\n"

    return configs


# ─── Vault creation ────────────────────────────────────────────────────────

# Directories to create (empty)
VAULT_DIRS = [
    "assets",
    "raw/01-articles",
    "raw/02-papers",
    "raw/03-transcripts",
    "raw/04-meeting_notes",
    "raw/09-archive",
    "wiki/concepts",
    "wiki/entities",
    "wiki/sources",
    "wiki/syntheses",
]

# Template file mappings: (template_name, vault_relative_path)
TEMPLATE_MAPPINGS = [
    ("CLAUDE.md",                "CLAUDE.md"),
    ("vault-readme.md",          "README.md"),
    ("vault-gitignore",          ".gitignore"),
    ("wiki-index.md",            "wiki/index.md"),
    ("wiki-log.md",              "wiki/log.md"),
    ("concept-template.md",      "wiki/concepts/_template.md"),
    ("entity-template.md",       "wiki/entities/_template.md"),
    ("source-template.md",       "wiki/sources/_template.md"),
    ("synthesis-template.md",    "wiki/syntheses/_template.md"),
]

# Skill template mappings: (template_name, vault_skill_path, vault_claude_path)
SKILL_MAPPINGS = [
    ("ingest-skill.md",          "skills/ingest/SKILL.md",        ".claude/skills/ingest/README.md"),
    ("query-skill.md",           "skills/query/SKILL.md",         ".claude/skills/query/README.md"),
    ("lint-skill.md",            "skills/lint/SKILL.md",          ".claude/skills/lint/README.md"),
    ("obsidian-cli-skill.md",    "skills/obsidian-cli/SKILL.md",  ".claude/skills/obsidian-cli/README.md"),
    ("defuddle-skill.md",        "skills/defuddle/SKILL.md",      ".claude/skills/defuddle/README.md"),
]


def create_vault(target: Path, vault_name: str, today: str) -> int:
    """Create the full vault structure at the target path. Returns file count."""
    file_count = 0

    # 1. Create empty directories
    for d in VAULT_DIRS:
        (target / d).mkdir(parents=True, exist_ok=True)

    # 2. Write template-based files
    for template_name, vault_path in TEMPLATE_MAPPINGS:
        content = load_template(template_name)
        # Replace placeholders
        content = content.replace("{DATE}", today)
        content = content.replace("{VAULT_NAME}", vault_name)
        write_file(target / vault_path, content)
        file_count += 1

    # 3. Write Agent Skills (from templates)
    for template_name, skill_path, claude_path in SKILL_MAPPINGS:
        content = load_template(template_name)
        write_file(target / skill_path, content)
        # Create a placeholder README in .claude/skills/
        skill_name = Path(skill_path).parent.name
        write_file(target / claude_path, f"# {skill_name}\nManaged by Claude Code.\n")
        file_count += 2

    # 4. Write Obsidian config files
    configs = gen_obsidian_configs()
    for path, content in configs.items():
        write_file(target / path, content)
        file_count += 1

    return file_count


# ─── Migration ─────────────────────────────────────────────────────────────

# Content directories that must NOT be migrated (vault-specific)
CONTENT_DIRS = {"assets", "raw", "wiki", ".git", "node_modules", "trash", ".trash"}

# Files within .obsidian/ that should be skipped (session-specific)
OBSIDIAN_SKIP_FILES = {"workspace", "workspace.json", "cache"}

# File at vault root that should NOT be overwritten (new vault's version takes precedence)
PROTECTED_FILES = {"CLAUDE.md", "AGENTS.md"}


def migrate_vault(src: Path, dst: Path) -> dict:
    """Migrate configuration from an existing Obsidian vault.

    Copies: .obsidian/ (plugins, themes, hotkeys, snippets, appearance),
            .claude/ (skills, settings), skills/, scripts/, tools/, bin/,
            and any other root-level config files.
    Does NOT copy: assets/, raw/, wiki/, .git/, node_modules/, trash/
    Does NOT overwrite: CLAUDE.md, AGENTS.md (new vault's schema takes precedence)

    Returns a summary dict with counts.
    """
    summary = {
        "obsidian_files": 0,
        "plugins_merged": False,
        "claude_files": 0,
        "skills_files": 0,
        "scripts_files": 0,
        "root_config_files": 0,
        "skipped_content_dirs": list(CONTENT_DIRS),
        "skipped_protected": [],
    }

    if not src.is_dir():
        print(f"  WARNING: Source vault '{src}' not found, skipping migration.")
        return summary

    # 1. Migrate .obsidian/ directory
    obs_src = src / ".obsidian"
    obs_dst = dst / ".obsidian"
    if obs_src.is_dir():
        count = 0
        for item in obs_src.rglob("*"):
            if not item.is_file():
                continue
            rel = item.relative_to(obs_src)
            # Skip session-specific files
            if rel.name in OBSIDIAN_SKIP_FILES or "cache" in str(rel):
                continue
            # Handle community-plugins.json separately (merge instead of overwrite)
            if rel.name == "community-plugins.json":
                continue
            target = obs_dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            count += 1
        summary["obsidian_files"] = count
        print(f"  Copied .obsidian/: {count} files")

        # Merge community-plugins.json (union of both lists)
        sp = obs_src / "community-plugins.json"
        dp = obs_dst / "community-plugins.json"
        if sp.exists():
            try:
                src_plugins = json.loads(sp.read_text(encoding="utf-8"))
                dst_plugins = json.loads(dp.read_text(encoding="utf-8")) if dp.exists() else []
                merged = list(dict.fromkeys(src_plugins + dst_plugins))  # union, preserve order
                dp.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
                summary["plugins_merged"] = True
                added = len(merged) - len(dst_plugins)
                print(f"  Merged community-plugins.json: +{added} plugins from old vault")
            except Exception as e:
                print(f"  Note: could not merge community-plugins.json: {e}")

    # 2. Migrate .claude/ directory (skills, settings)
    claude_src = src / ".claude"
    claude_dst = dst / ".claude"
    if claude_src.is_dir():
        # Merge .claude/skills/ (copy old vault skills, don't remove new ones)
        count = copy_tree(claude_src, claude_dst, skip_names={"cache"})
        # Don't double-count skills that already exist
        summary["claude_files"] = count
        print(f"  Copied .claude/: {count} files")

    # 3. Migrate skills/ directory (custom Agent Skills)
    skills_src = src / "skills"
    skills_dst = dst / "skills"
    if skills_src.is_dir():
        count = copy_tree(skills_src, skills_dst)
        summary["skills_files"] = count
        print(f"  Copied skills/: {count} files")

    # 4. Migrate scripts/, tools/, bin/ directories (custom tooling)
    for tool_dir in ["scripts", "tools", "bin"]:
        tool_src = src / tool_dir
        if tool_src.is_dir():
            tool_dst = dst / tool_dir
            count = copy_tree(tool_src, tool_dst)
            summary["scripts_files"] += count
            print(f"  Copied {tool_dir}/: {count} files")

    # 5. Migrate root-level config files (except protected ones and content dirs)
    for item in src.iterdir():
        if item.is_file():
            name = item.name
            if name in PROTECTED_FILES:
                summary["skipped_protected"].append(name)
                continue
            if name.startswith("."):
                # Copy dotfiles like .gitignore, .editorconfig, etc.
                target_file = dst / name
                if not target_file.exists():
                    shutil.copy2(item, target_file)
                    summary["root_config_files"] += 1
                    print(f"  Copied root config: {name}")

    # Report what was NOT copied
    print(f"  Skipped content dirs: {', '.join(CONTENT_DIRS)}")
    if summary["skipped_protected"]:
        print(f"  Protected (not overwritten): {', '.join(summary['skipped_protected'])}")

    return summary


# ─── Main ──────────────────────────────────────────────────────────────────

def main():
    target_path = None
    vault_name = "个人知识库"
    migrate_from = None

    # Parse arguments
    i = 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == "--migrate-from" and i + 1 < len(sys.argv):
            migrate_from = sys.argv[i + 1]
            i += 2
        elif a == "--vault-name" and i + 1 < len(sys.argv):
            vault_name = sys.argv[i + 1]
            i += 2
        elif a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        elif target_path is None:
            target_path = a
            i += 1
        else:
            print(f"Unknown argument: {a}")
            print("Usage: python3 create-wiki-files.py <target-dir> [--vault-name <name>] [--migrate-from <source-vault>]")
            sys.exit(1)

    if not target_path:
        print("Usage: python3 create-wiki-files.py <target-dir> [--vault-name <name>] [--migrate-from <source-vault>]")
        sys.exit(1)

    target = Path(target_path).resolve()

    # Safety check: don't overwrite existing non-empty directory
    if target.exists() and any(target.iterdir()):
        if migrate_from:
            print(f"WARNING: '{target}' exists and is non-empty. Migration will merge into existing files.")
            response = input("Continue? [y/N]: ").strip().lower()
            if response != "y":
                print("Aborted.")
                sys.exit(0)
        else:
            print(f"ERROR: '{target}' exists and is not empty.")
            print("Use --migrate-from to merge into an existing directory, or choose an empty target.")
            sys.exit(1)

    target.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()

    # ── Phase 1: Create vault structure ──
    print(f"\n{'='*60}")
    print(f"  Creating LLM Wiki knowledge base")
    print(f"  Target: {target}")
    print(f"  Name: {vault_name}")
    print(f"  Date: {today}")
    print(f"{'='*60}\n")

    print("Phase 1: Creating vault structure...")
    file_count = create_vault(target, vault_name, today)
    print(f"  Created {file_count} files")

    # ── Phase 2: Migration (optional) ──
    if migrate_from:
        src = Path(migrate_from).resolve()
        print(f"\nPhase 2: Migrating configuration from existing vault...")
        print(f"  Source: {src}")
        summary = migrate_vault(src, target)

        total_migrated = (
            summary["obsidian_files"] +
            summary["claude_files"] +
            summary["skills_files"] +
            summary["scripts_files"] +
            summary["root_config_files"]
        )
        print(f"\n  Migration complete: {total_migrated} files copied")
        if summary["plugins_merged"]:
            print(f"  Community plugins merged (union of old + new)")
    else:
        print(f"\nPhase 2: Skipped (no --migrate-from specified)")

    # ── Summary ──
    total_files = sum(1 for _ in target.rglob("*") if _.is_file())
    print(f"\n{'='*60}")
    print(f"  LLM Wiki knowledge base created successfully!")
    print(f"  Location: {target}")
    print(f"  Total files: {total_files}")
    print(f"{'='*60}")
    print(f"\n  Next steps:")
    print(f"    1. Open '{target}' in Obsidian as a vault")
    print(f"    2. Install recommended community plugins (Dataview, Local REST API, Marp)")
    if migrate_from:
        print(f"    3. Configuration migrated from old vault (review and adjust as needed)")
    print(f"    3. Add source files to raw/01-articles/ or raw/02-papers/")
    print(f"    4. Run /ingest to compile sources into the wiki")
    print(f"    5. Run /query to search your knowledge base")
    print(f"    6. Run /lint periodically to check wiki health")


if __name__ == "__main__":
    main()
