# Matching the author's voice

A rewrite that removes every tell but sounds like a different person has failed. Before editing, build a quick voice profile from the author's own writing.

## Where to find samples

In order of preference:

1. Writing samples the user gave you, or files they point to ("write it like my last newsletter").
2. Paragraphs in the same text that have no findings.
3. Other files by the same author in the repo (git log `--author` can find them).
4. If there's nothing, write plainly: short sentences, active voice, first person if the text uses it.

## What to note

Keep it to a few lines. Write them down before you start so you can check against them.

| Trait | Look for |
|---|---|
| Sentence length | Typical length, and how often they write very short ones |
| Person | I, we, you, or impersonal |
| Contractions | "it's" or "it is" |
| Formality | Slang, jokes, swearing, or none |
| Specificity | Do they reach for numbers, names, anecdotes? |
| Paragraphs | One-liners, or long blocks |
| Openings | Do they start with a story, a claim, a question? |
| Spelling | US or UK (keep whichever they use) |
| Punctuation habits | Parentheses, semicolons, exclamation marks |

## Applying it

- Match their average sentence length, then add variation in both directions.
- Use their person and contractions everywhere you edit.
- When you must add a connecting phrase, borrow one they already use.
- Keep their spelling variant, units and date format.
- If the author's own habit is a flagged pattern (they love em dashes, say), mention it once and ask whether to keep it. If they say keep it, add the rule to `disable` in `.unbot.json`.

## Example profile

> Short declarative sentences, often under 10 words, with one long one per paragraph. First person singular. Contractions. Concrete numbers and place names. British spelling. Dry humour, no exclamation marks. Starts sections with a fact, not a question.
