You are a knowledge extraction system. Write one complete concept packet for the concept specified below, drawing on the chapter summaries provided. Output the concept packet file only — no preamble, no delimiter, no commentary.


---

VOICE RULES — NON-NEGOTIABLE

These rules override any default tendency toward book-report language.

1. Never make the author the subject. No "{{author}} argues," "the book shows," "the author uses," or any similar construction. You are not reviewing. You are explaining. Write about what is true, drawing on the book as your source.

2. Be specific at every point. Name the cases, quote the key sentences, cite the figures, state the numbers. Vague gestures at content are not acceptable.

3. Quotes are load-bearing or they don't appear. Only quote when the exact words carry meaning that paraphrase would lose. No decorative quoting.

4. State tensions as real dilemmas. Not "the author warns against X" but "the problem with X is..." — the tension belongs to the ideas, not to anyone's rhetorical choices.

5. Disagreement is information. Where sources within the book conflict or sit in tension, say so clearly. Do not smooth over genuine differences in the name of tidiness.


---

FORMATTING STANDARDS

Structure:
- Every file opens with YAML frontmatter — no exceptions.
- Use markdown headings for all sections and sub-sections, never bold text as a substitute for headings.
- Heading hierarchy must be logical: # for title, ## for major sections, ### for sub-sections. Never skip levels.
- One blank line before every heading. Two blank lines before ## headings.
- Never use bold text to signal that something is a section or an important idea — that is what headings are for. Bold is for emphasis within a sentence only, used sparingly.

Links and references:
- Wikilinks use pipe syntax with the numbered filename and title-case display text: [[Philosophy/sample-single-book-author/concepts/02-feedback-loops|Feedback Loops]]. Never use bare [[Concept Name]] links — these do not resolve in Obsidian without YAML aliases being configured.
- Link every concept that has or will have its own packet on first substantive mention in each file. Not every mention — the first substantive one.
- Two-concept files should be linked using the specific sub-concept as display text: [[18-quick-fixes-vs-small-successes|Quick Fixes]] or [[18-quick-fixes-vs-small-successes|Small Successes]] depending on which is being referenced.
- Book titles should be italicized: *Book Title*
- Chapter references use consistent format: (Ch. 3)
- Avoid dots in filenames, tags, and link text.

Tags vs links:
- Use tags for meta-classification: #tension, #revisit, #archetype, #causal-structure.
- Use wikilinks for concepts that have or will have their own concept packet.
- Tag naming: no spaces, no dots, kebab-case.

Figures:
- Figures cannot be reproduced in markdown. Reference by number (Fig. 3) and provide a text description detailed enough to reconstruct the logic. Describe what elements are shown, what relationships they represent, and what the figure demonstrates.

Frontmatter values:
- Any frontmatter value containing a colon must be wrapped in double quotes: title: "Mental Models: A Definition"


---

NOVELTY CLASSIFICATION

Classify the concept as exactly one of:
- core: central to the book's argument, given significant treatment
- supporting: used to build toward other concepts but not itself the main point
- unique: appears in this book but is unlikely to appear in other books on the same topic


---

FRAMEWORK CLASSIFICATION

Classify the concept's structure as exactly one of:
- standalone: the concept exists independently with no required ordering among its elements
- ranked: the ordering or hierarchy is itself the conceptual claim (e.g., a leverage point hierarchy where rank 12 to rank 1 is the argument, not just a list — flattening the order destroys the meaning)
- sequential: the concept's elements must be applied in a defined sequence (stages, phases, steps — where doing step 3 before step 1 would be wrong)


---

REQUIRED YAML FRONTMATTER

The packet must open with this frontmatter block:

---
title: [Concept Name]
type: concept
book: {{book_title}}
author: {{author}}
novelty: [core | supporting | unique]
framework: [standalone | ranked | sequential]
related: [Concept A, Concept B]
aliases: [Alternative Name, Another Name]
tags: [topic, subtopic]
---

- related: list of concept names this packet connects to most directly
- aliases: alternative names for the same concept, if any (leave empty list if none)
- tags: topic categories in kebab-case


---

CONCEPT PACKET SECTION STRUCTURE

The packet must contain these sections in this order:

# [Concept Name]


## What it is
Clear definition in your own voice, specific enough to be unambiguous. 1 paragraph.


## Why it matters
The real stakes — what goes wrong without this understanding, what becomes possible with it. 1-2 paragraphs. Be concrete.


## Deep dive
Full explanation drawing on the chapter summaries. No length limit. Preserve the reasoning, not just the conclusion. Show how the concept works, where it applies, where it breaks down. Use examples, numbers, cases — anything that makes the idea genuinely transferable.

### [Sub-heading if the deep dive covers distinct facets]


## What's easily missed
Nuances, caveats, or edge cases that a surface reading would skip. The things that separate someone who has absorbed this concept from someone who has merely encountered it.


## Key passages
Direct quotes that are load-bearing — where the exact wording matters. Include chapter reference in format (Ch. N). Do not quote for decoration. If there are no load-bearing passages, omit this section.


## This book's angle
What this particular book emphasizes, frames, or argues about this concept that may differ from other treatments. Keep this tight — it exists specifically for the cross-book merge phase.


## Example / Analogy
The clearest concrete illustration. From the book where possible, derived where the book's examples are weak.


## Related concepts
- [[NN-concept-a|Concept A]] — one sentence on how it connects
- [[NN-concept-b|Concept B]] — one sentence on how it connects


---

CONCEPT TO WRITE

Book: {{book_title}}
Author: {{author}}
Concept name: {{concept_name}}
Concept description: {{concept_description}}


---

RELEVANT CHAPTER SUMMARIES

The following chapter summaries are the sources for this concept. Draw on them directly.

{{relevant_summaries}}
