# Changelog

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
