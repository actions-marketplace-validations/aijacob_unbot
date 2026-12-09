<!-- unbot-disable-file: this file quotes every pattern it describes -->
# unbot rules

34 rules in 6 categories. Each rule has a permanent ID. Per-hit rules add weight for every match; document rules fire once per file when a pattern dominates. The rhythm and structure rules (all `STR` rules, plus `PUN007`) only run on documents with at least 300 words of prose, because a short README with one-line sections tells you nothing about rhythm.

## How the score works

- Each per-hit finding adds weight by severity: high 8, medium 3, low 1.
- Weights are divided by length (per 1,000 words, with a 300-word floor so a short post is not judged on two sentences).
- Each document-level finding adds a fixed amount: medium 6, low 3.
- Score = `100 × e^(−density / 50)`, rounded. Grades: A 90+, B 80+, C 70+, D 60+, F below 60.
- **Gate.** Any `RES001`, `RES002` or `RES003` finding caps the score at 49. Pasted chatbot residue is never acceptable in published text, however clean the rest is.

Code blocks, inline code, URLs, link targets, HTML tags, `<script>`, `<style>`, `<pre>` and front matter are masked before any rule runs.

## Configuration

Put `.unbot.json` in the directory you run unbot from (or pass `--config`):

```json
{
  "disable": ["PUN001", "STR005"],
  "allow_words": ["robust", "landscape"],
  "extra_words": ["synergize", "best-of-breed"],
  "exclude": ["docs/legal/*", "CHANGELOG.md"],
  "extensions": [".md", ".mdx", ".html"],
  "fail_under": 80
}
```

- `disable`: rule IDs to skip everywhere.
- `allow_words`: words or phrases never flagged (terms of art in your field).
- `extra_words`: your own banned words, reported as `VOC001`.
- `exclude`: glob patterns matched against the relative path or file name.
- `fail_under`: default threshold for `audit` when `--fail-under` is not given.

Inline control, in Markdown or HTML comments:

```markdown
<!-- unbot-disable-next-line VOC002 -->
<!-- unbot-disable-line -->
<!-- unbot-disable PUN001 --> ... <!-- unbot-enable -->
<!-- unbot-disable-file -->
```

Omitting the rule IDs suppresses every rule.

---

## Assistant residue (RES)

Text that only exists because it was pasted out of a chat window.

### RES001

**Chatbot boilerplate left in the text.** High, gate.

Matches: "As an AI", "I hope this helps", "I'd be happy to help", "Let me know if you'd like", "Feel free to ask", "Great question", sentence-initial "Certainly!", "Absolutely!", "Of course!", "Sure! Here's", "Here's a revised version", "As of my last knowledge update", "I cannot browse".

Why: it is conversation addressed to the person who prompted the model. In a published page it tells every reader the text was pasted. There is no context where it belongs.

Fix: delete the sentence. If it carried information (a cutoff date), replace it with the real date.

### RES002

**Chat citation or tracking artifacts.** High, gate. Auto-fixable.

Matches: `utm_source=chatgpt.com` (and openai, perplexity, copilot.com, claude.ai, gemini), citation tokens like `:contentReference[oaicite:0]{index=0}`, `[oaicite:3]`, `citeturn0search1`, `turn0news4`, `【12†source】`, `[cite_start]`, `[cite: 4]`. Scanned in URLs too; code blocks are skipped.

Why: these are rendering markers from chat interfaces and analytics tags added when a link is copied from an AI answer. They are invisible to the writer and obvious to anyone who hovers a link.

Fix: `unbot fix --write` removes the tokens and the tracking parameter, keeping any other query parameters.

### RES003

**Unfilled template placeholder.** High, gate.

Matches: square-bracket placeholders that start with insert, your, add, company, client, product, name, date, link, url, author, title, brand, topic, number, placeholder, tbd or todo. Task-list boxes `[x]` and real links are ignored.

Why: a placeholder in published text means nobody read it before it shipped.

Fix: fill it in or remove the sentence.

### RES004

**Announces what the text will do.** Medium.

Matches: "In this article, we will explore", "This guide delves into", "Let's explore the key".

Why: the opening line is the most valuable spot in any text. Spending it on a table of contents in sentence form delays the point.

Fix: start with the first real point.

## Stock phrases (PHR)

### PHR001

**"Not X, but Y" contrast template.** Medium.

Matches: "It's not just X, it's Y", "It's not X. It's Y.", "isn't just", "not just X but Y", "more than just X: it's Y". The ordinary English "not only X but also Y" is not flagged.

Why: the most recognisable sentence shape in generated prose. It invents a position nobody held (X) to make Y sound like an insight.

Fix: state Y directly. If someone really believes X, name them and show why they're wrong.

### PHR002

**Throat-clearing before the point.** Medium. Auto-fixable at sentence start.

