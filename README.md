<p align="center"><img src="docs/banner.png" alt="unbot: make your writing stop sounding like a bot" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-f6f3ec?style=flat-square"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f6f3ec?style=flat-square">
  <img alt="zero dependencies" src="https://img.shields.io/badge/dependencies-0-1f8f55?style=flat-square">
  <img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-Claude%20Code%20%7C%20claude.ai-1f8f55?style=flat-square">
  <a href="https://github.com/aijacob/unbot/actions"><img alt="ci" src="https://img.shields.io/github/actions/workflow/status/aijacob/unbot/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="https://github.com/aijacob/unbot"><img alt="unbot score for this README" src="https://img.shields.io/badge/unbot-A%20100%2F100-2ea44f?style=flat-square"></a>
</p>

# unbot

**A linter for writing that sounds like a bot.** unbot scans your READMEs, docs, blog posts and landing pages for the patterns readers now recognise as AI-generated, scores them from 0 to 100, fixes the mechanical ones, and has your agent rewrite the rest in your own voice.

```bash
curl -O https://raw.githubusercontent.com/aijacob/unbot/main/skills/unbot/scripts/unbot.py
python3 unbot.py audit README.md docs/
```

One Python file. No install, no API key, no network. It ships four ways from this repo:

- **An Agent Skill** for Claude Code, claude.ai and any Agent Skills client. It runs the audit, then rewrites flagged passages without losing a single fact.
- **A CLI** that audits, auto-fixes, prints a README badge and writes SARIF for code scanning.
- **A GitHub Action** that annotates the offending lines in a pull request and fails below your bar.
- **Guard rules** that `unbot guard` writes into AGENTS.md, CLAUDE.md or .cursorrules, so your coding agent stops producing the patterns at all.

<p align="center"><img src="docs/screenshots/audit-terminal.png" alt="unbot audit output: a launch post scores 2/100 F, with chat tracking artifacts, contrast templates, stock openers and closers, and a fix for every finding" width="88%"></p>

## Why

People have learned to spot generated text in about a sentence. Once they do, they stop trusting the rest of the page, including the parts a person wrote with care.

The giveaways are mechanical, which means a tool can catch them:

<!-- unbot-disable -->
- A `?utm_source=chatgpt.com` left on a link, or "I hope this helps!" at the bottom of a blog post.
- The same sentence shapes on every page: the "it's not X, it's Y" contrast, the "No X. No Y. Just Z." beat, the question answered by itself.
- A handful of words used far more by models than by people, an em dash in every other sentence, and every list in threes with a bold label on each item.
- Sentences that all run about the same length.
<!-- unbot-enable -->

unbot finds them, tells you why each one reads as machine-made, and fixes what can be fixed safely.

## Before and after

The same launch post, before and after the skill's rewrite pass. Every fact in the original is still there; nothing new was made up. Where the post needed a number it never had, the rewrite leaves a `TODO(unbot)` note for the author.

<p align="center"><img src="docs/screenshots/before-after.png" alt="Before: 2/100 F with 29 highlighted findings. After: 100/100 A with the same facts and no invented numbers" width="100%"></p>

Source files: [`before.md`](docs/examples/before.md) and [`after.md`](docs/examples/after.md).

## What it checks

<!-- unbot-disable -->
| Category | Examples | Rules |
|---|---|---:|
| Assistant residue | "Certainly!", "I hope this helps", `utm_source=chatgpt.com`, `oaicite` tokens, `[Insert name]` | 4 |
| Stock phrases | "In today's fast-paced world", "it's not just X, it's Y", "Let's dive in", "In conclusion", ", highlighting its importance" | 9 |
| Vocabulary | delve, tapestry, testament, realm, robust, seamless, leverage, Moreover, truly, "in order to" | 5 |
| Punctuation and format | em dashes, bold-label bullet lists, emoji bullets, Title Case Headings, bold everywhere | 7 |
| Structure and rhythm | lists of three, monotone sentence length, uniform paragraphs, hedge stacking | 6 |
| Hype and vagueness | unparalleled, world-class, "studies show" with no source, "one of the leading" | 3 |
<!-- unbot-enable -->

**The gate.** Chatbot residue, citation artifacts and unfilled placeholders cap the score at 49 however clean the rest is. Pasted chat output should never ship.

**Code is never touched.** Fenced and inline code, URLs, link targets, HTML tags, `<script>`, `<style>`, `<pre>` and front matter are masked before any rule runs.

All 34 rules, with the reasoning for each: [`references/rules.md`](skills/unbot/references/rules.md). Or run `unbot rules` and `unbot explain PHR001`.

## Quick start

### Claude Code (plugin)

```bash
claude plugin marketplace add aijacob/unbot
claude plugin install unbot@unbot
```

Then ask: *"unbot this README"*, *"does this post sound like AI?"*, *"rewrite docs/launch.md so it sounds like me"*, or run `/unbot:unbot`.

### claude.ai (skill upload)

