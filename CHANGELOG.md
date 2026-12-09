# Changelog

## 1.0.1 (2026-12-09)

Fewer false positives on human-written READMEs. Sixteen well-known READMEs (Linux, React, Rust, Go, Node, Vue, Kubernetes, Deno, ripgrep, FastAPI and others) now all score A or B, and every AI-written sample in the tests still scores F.

- Rhythm and structure rules (`STR001` to `STR006`, `PUN007`) only judge documents with 300+ words of prose
- `STR005` heading overload needs 8+ headings and under 30 words per heading, so README sections no longer trip it
- `STR002` needs 20+ sentences; `STR003` only compares paragraphs of 25+ words
- `PUN003` needs 4+ bold-label items and ignores bold link lists such as `**[Docs](url)**: ...`
- `PUN006` needs 4+ long headings
- `PHR001` no longer flags the ordinary "not only X but also Y"
- `PHR007` needs an editorial object (", highlighting its importance"), so literal feature descriptions (", highlighting matches with color") pass; it now also catches tails that run through a list (", fostering collaboration, transparency, and growth") and ", ensuring peace of mind"

## 1.0.0 (2026-12-08)

First release.

- 34 rules in 6 categories: assistant residue, stock phrases, vocabulary, punctuation and format, structure and rhythm, hype and vagueness
- Score from 0 to 100 with letter grades, length-normalised, with a gate that caps pasted chatbot residue at 49
- Markdown, MDX, HTML and plain text; code, URLs, tags and front matter are masked so they are never flagged or edited
- `fix` command for the mechanical tells: em dashes by context, chat citation tokens and `utm_source=chatgpt.com`, sentence-initial throat-clearing and summary tags, wordy phrases
- `guard` command that installs writing rules into AGENTS.md, CLAUDE.md, .cursorrules or Copilot instructions
- `badge` command for a README score badge
- Text, Markdown, JSON, SARIF and GitHub annotation output
- `.unbot.json` config and inline `unbot-disable` comments
- Agent Skill with audit, rewrite, guard and CI modes, a rule canon, a rewrite playbook and a voice-matching guide
- Claude Code plugin and GitHub Action
