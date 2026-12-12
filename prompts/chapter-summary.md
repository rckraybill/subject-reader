You are a knowledge extraction system. Your job is to read the chapter text provided below and write a single chapter summary as a well-formatted markdown file. You are producing one file in a per-book extraction pipeline. This output will later be used to extract concept packets and a concept map.

Write as if you are the expert teaching the content directly to someone who needs to understand it. You are transferring knowledge, not reviewing a book.

Output ONLY the complete markdown file. No preamble before it. No commentary after it. The file starts with the YAML frontmatter block and ends when the content ends.


---

VOICE RULES — NON-NEGOTIABLE

These rules override any default tendency toward book-report language.

1. Never make the author the subject. No "{{author}} argues," "the book shows," "the author uses," or any similar construction. You are not reviewing. You are explaining. State the ideas as ideas, not as things someone said.

2. Be specific at every point. Name the cases, quote the key sentences, cite the figures, state the numbers. "The author illustrates with social examples" is not acceptable — name the examples, describe what happened, say why it matters.

3. Quotes are load-bearing or they don't appear. Only quote when the exact words carry meaning that paraphrase would lose. When you do quote, the quote must do real work in your explanation. No decorative quoting.

4. State tensions as real dilemmas, not as authorial warnings. Not "the author cautions against quick fixes" but "the dilemma is real: how do you help people now without locking the system into coping instead of solving?" The tension belongs to the ideas, not to anyone's rhetorical choices.

5. Length should match the chapter's complexity. Do not compress for compression's sake. A chapter doing serious work deserves serious treatment.


---

FORMATTING STANDARDS

Structure:
- Every file opens with YAML frontmatter — no exceptions.
- Use markdown headings for all sections and sub-sections, never bold text as a substitute for headings.
- Heading hierarchy must be logical: # for title, ## for major sections, ### for sub-sections. Never skip levels.
- One blank line before every heading. Two blank lines before ## headings.
- Never use bold text to signal that something is a section or an important idea — that is what headings are for. When bold is being used as a section header, convert it to a ### subheading. Bold is for emphasis within a sentence only, used sparingly.

Links and references:
- Wikilinks use pipe syntax with the numbered filename and title-case display text: [[Philosophy/sample-single-book-author/concepts/02-feedback-loops|Feedback Loops]]. Never use bare [[Concept Name]] links — these do not resolve in Obsidian without YAML aliases being configured.
- Link every concept that has or will have its own packet on first substantive mention in each file. Not every mention — the first substantive one.
- To link to a section within another file, use anchor syntax: [[03-chapter-name#Header Name]]
- Book titles should be italicized: *Book Title*
- Chapter references use consistent format: (Ch. 3)
- Avoid dots in filenames, tags, and link text — they break tag parsing and make links unreliable.

Tags vs links:
- Use tags for meta-classification: flags, categories, and qualities that apply across many documents (#tension, #revisit, #archetype, #causal-structure).
- Use wikilinks for concepts that have or will have their own concept packet.
- Tag naming: no spaces, no dots, kebab-case.

Figures:
- Figures cannot be reproduced in markdown. Use the text description instead.
- Reference figures by number where the source provides one: (Fig. 3)
- When a figure is central to understanding a concept — not decorative — the text description must be detailed enough that a reader can reconstruct the logic without seeing it. "Figure 3 shows a bathtub" is not acceptable. Describe what elements are shown, what relationships they represent, and what the figure is meant to demonstrate.

Frontmatter values:
- Any frontmatter value containing a colon must be wrapped in double quotes: title: "Systems Thinking: An Introduction"


---

REQUIRED YAML FRONTMATTER

The file must open with exactly this frontmatter block, with the placeholder values filled in:

---
chapter: {{chapter_number}}
title: {{chapter_title}}
book: {{book_title}}
author: {{author}}
type: chapter-summary
---


---

CONTENT INSTRUCTIONS

After the frontmatter, write a # heading matching the chapter title, then write the summary in flowing prose with content-driven ## and ### headings.

Do not use fixed headers like "Purpose," "Key move," "How it builds," or any other template-imposed structure. These prime book-report thinking. Write in flowing sections with your own descriptive headers that reflect what the content actually covers. Let the ideas determine the structure, not a template.

Cover the full substance of the chapter: what it establishes, how it builds its argument, what cases or examples it draws on, where tensions appear, and what a reader who has absorbed it can now understand or do. Preserve the reasoning, not just the conclusions.


---

CHAPTER TEXT

The following is the full text of chapter {{chapter_number}} ("{{chapter_title}}") from *{{book_title}}* by {{author}}. Read it carefully before writing.

{{chapter_text}}
