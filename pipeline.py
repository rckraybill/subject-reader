# Orchestrates the full per-book extraction pipeline

import os
import re
from pathlib import Path

from claude_runner import run_claude, build_prompt


def output_exists(path) -> bool:
    """Returns True if the file at path exists and has size > 0."""
    p = Path(path)
    return p.exists() and p.stat().st_size > 0


def slugify(text) -> str:
    """Converts a string to a kebab-case filename slug."""
    text = text.lower()
    text = re.sub(r'[ _]+', '-', text)
    text = re.sub(r'[^a-z0-9-]', '', text)
    text = re.sub(r'-+', '-', text)
    text = text.strip('-')
    return text


def read_files_in_dir(directory) -> str:
    """
    Reads all .md files in directory, sorted by filename.
    Concatenates them with \\n\\n---\\n\\n as separator.
    Returns empty string if no .md files are found.
    """
    directory = Path(directory)
    if not directory.exists():
        return ""

    md_files = sorted(directory.glob("*.md"))
    if not md_files:
        return ""

    parts = []
    for filepath in md_files:
        with open(filepath, "r", encoding="utf-8") as f:
            parts.append(f.read())

    return "\n\n---\n\n".join(parts)


def run_chapter_summaries(book, output_dir, prompts_dir) -> tuple:
    """
    Runs chapter summary generation for each chapter in the book.
    Returns (succeeded, failed) counts.
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    summaries_dir = output_dir / "chapter-summaries"
    summaries_dir.mkdir(parents=True, exist_ok=True)

    succeeded = 0
    failed = 0

    for chapter in book["chapters"]:
        chapter_index = chapter["index"]
        nn = str(chapter_index).zfill(2)
        chapter_slug = slugify(chapter["title"])
        output_path = summaries_dir / f"{nn}-{chapter_slug}.md"

        if output_exists(output_path):
            print(f"  → skip {nn}-{chapter_slug}.md (exists)")
            continue

        prompt = build_prompt(prompts_dir / "chapter-summary.md", {
            "book_title": book["title"] or "Unknown",
            "author": book["author"] or "Unknown",
            "chapter_number": str(chapter_index),
            "chapter_title": chapter["title"],
            "chapter_text": chapter["text"],
        })

        result = run_claude(prompt)

        if result:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"  ✓ Chapter {nn}: {chapter['title']}")
            succeeded += 1
        else:
            print(f"  ✗ Chapter {nn}: {chapter['title']} — Claude call failed")
            failed += 1

    return (succeeded, failed)


def run_concept_identification(book, output_dir, prompts_dir) -> list:
    """
    Runs concept identification for each chapter summary.
    Returns a deduplicated list of dicts: [{"name": str, "description": str, "chapters": [int]}]
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    identified_dir = output_dir / "concepts-identified"
    identified_dir.mkdir(exist_ok=True)

    summary_files = sorted((output_dir / "chapter-summaries").glob("*.md"))

    accumulated = []  # list of {"name": str, "description": str, "chapters": [int]}

    for chapter in book["chapters"]:
        chapter_index = chapter["index"]
        nn = str(chapter_index).zfill(2)
        id_path = identified_dir / f"{nn}-identified.txt"

        if output_exists(id_path):
            print(f"  → skip chapter {nn} identification (exists)")
        else:
            # Find the summary file for this chapter by nn- prefix
            matching = [f for f in summary_files if f.name.startswith(f"{nn}-")]
            if not matching:
                print(f"  → skip chapter {nn}: no summary file found")
                continue
            summary_path = matching[0]

            with open(summary_path, "r", encoding="utf-8") as f:
                chapter_summary = f.read()

            prompt = build_prompt(prompts_dir / "concept-identification.md", {
                "book_title": book["title"] or "Unknown",
                "author": book["author"] or "Unknown",
                "chapter_number": str(chapter_index),
                "chapter_title": chapter["title"],
                "chapter_summary": chapter_summary,
            })

            result = run_claude(prompt, timeout=120)

            if result is None:
                print(f"  ✗ Chapter {nn} concept identification — Claude call failed")
                continue

            with open(id_path, "w", encoding="utf-8") as f:
                f.write(result)

        # Parse the identification file
        with open(id_path, "r", encoding="utf-8") as f:
            content = f.read()

        if content.strip() == "NONE":
            continue

        blocks = re.split(r'\n---\n', content)
        for block in blocks:
            block = block.strip()
            if not block:
                continue

            concept_line = ""
            description_line = ""
            for line in block.splitlines():
                if line.startswith("CONCEPT:"):
                    concept_line = line[len("CONCEPT:"):].strip()
                elif line.startswith("DESCRIPTION:"):
                    description_line = line[len("DESCRIPTION:"):].strip()

            if not concept_line or not description_line:
                continue

            # Deduplicate: case-insensitive match on name
            existing_entry = next(
                (c for c in accumulated if c["name"].lower() == concept_line.lower()),
                None
            )
            if existing_entry:
                existing_entry["chapters"].append(chapter_index)
            else:
                accumulated.append({
                    "name": concept_line,
                    "description": description_line,
                    "chapters": [chapter_index],
                })

    return accumulated


