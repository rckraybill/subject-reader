# Subject Reader

A command-line pipeline that takes an EPUB and produces a structured set of study notes: a summary per chapter, one file per concept, a concept map, and a notes file describing how the extraction went.

I built it to stop doing this by hand. The extraction prompts already worked; the manual part was opening a book, splitting it into chapters, pasting each chapter into a chat window, saving the output to the right filename, and keeping track of which pieces were done. This moves that bookkeeping into code.

## How it works

Python does the file handling. The model writes the prose. The two never overlap.

1. Parse the EPUB for title, author, and chapter text.
2. Fill a prompt template (`prompts/*.md`) by substituting placeholders such as `{{chapter_text}}`.
3. Send the filled prompt to `claude --print` and capture the response.
4. Write the response to a file, then move to the next task.

If the EPUB's metadata or chapter structure is broken, the parser returns nothing and the pipeline falls back to sending a sample of raw text to the model and asking for a metadata block back.

Output layout, written next to the book name:

```
[book-slug]_Extraction/
  chapter-summaries/01-chapter-name.md
  concepts/01-concept-name.md
  concept-map.md
  extraction-notes.md
```

Two properties matter more than speed here:

- **Resumable.** Every task checks whether its output file already exists and is non-empty before running. Interrupt it, fix a prompt, run it again, and it picks up where it stopped.
- **Rate-limit aware.** A failed call is retried with a delay when the response looks like a 429 or a rate-limit message, and the run continues rather than dropping the chapter.

### Phase 2A

`run2a.py` is a second entry point for a different job: when a new book has already been extracted, fold its concepts into a merged knowledge base without redoing the whole merge.

Each new concept is classified against an index of existing merged concepts — overlap, extension, conflict, same term meaning something else, genuinely new, or unique to this book — and the result is written to a scratch `2a-plan/` folder before anything is edited. That way an interrupted merge knows which concepts it has already classified.

## Running it

Requires Python 3.9+ and the Claude Code CLI on `PATH` (`claude --print`).

```bash
pip install -r requirements.txt
python run.py path/to/book.epub
```

Optional overrides:

```bash
python run.py book.epub --title "Book Title" --author "Author Name" --slug book-slug --out-dir ./output
```

Phase 2A, against an existing extraction folder:

```bash
python run2a.py output/book-slug_Extraction \
  --book-title "Book Title" \
  --author "Author Name" \
  --base-dir ./output
```

## Layout

| Path | Purpose |
|---|---|
| `run.py` | Phase 1 CLI: EPUB in, extraction folder out |
| `pipeline.py` | Phase 1 orchestration and resumability checks |
| `run2a.py` | Phase 2A CLI: merge one book into an existing base |
| `pipeline2a.py` | Phase 2A orchestration, including the classification step |
| `epub_parser.py` | EPUB metadata and chapter extraction, plus raw-text fallback |
| `claude_runner.py` | Prompt templating, the `claude` subprocess call, retries |
| `prompts/` | The prompt templates, with `{{placeholder}}` slots |
| `docs/` | The scopes and task tree written before the code |

## Status

This is an early project. It was written over a few days in March 2026 as an experiment in driving a headless model as a processing engine, and the prompts were revised more than the code was. It works, and it produced real output I used, but:

- There are no tests. Nothing checks that a template's placeholders still match the keys the code supplies.
- The classification step parses `CASE:` / `TARGET:` lines out of free text rather than asking for JSON, so a chatty response can break one concept.
- It shells out to one specific CLI. Swapping providers means rewriting `claude_runner.py`.
- The full cross-book merge (Phase 2B) was still a manual step.

If I picked it up again, the first changes would be a test suite around prompt building and output parsing, structured JSON responses for the classification call, and a config file instead of a growing set of flags.

## Notes

- `docs/` contains the original scope documents, written for a larger book-notes workspace this was carved out of. Paths in those documents refer to that workspace, not to this repo.
- The prompts are the part worth reading. The Python is mostly plumbing around them.
