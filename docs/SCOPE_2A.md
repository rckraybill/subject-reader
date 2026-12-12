# Subject Reader App — Phase 2A Scope

## Goal

Given a completed Phase 1 extraction folder, integrate the new book's concepts into
the existing merged knowledge base one concept at a time. Each concept gets a focused
classification call before any write happens, so the merge is accurate rather than bulk.

---

## How It Works

1. App builds a lightweight index of all existing merged concepts (title + filename + one-line description)
2. For each new concept file in `[book]_Extraction/concepts/`:
   a. Claude classifies it against the index — returns a structured case + target
   b. Based on the case, Claude either updates an existing merged packet or creates a new one
3. After all concepts are processed, novel-concepts.md is updated with any Case 6 concepts

Every step is resumable — classification results are written to a `2a-plan/` scratch folder
so if the run is interrupted, already-classified concepts are not reclassified.

---

## Case Classifications (from claude_prompt.md)

- **Case 1 — Overlap**: same concept, compatible treatments → update existing merged packet
- **Case 2 — Extension**: one is a special case of the other → note relationship in both packets
- **Case 3 — Conflict**: incompatible claims → document both, set consensus: contested
- **Case 4 — Same-term-different-concept**: same word, different idea → keep separate, add disambiguation
- **Case 5 — New concept**: not in merged base → create new merged packet
- **Case 6 — Unique concept**: unlikely in other books → add to novel-concepts.md only

---

## Per-Concept Flow

```
For each NN-concept.md in [book]_Extraction/concepts/:

  Step A — Classify
    Input:  new concept packet + merged concepts index (titles + filenames only)
    Output: 2a-plan/NN-concept-name.classification.txt
    Format:
      CASE: [1-6]
      TARGET: [merged concept filename, or NONE for Case 5/6]
      REASONING: [one sentence]
    Skip if classification file already exists (resumable)

  Step B — Execute
    Case 1-4: read TARGET merged packet → Claude updates it → overwrite merged packet
    Case 5:   Claude creates new merged packet → write to merged/concepts/
    Case 6:   append to novel list (in memory, written at end)
    Skip if merged packet already shows this book in its `books:` frontmatter field
```

---

## Merged Concepts Index

Built by the app at startup by reading all files in `merged/concepts/`:
- Filename
- Title (from frontmatter)
- First sentence of ## Core definition section

Passed as a compact block to each classification call. Claude uses it to spot potential
matches without needing to read full packets.

---

## Prompt Templates (3 new files in Approaches/Prompts/)

| Template | Purpose |
|---|---|
| `phase2a-classify.md` | Classify one new concept against the merged index |
| `phase2a-update.md` | Update an existing merged packet with a new book's treatment |
| `phase2a-create.md` | Create a new merged packet from a single-book concept (Case 5) |

Novel concepts update reuses logic from the existing `phase2b` novel-concepts handling —
no new template needed.

---

## Classification Output Format

Python parses the classification file line-by-line:
```
CASE: 2
TARGET: 02-stocks-and-flows.md
REASONING: The new concept is a domain-specific application of stocks and flows.
```

If CASE is 5 or 6, TARGET is NONE.

---

## App Files

```
Approaches/Subject Reader App/
  run2a.py          — CLI entry point for Phase 2A
  pipeline2a.py     — Phase 2A orchestrator

Approaches/Prompts/
  phase2a-classify.md
  phase2a-update.md
  phase2a-create.md
```

---

## CLI

```
python run2a.py [extraction_folder] --book-title "Title" --author "Author"
```

Example:
```
python run2a.py "Think_A_Compelling_Introduction_to_Philosophy_Extraction" \
  --book-title "Think: A Compelling Introduction to Philosophy" \
  --author "Simon Blackburn"
```

The extraction folder path can be relative to `Systems_Thinking_Books/` or absolute.

---

## Out of Scope

- Master essay regeneration (too context-heavy; remains a manual Phase 2B step)
- Reclassifying already-merged concepts from previous books
- Handling concepts where the new book has a better definition than the merged version
  (flagged in REASONING, left for human review)
