<!-- unbot-disable-file: the "before" examples are deliberate -->
# Rewrite playbook

How to rewrite each kind of finding. The rule for all of them: keep every fact, change the structure, and never invent specifics the author didn't give you.

## The method

1. Read the whole text once without editing. Note the facts: numbers, names, dates, products, links, claims, caveats.
2. Read the passages with no findings. That is the author's voice. See `voice.md`.
3. Fix gates (`RES`) first, then work top to bottom.
4. For each flagged sentence ask: what is the one concrete thing this sentence says? Write that thing, in the author's voice, at the length it needs.
5. If the sentence says nothing concrete, delete it. Most generated filler can go without a replacement.
6. If the sentence makes a claim that needs a fact the text doesn't have, keep the claim plain and add `TODO(unbot): add the number` for the author. Never make the number up.
7. Re-run the audit. Read the result aloud in your head. It should sound like the author on a good day.

## Before and after

### Stock opener and contrast template (PHR003, PHR001)

Before:
> In today's fast-paced digital landscape, content is more than just words on a page: it's the heartbeat of your brand.

After:
> Most of our customers find us through something we wrote.

The "after" only works if the text supports it. If it doesn't, cut the sentence and start with the next real point.

### Throat-clearing and editorial tail (PHR002, PHR007)

Before:
> It's important to note that the migration finished in two hours, highlighting the team's commitment to reliability.

After:
> The migration finished in two hours.

The tail claimed a meaning the sentence didn't prove. If the author wants credit for reliability, add the evidence: "with no failed requests".

### Signature vocabulary (VOC001, VOC002)

Before:
> This guide delves into the intricacies of our robust, seamless API, empowering developers to unlock its full potential.

After:
> This guide covers the API's rate limits, pagination and error codes.

Don't swap "delve" for "dig". Ask what the guide actually covers and list that.

### Rule of three (STR001)

Before:
> Our platform is fast, secure, and scalable. It helps teams plan, build, and ship. Customers love its simplicity, power, and flexibility.

After:
> Pages load in under a second. Teams use it from planning through release, and the most common thing customers tell us is that setup took an afternoon.

Three triads in a row is a rhythm, not content. Keep the one item with evidence behind it.

### Bold-label bullet list (PUN003)

Before:
> - **Speed:** Our tool is incredibly fast.
> - **Security:** We take security seriously.
> - **Support:** Our team is always here to help.

After:
> It's fast (a 10,000-row import takes about four seconds), data is encrypted at rest, and support replies within a working day.

Or, when the items really are parallel data, a table.

### Staccato and reveal (PHR008, PHR009)

Before:
> The result? A dashboard that just works. No setup. No config. Just answers.

After:
> The dashboard works without any setup.

### Em dashes (PUN001)

`unbot fix` handles most cases. When rewriting by hand, pick by meaning:

| Dash usage | Use instead |
|---|---|
| Aside inside a sentence | commas or parentheses |
| Introduces an explanation or list | colon |
| Joins two full thoughts | a full stop and two sentences |
| Dramatic pause before a twist | usually delete the twist framing |

### Chatbot residue (RES001)

Before:
> Certainly! Here's a revised version of your announcement:

After: delete the line. Then check the end of the text for "I hope this helps" or "Let me know if you'd like" and delete those too.

### Closers (PHR004)

Before:
> In conclusion, a well-crafted content strategy is a beacon of growth. The future is bright for brands that embrace it.

After: usually nothing. End on the last paragraph that told the reader something. If a closing line is needed, make it the next action: "If you run a small shop, start with one post a month and track orders, not views."

## Things not to do

- Don't add slang, typos or forced informality to seem human. It reads worse and the author didn't write that way.
- Don't replace every flagged word with a synonym. The structure is the tell.
- Don't cut caveats, safety notes, legal terms or numbers to shorten a sentence.
- Don't rewrite unflagged paragraphs to match your taste.
- Don't touch quotes from other people, code, product names or terms of art. Suppress the finding instead.