Download `unbot.skill` from the [latest release](https://github.com/aijacob/unbot/releases) and upload it in the Skills section of your settings. Then paste a draft and ask Claude to unbot it.

### Any Agent Skills client

Copy `skills/unbot/` into your agent's skills folder (for Claude Code: `~/.claude/skills/unbot/`).

### CLI

Python 3.10+ on macOS, Linux or Windows (use `py` on Windows).

```bash
python3 unbot.py audit README.md docs/                 # score files and folders
python3 unbot.py audit . --fail-under 80               # exit 1 below 80
python3 unbot.py audit --stdin < draft.txt             # pasted text
python3 unbot.py fix docs/                             # preview safe fixes as a diff
python3 unbot.py fix docs/ --write                     # apply them
python3 unbot.py audit docs/ --format md|json|sarif|github
python3 unbot.py badge README.md                       # Markdown badge with your score
python3 unbot.py guard --write AGENTS.md               # install writing rules for agents
python3 unbot.py rules                                 # list every rule
```

`fix` only makes changes that keep the meaning: em dashes replaced by context, chat tracking parameters and citation tokens removed, sentence-initial throat-clearing and summary tags dropped, wordy phrases shortened. Everything else needs judgment, which is what the skill is for.

### GitHub Action

```yaml
name: writing
on: [pull_request]
jobs:
  unbot:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: aijacob/unbot@v1.0.1
        with:
          paths: "README.md docs/"
          fail-under: 80
```

The report goes to the job summary, findings are annotated on the lines in the PR, and the job fails below `fail-under`. Outputs: `score`, `grade`, `findings`. Set `sarif: true` and add `github/codeql-action/upload-sarif` to send findings to code scanning.

<p align="center"><img src="docs/screenshots/ci-summary.png" alt="unbot report in a GitHub Actions job summary: score, category table and findings with fixes" width="70%"></p>

### Stop it at the source

```bash
python3 unbot.py guard --write AGENTS.md
```

This adds a short "Writing rules (unbot)" block between markers in AGENTS.md, CLAUDE.md, .cursorrules, GEMINI.md or `.github/copilot-instructions.md`. Run it again to update the block in place.

### Show your score

```bash
python3 unbot.py badge README.md
```

prints a badge like the one at the top of this page. If your README scores an A, put it on.

## Configuration

`.unbot.json` in the directory you run from:

```json
{
  "disable": ["PUN001"],
  "allow_words": ["robust"],
  "extra_words": ["synergize"],
  "exclude": ["CHANGELOG.md", "docs/legal/*"],
  "fail_under": 80
}
```

Inline, in Markdown or HTML comments: `<!-- unbot-disable-next-line VOC002 -->`, `<!-- unbot-disable -->` and `<!-- unbot-enable -->` around a region, or `<!-- unbot-disable-file -->`.

## What the skill adds on top of the CLI

The detector finds patterns. The skill makes the model do the part a script can't:

1. Triage: gates first, then the patterns readers notice, then density of vocabulary and punctuation.
2. Voice profile: it reads the parts of your text with no findings (or samples you give it) and notes your sentence length, person, contractions and spelling, so the rewrite sounds like you ([`voice.md`](skills/unbot/references/voice.md)).
3. Rewrite: restructure each flagged sentence around the one concrete thing it says. It keeps every number, name, link and caveat, and never invents a fact. Missing specifics become `TODO(unbot)` notes ([`rewrite-playbook.md`](skills/unbot/references/rewrite-playbook.md)).
4. Verify: re-run the audit and report the score before and after, what changed and what was kept on purpose.

## Tested on real READMEs

A linter that flags good writing gets switched off, so every release is checked against well-known READMEs written by people. In 1.0.1 all sixteen score A or B. Every AI-written sample in the test suite scores F.

| README | Score | README | Score |
|---|---:|---|---:|
| torvalds/linux | 100 A | sindresorhus/awesome | 94 A |
| facebook/react | 100 A | nodejs/node | 93 A |
| golang/go | 100 A | BurntSushi/ripgrep | 92 A |
| kubernetes/kubernetes | 100 A | microsoft/vscode | 91 A |
| jqlang/jq | 100 A | rust-lang/rust | 88 B |
| denoland/deno | 94 A | pallets/flask | 88 B |
| vuejs/core | 94 A | astral-sh/uv | 87 B |
| ohmyzsh/ohmyzsh | 87 B | tiangolo/fastapi | 86 B |

If unbot flags something a person wrote well, [open an issue](https://github.com/aijacob/unbot/issues/new?template=false-positive.md) with the text that tripped it.

## What unbot is not

- Not an AI detector. It can't tell who wrote a text and never claims to. Humans trip these patterns too, and that's the point: the patterns read badly whoever wrote them.
- Not a detector-evasion tool. It's for writing that people will read. If a course or publication requires you to disclose AI use, unbot doesn't change that.
- Not a style guide. Your house style wins. Turn off any rule that disagrees with it.

## FAQ

**Will it flag my writing even though I wrote it myself?**
Sometimes, but rarely by much. A low-severity hit (one em dash, one buzzword) costs almost nothing, and the rhythm rules only judge documents long enough to measure. The score drops hard only when the patterns pile up, which is what readers react to as well. See [Tested on real READMEs](#tested-on-real-readmes).

**Why are em dashes on the list? Writers used them long before chatbots.**
They did, and one em dash is just punctuation. The habit of one per paragraph is now the most cited tell. unbot weighs a single dash lightly and flags the habit separately. Disable `PUN001` if your style guide likes them.

**How is this different from Vale, write-good or alex?**
Those check general style rules and inclusive language. unbot targets one specific problem, text that reads as generated, with a score, auto-fixes, an agent rewrite pass and agent guard rules. They work well together.

**Does it work on other languages?**
English only for now. The structure rules (rhythm, lists, punctuation) partly carry over; the phrase lists don't.

**Why Python?**
One file, standard library only, runs wherever Claude Code, a CI runner or a laptop already has Python. Nothing to install and no supply chain.

## Contributing

New patterns and false-positive reports are the most useful contributions. Each new pattern needs three real examples and two human sentences it must not flag. See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
python -m unittest discover -s tests -v
```

## Author

Built by **[Athul Iyju Jacob](https://athuliyjujacob.com)**, marketing lead and independent researcher on brand visibility in AI-generated answers. Also by him: [citable](https://github.com/aijacob/citable), a GEO audit for AI answer engines.

[MIT](LICENSE) © 2026 Athul Iyju Jacob
