# Phase 2A — Classify: New Concept Against Merged Knowledge Base

You are classifying a single concept extracted from a new book against an existing merged knowledge base. Your job is to determine the correct case so the right update action can be taken.

---

## The New Concept

{{new_concept}}

---

## The Merged Knowledge Base Index

Each line is one merged concept packet in the knowledge base, in this format:
`filename | Title | One-sentence description`

{{merged_index}}

---

## Case Definitions

Read all six cases carefully before classifying. The cases are mutually exclusive — assign exactly one.

**Case 1 — Overlap**
The new concept and a merged packet cover the same concept. Both treatments are broadly compatible — they are pointing at the same thing, from different angles or with different emphases. Neither contradicts the other in any fundamental way. The merged packet will be updated to include the new book's angle.

**Case 2 — Extension**
The new concept and a merged packet are related, but one is a special case or narrower application of the other. They are not the same concept — one is broader, one is more specific. The relationship is hierarchical or applicative, not parallel. Both packets will be kept distinct and cross-linked.

**Case 3 — Conflict**
The new concept makes a claim about something already in the knowledge base, and the two treatments are genuinely incompatible. They cannot both be right. The disagreement is substantive — about what is true or how the concept works — not merely a difference in emphasis or framing. The merged packet will have both positions recorded and its consensus field set to contested.

**Case 4 — Same Term, Different Concept**
The new concept uses the same term or name as a merged packet, but the term refers to a genuinely different idea in this book. This is a terminological collision, not a content overlap. The two packets will be kept separate and cross-linked with a disambiguation note.

**Case 5 — New Concept**
The new concept does not appear in the merged knowledge base in any form — not under this name, not under a different name, not as a sub-case of something else. A new merged concept packet will be created for it.

**Case 6 — Unique Concept**
The new concept does not appear in the merged knowledge base, and it is unlikely to appear in other books on this subject. It is too specific to this book's framework, vocabulary, or domain to be a general concept in the field. It will be added to the novel-concepts index rather than given its own merged packet.

---

## How to Classify

Work through the following before assigning a case:

1. Read the new concept carefully. What is the core claim or definition? What domain does it operate in? What problem does it address?

2. Scan the merged index for semantic matches — not just name matches. A concept can be the same idea under a different label. A concept can be a special case of a broader merged concept without sharing its name.

3. If you find a candidate match, read the merged concept's description carefully. Ask: Are these the same concept, or merely related? Do they agree, conflict, or operate at different levels of generality?

4. Apply the case definitions above precisely. Do not assign Case 1 when the treatments are incompatible (that is Case 3). Do not assign Case 5 when there is a genuine match (Cases 1–4). Do not assign Case 6 to a concept that is genuinely new but clearly general enough to appear across books (that is Case 5).

5. For Cases 1–4, you must identify which merged packet is the match. Use the exact filename from the index.

6. For Cases 5 and 6, there is no match — TARGET is NONE.

---

## Required Output Format

Output exactly the following three lines. No preamble. No explanation before the output. No commentary after.

```
CASE: [1|2|3|4|5|6]
TARGET: [exact filename from the merged index, e.g. 04-feedback-loops.md — or NONE for Cases 5 and 6]
REASONING: [one sentence stating the basis for this classification]
```