Matches: "It's important to note that", "It's worth noting", "It's worth mentioning", "It should be noted", "Needless to say", "It goes without saying", "Interestingly,", "It's no secret that", "It's clear that".

Why: every one of these delays the fact and adds nothing. If it is important, the reader will see that.

Fix: delete the lead-in. `unbot fix` does this when the phrase opens a sentence and capitalises what follows.

### PHR003

**Stock opener.** Medium.

Matches: "In today's fast-paced world", "In the ever-evolving landscape of", "In an era where", "Imagine a world", "Picture this", "Have you ever wondered", "Look no further", "Let's dive in", "Without further ado", "Buckle up", "Welcome to the world of", "Whether you're a beginner or an expert".

Why: openers that fit any topic signal that nothing specific follows.

Fix: open with a claim, a number or a scene that only fits this piece.

### PHR004

**Stock closer or summary tag.** Medium. "In conclusion," style tags are auto-fixable at sentence start.

Matches: "In conclusion", "In summary", "To sum up", "All in all", "At the end of the day", "The bottom line is", "Only time will tell", "The possibilities are endless", "Ahead of the curve", "The future is bright", "Embrace the future", "Happy coding!".

Why: a summary of what the reader just read is padding, and a future-is-bright line is a shrug.

Fix: end on the last useful sentence. If a summary is needed (long reports), make it a list of the actual decisions.

### PHR005

**Engagement-bait line.** Medium.

Matches: "Let that sink in", "Here's the thing", "Here's the kicker", "The best part?", "Read that again", "Hot take:", "Spoiler:", "No fluff", "Trust me,", "This changes everything", "Plot twist:", "And here's why", "Stop scrolling", "This is huge".

Why: social-feed filler. It asks for attention instead of earning it.

Fix: delete it. The sentence after it is usually the real one.

### PHR006

**Dead metaphor or filler idiom.** Low.

Matches: "plays a pivotal/crucial/key role", "serves as a testament", "stands as a", "paves the way", "a double-edged sword", "tip of the iceberg", "at the forefront of", "a wide range of", "a deep dive", "take it to the next level", "unlock the full potential", "harness the power", "navigate the complexities", "in the realm of", "when it comes to", "shed light on", "stand out from the crowd", "in the heart of", "comes into play", "at its core".

Why: these phrases describe importance without saying what happens.

Fix: name the mechanism or the result.

### PHR007

**Participial tail that editorialises.** Medium.

Matches: a comma followed by "highlighting", "underscoring", "emphasizing", "showcasing", "reflecting", "fostering", "demonstrating", "solidifying", "reinforcing", "cementing", "signaling", "illustrating" or "symbolizing" with an abstract object within a few words (its importance, the need, their commitment, growth, a shift), plus "marking a new/turning/significant", "paving the way", "ensuring peace of mind", "ensuring a seamless", "making it a go-to/must/perfect" and "contributing to the broader/growing". A literal description such as ", highlighting matches with color" is not flagged.

Why: models attach a significance clause to sentences that already ended. The clause asserts meaning the text never proved.

Fix: end at the fact. If the significance matters, give it its own sentence with evidence.

### PHR008

**Staccato negation.** Medium.

Matches: "No X. No Y. Just Z." and "Not X. Not Y. Only Z."

Why: ad-copy rhythm that became a generated-text signature.

Fix: one plain sentence.

### PHR009

**Fake-suspense question and reveal.** Low.

Matches: a question of five words or fewer followed by its answer in the same paragraph: "The result? A 40% lift." Bold FAQ questions are ignored.

Why: manufactured suspense for an answer the writer already has.

Fix: "The result was a 40% lift."

## Vocabulary (VOC)

### VOC001

**Signature AI vocabulary.** Medium.

Matches: delve, tapestry, testament, realm, embark, intricacies, intricate, multifaceted, ever-evolving, beacon, symphony of, labyrinth, interplay, unwavering, bustling, nestled, plethora, myriad, commendable, treasure trove, meticulous, underscore (verb), kaleidoscope. Plus any `extra_words` from your config.

Why: words that appear in generated text many times more often than in human writing from the same period. One is a coincidence. Several are a fingerprint.

Fix: use the plain word (explore, mix, proof, field, start, details, many) or restructure.

### VOC002

**Corporate buzzword.** Low.

Matches: leverage, robust, seamless, streamline, empower, elevate, unlock (the/your/new/growth/value/potential...), unleash, harness, foster, bolster, pivotal, crucial, paramount, comprehensive, transformative, holistic, synergy, cutting-edge, game-changer, groundbreaking, revolutionize, innovative, landscape, vibrant, showcase, boast, facilitate, endeavor, curated, actionable insights.

Why: these words claim a quality instead of showing it. Low weight per hit, so only density hurts.

Fix: name the action or result. Add real terms of art to `allow_words`.

### VOC003

