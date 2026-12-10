# Contributing to unbot

Thanks for helping. A few rules keep unbot accurate and fair to human writers.

## Ground rules

- **Standard library only.** `unbot.py` stays a single file with zero dependencies, running on Python 3.10+ on macOS, Linux and Windows.
- **False positives cost more than misses.** A tool that flags good writing gets switched off. Every new pattern needs real generated examples and proof that ordinary human sentences don't trip it.
- **Every rule needs tests.** Add a sentence that fires it to `RULE_SAMPLES` in `tests/test_unbot.py`, and add any near-miss human sentence to `CLEAN`.
- Rule IDs are permanent. Never renumber or reuse one. Retire a rule by removing its check and marking it retired in `references/rules.md`.
- Fixes must be safe. `fix` only handles changes that keep the meaning in every context we can think of. Anything that needs judgment belongs in the skill's rewrite pass.
- **unbot's own docs must pass unbot.** CI runs it on the README, this file and SKILL.md at a bar of 90.

## Adding a pattern

1. Open a "Missed tell" issue with three real examples, two human sentences that should not match, and the closest existing rule. Most new tells fit an existing rule.
2. Add the regex to `HIT_PATTERNS` (or a check in `_doc_rules` for document-level patterns) and the entry to `RULES`.
3. Document it in `skills/unbot/references/rules.md` under a `### RULEID` heading, and in the coverage table if it maps to a Wikipedia pattern. If a careful writer often uses the pattern on purpose, add it to `WEAK_RULES`.
4. Run it against the human READMEs in the benchmark (see "Tested on real READMEs" in the README). None may drop below B.
5. Add tests and run them:

```bash
python -m unittest discover -s tests -v
```

## Releasing

Bump the version in `unbot.py`, both plugin manifests, the Cursor manifest, SKILL.md, the README Action example and CHANGELOG.md. `TestPackage` fails until they agree.

## Reporting false positives

Open a "False positive" issue with the smallest text that reproduces it and the command you ran.
