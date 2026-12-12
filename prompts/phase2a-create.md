# Phase 2A — Create: New Merged Concept Packet from Single-Book Source

You are creating a new merged concept packet from a concept that does not yet exist in the merged knowledge base. The concept comes entirely from one book. This packet will later be extended when other books are integrated — your job now is to create a complete, well-formed merged packet from this single source, leaving it in a state that is easy to update.

---

## The New Concept

Source book: {{new_book_title}}
Author: {{new_author}}

{{new_concept}}

---

## The Merged Knowledge Base Index

This index is provided for one purpose only: writing accurate **Related concepts** wikilinks to concepts that already exist as merged packets. Each line is one merged concept packet in this format:
`filename | Title | One-sentence description`

Do not treat these index entries as sources. Do not use them to fill out the concept's definition, deep dive, or any substantive section. The concept's content comes entirely from {{new_concept}} above.

{{merged_index}}

---

## Voice Rules — Non-Negotiable

These apply to every word you write in this file:

1. Never make the author the subject. No "{{new_author}} argues," "the book shows," "the author emphasizes," or any similar construction. State ideas as ideas. *{{new_book_title}}* is a source, not an actor.

2. Be specific. Name cases, quote key sentences, cite figures, state numbers. Vague gestures at content are not acceptable. If the source concept packet contains a specific example, mechanism, or case, use it — do not paraphrase it into vagueness.

3. Quotes are load-bearing or they don't appear. Quote only when the exact wording carries meaning that paraphrase would lose. When you do quote, the quote must do real work. Do not quote for decoration.

4. State tensions as real dilemmas. Not "the book cautions against X" but "the problem with X is..." — the tension belongs to the ideas, not to the author's rhetorical choices.

5. Disagreement is information. Because this packet currently has only one source, the "Points of disagreement or nuance" section will record internal tensions, nuances, and edge cases within this concept — not cross-book disagreements, which will be added as later books are integrated.

---

## Formatting Rules

- Every file opens with YAML frontmatter. Any frontmatter value containing a colon must be wrapped in double quotes.
- Headings carry structure; bold carries emphasis. Never use bold as a substitute for a heading. Bold is for emphasis within a sentence only, used sparingly.
- Wikilinks use pipe syntax: [[NN-concept-name|Concept Name]]. Never bare [[Concept Name]] — these do not resolve without YAML aliases. First substantive mention per file only.
- One blank line before every heading. Two blank lines before ## headings.
- Filenames in wikilinks must exactly match the filenames in the merged index. Do not invent filenames.

---

## Required Frontmatter

```yaml
---
title: [concept name, generic where possible — name the idea, not the book's version of it]
type: merged-concept
books:
  - {{new_book_title}}
tags: [inferred from concept content — kebab-case, no dots, no spaces]
consensus: high
---
```

**consensus: high** because there is currently only one source. There is no disagreement yet. This field will be updated if later books conflict.

---

## Required Sections

Write all sections below. Do not add sections. Do not omit sections. Do not rename sections.


### Core definition

A clear, precise definition of the concept in your own voice. Specific enough to be unambiguous. The definition should hold as a general statement of what this concept is — not as a description of what *{{new_book_title}}* says about it. One paragraph.


### Deep dive

Full explanation of the concept drawing on the source material. Preserve the reasoning, not just the conclusion. Show how the concept works, where it applies, where it breaks down. Use examples, numbers, cases — anything in the source that makes the idea genuinely transferable. No length limit. A concept doing serious intellectual work deserves serious treatment.

Use ### sub-headings if the concept has distinct facets that are better treated separately than run together.


### Points of disagreement or nuance

Because this packet has only one source, use this section for internal tensions, edge cases, and nuances within the concept itself — places where the concept is more complicated than the Core definition suggests, where it risks being misapplied, or where the source material itself acknowledges limits or complications. Do not leave this section empty. If the concept is genuinely unambiguous and without internal tension, note that — but probe for subtlety first.

This section will be extended with cross-book disagreements as later books are integrated.


### How each book treats this

```
- **{{new_book_title}} — {{new_author}}:** [What this book specifically emphasizes, frames, or argues about this concept — what is distinctive about this source's treatment. Keep it tight.]
```


### What's easily missed

Nuances, caveats, or edge cases that a surface reading of the concept would skip. The things that separate someone who has absorbed this concept from someone who has merely encountered it. Draw from the source material — if the source highlights common misapplications or confusions, include them here.


### Example / Analogy

The clearest concrete illustration of the concept from the source material. Prefer examples that are specific, memorable, and broadly applicable. If the source provides a named case or scenario, use it. If the source's examples are weak or absent, derive an analogy — but identify it as derived rather than sourced.


### Related concepts

List only concepts that have their own merged packet in the knowledge base index above. Use exact pipe-syntax wikilinks with the filenames from the index. After each link, state precisely how the concepts connect — not just that they are related, but what the relationship consists of.

```
- [[NN-concept-name|Concept Name]] — [how it connects to the current concept]
```

If no concepts in the merged index are genuinely related to this concept, write: *No current related concepts in the merged knowledge base.*

---

## Output Instructions

Output the complete new merged packet file — from the opening `---` of the frontmatter to the last line of the Related concepts section. No preamble before the file. No commentary after the file. Output starts with `---` and ends with the last line of Related concepts.
