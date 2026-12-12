# Phase 2A — Update: Integrate New Book into Existing Merged Packet

You are updating an existing merged concept packet to incorporate the treatment of this concept from a new book. Your job is additive and surgical. Do not rewrite what is already there. Do not summarize what is already there. Treat the existing packet as ground truth and add to it precisely.

---

## The New Book's Concept

Source book: {{new_book_title}}
Author: {{new_author}}

{{new_concept}}

---

## The Existing Merged Packet

Case classification: {{case}}

{{existing_merged_packet}}

---

## Voice Rules — Non-Negotiable

These apply to every word you write in the updated file:

1. Never make the author the subject. No "{{new_author}} argues," "the book shows," "the author emphasizes," or any similar construction. State ideas as ideas. The book is a source, not an actor.

2. Be specific. Name cases, quote key sentences, cite figures, state numbers. Vague gestures at content are not acceptable. If the concept packet from the new book contains a specific example, mechanism, or case, use it — do not paraphrase it into vagueness.

3. Quotes are load-bearing or they don't appear. Quote only when the exact wording carries meaning that paraphrase would lose. When you do quote, the quote must do real work. Do not quote for decoration.

4. State tensions as real dilemmas. Not "the new book cautions against X" but "the problem with X is..." — the tension belongs to the ideas, not to the author's rhetorical choices.

5. Disagreement is information. Where the new book's treatment conflicts with what is already in the packet, say so clearly. Do not smooth over genuine differences in the name of synthesis or tidiness.

---

## Formatting Rules

- Every file opens with YAML frontmatter. Any frontmatter value containing a colon must be wrapped in double quotes.
- Headings carry structure; bold carries emphasis. Never use bold as a substitute for a heading. Bold is for emphasis within a sentence only, used sparingly.
- Wikilinks use pipe syntax: [[NN-concept-name|Concept Name]]. Never bare [[Concept Name]]. First substantive mention per file only.
- One blank line before every heading. Two blank lines before ## headings.
- Consistent section names: the merged packet schema must be preserved exactly. Do not add, remove, or rename sections.

---

## Merged Packet Schema

The merged packet uses this structure. Every section must be present in your output:

```
---
title: [Concept Name]
type: merged-concept
books:
  - [Book A]
  - [Book B]
tags: [topic, subtopic]
consensus: [high | mixed | contested]
---

# [Concept Name]

## Core definition

## Deep dive

## Points of disagreement or nuance

## How each book treats this

## What's easily missed

## Example / Analogy

## Related concepts
```

---

## Case-Specific Update Instructions

Apply the instructions for {{case}} and only those instructions. Each case specifies exactly what to add or change.


### Case 1 — Overlap

The new book covers the same concept compatibly, with different emphasis.

- Under **"How each book treats this"**: Add a new bullet entry for {{new_book_title}} following the existing format: `- **{{new_book_title}} — {{new_author}}:** [what this book specifically emphasizes or uniquely contributes — keep it tight and distinct from the other entries]`
- Under **"Points of disagreement or nuance"**: Add content only if the new book genuinely introduces a tension not already present. Do not pad with restatements of what the existing packet already says.
- Under **"What's easily missed"**: Add content only if the new book surfaces a nuance not already covered.
- In the frontmatter **books:** list: Add `- {{new_book_title}}`.
- In the frontmatter **consensus:** field: Keep it as-is if the new treatment is compatible with the existing ones. If the new book introduces real tension with existing content, update consensus to `mixed`.
- Do not revise the Core definition unless the new book's treatment is clearly more precise or complete — if you believe that is the case, flag it with a `#revisit` tag in the frontmatter rather than changing the definition unilaterally.


### Case 2 — Extension

The new book's concept is a narrower application or special case of this merged concept (or vice versa).

- Under **"Related concepts"**: Add a new entry that explicitly names the extension relationship and states which direction it runs. Use this format: `- [[NN-new-concept-filename|New Concept Name]] — [*{{new_book_title}}* applies/narrows/extends this concept by...]` — be specific about what the extension relationship consists of.
- Under **"How each book treats this"**: Add a brief entry for {{new_book_title}} noting that it engages with this concept through its narrower application.
- In the frontmatter **books:** list: Add `- {{new_book_title}}`.
- Do not merge the two concepts. Do not revise the Core definition to absorb the extension. Keep them as distinct packets linked to each other.
- The new book's concept packet will receive a reciprocal Related concepts entry pointing back to this merged packet.


### Case 3 — Conflict

The new book makes a claim about this concept that is incompatible with what the existing packet states.

- Under **"Points of disagreement or nuance"**: Add a clearly labeled entry presenting both positions. Do not declare one position correct. Do not smooth over the conflict. Use this structure:

  ```
  *{{new_book_title}}* holds that [position]. The existing consensus in this knowledge base holds that [position]. These positions are incompatible because [state the exact ground of incompatibility — what specifically cannot be true simultaneously].
  ```

  If the disagreement is about a specific mechanism, claim, or case — name it exactly. Vague conflict descriptions are not useful.

- In the frontmatter **consensus:** field: Set to `contested`.
- In the frontmatter **books:** list: Add `- {{new_book_title}}`.
- Under **"How each book treats this"**: Add an entry for {{new_book_title}} noting what this book uniquely claims and where it diverges.
- Do not revise the Core definition. The core definition may itself need to become more neutral if it currently embeds only one side of the conflict — if so, revise it to state that this is a contested question and describe the terrain of the disagreement rather than one position.


### Case 4 — Same Term, Different Concept

The new book uses the same term for a genuinely different concept.

- At the very top of the file, immediately after the YAML frontmatter and before `## Core definition`, add a disambiguation blockquote:

  ```
  > **Disambiguation:** The term *[shared term]* is used differently across sources in this knowledge base. In *{{new_book_title}}*, it refers to [what the new book means by it]. In [existing book(s)], it refers to [what they mean by it]. These are related but distinct ideas. See [[NN-new-concept-filename|New Concept Name]] for the *{{new_book_title}}* treatment.
  ```

- Under **"Related concepts"**: Add an entry cross-linking to the new book's concept packet with an explicit note explaining the terminological difference.
- In the frontmatter **books:** list: Add `- {{new_book_title}}`.
- Do not merge the two concepts. Do not revise the Core definition to absorb the new book's meaning. The two packets remain separate.

---

## Output Instructions

Output the complete updated file — from the opening `---` of the frontmatter to the last line of the file. Not a diff. Not just the changed sections. The full file, exactly as it should exist after the update.

No preamble before the file. No commentary after the file. Output starts with `---` and ends with the last line of the Related concepts section.