def run_concept_packets(book, output_dir, prompts_dir, concepts) -> tuple:
    """
    Writes one concept packet per identified concept.
    Returns (succeeded, failed) counts.
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    concepts_dir = output_dir / "concepts"
    concepts_dir.mkdir(exist_ok=True)

    # Pre-load all chapter summaries keyed by chapter index (int)
    chapter_summaries = {}
    for summary_file in sorted((output_dir / "chapter-summaries").glob("*.md")):
        match = re.match(r'^(\d+)-', summary_file.name)
        if match:
            chapter_num = int(match.group(1))
            with open(summary_file, "r", encoding="utf-8") as f:
                chapter_summaries[chapter_num] = f.read()

    succeeded = 0
    failed = 0

    for i, concept in enumerate(concepts, start=1):
        nn = str(i).zfill(2)
        concept_slug = slugify(concept["name"])
        output_path = concepts_dir / f"{nn}-{concept_slug}.md"

        if output_exists(output_path):
            print(f"  → skip {nn}-{concept_slug}.md (exists)")
            continue

        relevant_parts = [
            chapter_summaries[ch]
            for ch in concept["chapters"]
            if ch in chapter_summaries
        ]
        if relevant_parts:
            relevant_summaries = "\n\n---\n\n".join(relevant_parts)
        else:
            relevant_summaries = "\n\n---\n\n".join(chapter_summaries.values())

        prompt = build_prompt(prompts_dir / "concept-extraction.md", {
            "book_title": book["title"] or "Unknown",
            "author": book["author"] or "Unknown",
            "concept_name": concept["name"],
            "concept_description": concept["description"],
            "relevant_summaries": relevant_summaries,
        })

        result = run_claude(prompt, timeout=180)

        if result:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"  ✓ {nn}-{concept_slug}.md")
            succeeded += 1
        else:
            print(f"  ✗ {concept['name']} — failed")
            failed += 1

    return (succeeded, failed)


def build_compact_concepts(concepts_dir) -> str:
    """
    Builds a compact concept index from all concept packets in concepts_dir.
    Extracts title from frontmatter and first sentence from ## What it is section.
    Returns a markdown list suitable for concept map / extraction notes prompts.
    """
    concepts_dir = Path(concepts_dir)
    lines = []
    for filepath in sorted(concepts_dir.glob("*.md")):
        title = None
        first_sentence = None
        in_what_it_is = False

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        for line in content.splitlines():
            if line.startswith("title:") and title is None:
                title = line[len("title:"):].strip().strip('"')
            if re.match(r'^##\s+What it is', line):
                in_what_it_is = True
                continue
            if in_what_it_is and line.strip():
                # Take first non-empty line after the header
                first_sentence = line.strip().split(". ")[0] + "."
                break
            if in_what_it_is and re.match(r'^##', line):
                break  # Hit next section without finding content

        if title:
            entry = f"**{title}**"
            if first_sentence:
                entry += f" — {first_sentence}"
            lines.append(entry)

    return "\n".join(lines)


def run_concept_map(book, output_dir, prompts_dir) -> bool:
    """
    Generates the concept map from extracted concept packets.
    Returns True on success.
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    output_path = output_dir / "concept-map.md"

    if output_exists(output_path):
        print("  → skip concept-map.md (exists)")
        return True

    concepts_dir = output_dir / "concepts"
    if not any(concepts_dir.glob("*.md")):
        print("  ✗ No concept packets found — skipping concept map")
        return False

    concept_packets = build_compact_concepts(concepts_dir)

    prompt = build_prompt(prompts_dir / "concept-map.md", {
        "book_title": book["title"] or "Unknown",
        "author": book["author"] or "Unknown",
        "concept_packets": concept_packets,
    })

    result = run_claude(prompt)

    if result:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)
        print("  ✓ concept-map.md")
        return True
    else:
        print("  ✗ concept-map.md — Claude call failed")
        return False


def run_extraction_notes(book, output_dir, prompts_dir) -> bool:
    """
    Generates extraction notes from extracted concept packets.
    Returns True on success.
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    output_path = output_dir / "extraction-notes.md"

    if output_exists(output_path):
        print("  → skip extraction-notes.md (exists)")
        return True

    concepts_dir = output_dir / "concepts"
    if not any(concepts_dir.glob("*.md")):
        print("  ✗ No concept packets found — skipping extraction notes")
        return False

    concept_packets = build_compact_concepts(concepts_dir)

    prompt = build_prompt(prompts_dir / "extraction-notes.md", {
        "book_title": book["title"] or "Unknown",
        "author": book["author"] or "Unknown",
        "concept_packets": concept_packets,
    })

    result = run_claude(prompt)

    if result:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)
        print("  ✓ extraction-notes.md")
        return True
    else:
        print("  ✗ extraction-notes.md — Claude call failed")
        return False


def run_pipeline(book, output_dir, prompts_dir):
    """
    Runs the full per-book extraction pipeline in order:
      1. Chapter summaries
      2. Concept extraction
      3. Concept map
      4. Extraction notes
    Prints a header and summary on completion.
    """
    output_dir = Path(output_dir)
    prompts_dir = Path(prompts_dir)

    print(f"=== Starting pipeline for: {book['title']} ===")

    print("\n[Chapter Summaries]")
    ch_ok, ch_fail = run_chapter_summaries(book, output_dir, prompts_dir)

    print("\n[Concept Identification]")
    concepts = run_concept_identification(book, output_dir, prompts_dir)
    print(f"  {len(concepts)} concepts identified")

    print("\n[Concept Packets]")
    co_ok, co_fail = run_concept_packets(book, output_dir, prompts_dir, concepts)

    print("\n[Concept Map]")
    map_ok = run_concept_map(book, output_dir, prompts_dir)

    print("\n[Extraction Notes]")
    notes_ok = run_extraction_notes(book, output_dir, prompts_dir)

    print("\n=== Pipeline complete ===")
    print(f"Chapters: {ch_ok} succeeded, {ch_fail} failed")
    print(f"Concepts: {co_ok} written, {co_fail} failed")
    print(f"Concept map: {'OK' if map_ok else 'FAILED'}")
    print(f"Extraction notes: {'OK' if notes_ok else 'FAILED'}")
