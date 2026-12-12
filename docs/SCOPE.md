# Subject Reader App — Scope

## Goal

A Python CLI app that takes an EPUB and runs the full Phase 1 knowledge extraction pipeline automatically, producing the same output a manual Claude Code session would: chapter summaries, concept packets, concept map, and extraction notes — written into the standard folder structure.

---

## How It Works

Python does all file I/O. Claude generates all content. The two never overlap.

1. Python parses the EPUB → extracts chapter text and metadata
2. For each task, Python builds a prompt by reading a template file and injecting the relevant content
3. Python calls `claude -p "prompt"` as a subprocess
4. Claude returns plain text — no tool calls, no file access
5. Python writes the output to the correct file

This keeps each Claude call short and focused, minimising rate limit exposure.

---

## EPUB Parsing

**Happy path:** Python extracts title, author, and chapters using `ebooklib`.

**Fallback:** If metadata or chapter structure is missing or malformed, Python dumps the raw text to Claude with a structured prompt asking it to identify title, author, and chapter breaks. Claude returns structured output that Python parses.

**Last resort:** If both fail, skip the book, log the reason, and exit cleanly.

---

## Resumability

Before running any task, Python checks whether the output file already exists. If it does, the task is skipped. This means the pipeline can be interrupted and re-run at any point — it will pick up from the first missing output.

---

## Rate Limit Handling

If `claude -p` returns a rate limit error, Python waits and retries automatically. Wait time is read from the error response if available, otherwise defaults to a fixed backoff.

---

## CLI Interface

```
python run.py path/to/book.epub --slug book-slug --title "Book Title" --author "Author Name"
```

All flags optional — if omitted, Python tries to extract them from the EPUB, with Claude as fallback.

---

## Output Structure

Follows the existing convention:

```
Systems_Thinking_Books/[Book_Slug]_Extraction/
  chapter-summaries/
    01-chapter-name.md
    02-chapter-name.md
    ...
  concepts/
    01-concept-name.md
    ...
  concept-map.md
  extraction-notes.md
```

---

## Prompt Templates

Stored in `Approaches/Prompts/`. Each is a markdown file with `{{variable}}` slots
that Python fills before passing to Claude.

| Template | Purpose |
|---|---|
| `chapter-summary.md` | Summarise one chapter |
| `concept-extraction.md` | Extract concept packets from all chapter summaries |
| `concept-map.md` | Write concept map from all concept packets |
| `extraction-notes.md` | Write extraction notes from all concept packets |
| `epub-metadata.md` | Claude fallback for title, author, chapter identification |

All templates embed the voice rules and formatting standards from `claude_prompt.md`
so Claude has everything it needs inline — no file access required.

---

## App Files

```
Approaches/Subject Reader App/
  run.py              — CLI entry point
  pipeline.py         — orchestrator (task loop, skip logic, retry)
  epub_parser.py      — EPUB extraction + Claude fallback
  claude_runner.py    — subprocess wrapper (call, retry, error handling)
  requirements.txt    — ebooklib, beautifulsoup4

Approaches/Prompts/
  chapter-summary.md
  concept-extraction.md
  concept-map.md
  extraction-notes.md
  epub-metadata.md
```

---

## Out of Scope

- Phase 2A / Phase 2B merge (manual process, too context-heavy for atomic prompts)
- PDF support
- GUI
- Multi-book batch mode (run the CLI once per book)