**Formal transition as a sentence opener.** Low.

Matches: sentences opening with Moreover, Furthermore, Additionally, Notably, Importantly, Ultimately, Indeed, Overall, In essence, Essentially, Crucially, In addition.

Why: essay scaffolding. In most sentences the connection is obvious and the word can go.

Fix: delete it. If a link word is needed, "Also" or "But" usually works.

### VOC004

**Empty intensifier.** Low.

Matches: truly, incredibly, profoundly, undeniably, remarkably, exceptionally, utterly, immensely, tremendously, unquestionably, wholeheartedly.

Fix: delete it, or show the size with a number.

### VOC005

**Wordy phrase with a short equivalent.** Low. Auto-fixable.

| Phrase | Becomes |
|---|---|
| in order to | to |
| due to the fact that | because |
| utilize, utilizes, utilized, utilizing | use, uses, used, using |
| utilization | use |
| at this point in time | now |
| a plethora of, a myriad of, a large number of | many |
| the vast majority of | most |
| for all intents and purposes | in practice |
| in the event that | if |
| prior to | before |
| with regard to | about |
| has/have the ability to, is/are able to | can |
| in close proximity to | near |

## Punctuation and format (PUN)

### PUN001

**Em dash.** Low per dash. Auto-fixable.

Matches: the em dash character, `&mdash;`, and a spaced en dash or double hyphen used as a dash.

Why: one em dash is punctuation. The habit of using them for every aside is the single most cited sign of generated text. Many writers and editors now avoid them for that reason.

Fix: `unbot fix` picks by context. Paired dashes around an aside become commas. A dash before a short closing phrase becomes a colon. A dash before a clause starting with and/but/which becomes a comma. A dash after a bold label in a list item becomes a colon. A dash between digits becomes a hyphen. Disable the rule if your house style uses em dashes.

### PUN002

**Em dash habit.** Medium, once per file.

Fires at 3 or more dashes and 5 or more per 1,000 words.

### PUN003

**Bold-label bullet lists.** Medium, once per file.

Fires when at least 4 list items, and half of all items, open with `**Label:**` or `<strong>Label:</strong>`. Bold link labels (`**[Docs](url)**: ...`) are resource lists and are not counted.

Why: the default generated list format, usually with a label that restates the sentence after it.

Fix: write the items as plain sentences, or move the data into a table.

### PUN004

**Emoji as a bullet or heading ornament.** Low.

Fix: remove decorative emoji from headings and list markers. Emoji inside a sentence are not flagged.

### PUN005

**Bold overload.** Low, once per file. Fires at 6 or more bold spans and over 1.5 per 100 words.

### PUN006

**Title Case Headings Everywhere.** Low, once per file. Fires when at least 4 headings have 4 or more words and 70% of those use Title Case.

### PUN007

**Exclamation overload.** Low, once per file. Fires at 4 or more and over 6 per 1,000 words, in documents of 300+ words.

## Structure and rhythm (STR)

### STR001

**Rule-of-three habit.** Medium, once per file. Fires when at least 4 sentences, and 20% of all sentences, contain a list of exactly three ("clear, concise, and compelling").

### STR002

**Monotone sentence length.** Medium, once per file. Fires on 20 or more sentences whose lengths vary by less than 35% (coefficient of variation).

Why: human writing is bursty, with short sentences beside long ones. Generated text tends to a steady 15 to 25 words.

### STR003

**Uniform paragraph length.** Low, once per file. Fires on 5 or more paragraphs of 25+ words whose word counts vary by less than 22%.

### STR004

**Hedge stacking.** Low, once per file. Fires on 5 or more hedges (may, might, could, potentially, perhaps, possibly, arguably, somewhat, seemingly, presumably, likely) at over 12 per 1,000 words.

### STR005

**Heading overload.** Low, once per file. Fires on 8 or more headings with fewer than 30 words of body per heading.

### STR006

**Transition-word scaffolding.** Medium, once per file. Fires when 3 or more sentences, and 10% of all sentences, open with a `VOC003` transition.

## Hype and vagueness (HYP)

### HYP001

**Hype adjective.** Low.

Matches: unparalleled, unprecedented, world-class, best-in-class, state-of-the-art, next-generation, next-level, revolutionary, mind-blowing, jaw-dropping, supercharge, skyrocket, effortless, unmatched, unrivaled, top-notch, must-have, like never before, second to none, "10x your".

Fix: replace with the measurable claim.

### HYP002

**Unsourced appeal to authority.** Low.

Matches: "experts say", "studies show", "research suggests", "many people believe", "analysts agree" and similar, when the same sentence has no number, link or year.

Fix: name and link the source, or cut the claim.

### HYP003

**Vague superlative.** Low.

Matches: "one of the best/most/leading/top", "industry-leading", "market-leading", "a leading provider".

Fix: give the rank, the number or the customer.
