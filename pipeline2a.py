# Orchestrates Phase 2A: incremental integration of a new book into the merged knowledge base

import os
import re
from pathlib import Path

from claude_runner import run_claude, build_prompt


def build_merged_index(merged_concepts_dir) -> str:
    """
    Reads all .md files in merged_concepts_dir, sorted by filename.
    For each file, extracts the title from frontmatter and the first sentence
    of the Core definition section.
    Returns all lines joined with \\n, or empty string if dir doesn't exist or
    has no .md files.
    """
    merged_concepts_dir = Path(merged_concepts_dir)
    if not merged_concepts_dir.exists():
        return ""

    md_files = sorted(merged_concepts_dir.glob("*.md"))
    if not md_files:
        return ""

    lines = []
    for filepath in md_files:
        content = filepath.read_text(encoding="utf-8")

        # Extract title from frontmatter
        title = ""
        in_frontmatter = False
        frontmatter_done = False
        frontmatter_count = 0
        for line in content.splitlines():
            stripped = line.strip()
            if stripped == "---":
                frontmatter_count += 1
                if frontmatter_count == 1:
                    in_frontmatter = True
                    continue
                elif frontmatter_count == 2:
                    frontmatter_done = True
                    break
            if in_frontmatter and re.match(r'^title:', stripped):
                title = re.sub(r'^title:', '', stripped).strip().strip('"').strip("'")

        # Extract first sentence of ## Core definition section
        first_sentence = ""
        in_core = False
        for line in content.splitlines():
            if re.match(r'^##\s+Core definition', line):
                in_core = True
                continue
            if in_core:
                if re.match(r'^##', line):
                    break
                if line.strip():
                    text = line.strip()
                    period_pos = text.find('.')
                    if period_pos != -1:
                        first_sentence = text[:period_pos + 1]
                    else:
                        first_sentence = text
                    break

        lines.append(f"{filepath.name} | {title} | {first_sentence}")

    return "\n".join(lines)


def get_books_from_frontmatter(filepath) -> list:
    """
    Reads file and finds `books:` line in frontmatter (between --- markers).
    Collects all `  - ` lines immediately following it.
    Returns list of stripped book title strings, or [] on any failure.
    """
    try:
        filepath = Path(filepath)
        content = filepath.read_text(encoding="utf-8")

        lines = content.splitlines()
        in_frontmatter = False
        frontmatter_count = 0
        in_books = False
        books = []

        for line in lines:
            if line.strip() == "---":
                frontmatter_count += 1
                if frontmatter_count == 1:
                    in_frontmatter = True
                    continue
                elif frontmatter_count == 2:
                    break
            if not in_frontmatter:
                continue

            if re.match(r'^books:', line):
                in_books = True
                continue

            if in_books:
                if re.match(r'^  - ', line):
                    book_title = line.strip()
                    book_title = re.sub(r'^-\s*', '', book_title).strip().strip('"').strip("'")
                    books.append(book_title)
                else:
                    break

        return books
    except Exception:
        return []


def parse_classification(text) -> dict | None:
    """
    Parses three-line output from phase2a-classify.md.
    Looks for lines starting with CASE:, TARGET:, REASONING: (case-insensitive).
    Returns dict with case (int), target (str or None), reasoning (str),
    or None if CASE line is missing or not a valid int 1-6.
    """
    case_val = None
    target_val = None
    reasoning_val = ""

    for line in text.splitlines():
        stripped = line.strip()
        lower = stripped.lower()
        if lower.startswith("case:"):
            raw = stripped[len("case:"):].strip()
            try:
                case_val = int(raw)
            except ValueError:
                return None
        elif lower.startswith("target:"):
            raw = stripped[len("target:"):].strip()
            if raw.upper() == "NONE" or raw == "":
                target_val = None
            else:
                target_val = raw
        elif lower.startswith("reasoning:"):
            reasoning_val = stripped[len("reasoning:"):].strip()

    if case_val is None:
        return None
    if case_val not in (1, 2, 3, 4, 5, 6):
        return None

    return {
        "case": case_val,
        "target": target_val,
        "reasoning": reasoning_val,
    }


def run_classify(concept_path, merged_index, prompts_dir, plan_dir) -> dict | None:
    """
    Classifies a concept packet against the merged index.
    Resumes from saved classification if one already exists.
    Returns parsed classification dict or None on failure.
    """
    concept_path = Path(concept_path)
    prompts_dir = Path(prompts_dir)
    plan_dir = Path(plan_dir)

    classification_path = plan_dir / (concept_path.stem + ".classification.txt")

    if classification_path.exists() and classification_path.stat().st_size > 0:
        saved = classification_path.read_text(encoding="utf-8")
        parsed = parse_classification(saved)
        return parsed

    prompt = build_prompt(prompts_dir / "phase2a-classify.md", {
        "new_concept": concept_path.read_text(encoding="utf-8"),
        "merged_index": merged_index,
    })

    result = run_claude(prompt)
    if result is None:
        print("  ✗ Classification failed")
        return None

    classification_path.write_text(result, encoding="utf-8")

    parsed = parse_classification(result)
    if parsed is None:
        print("  ✗ Could not parse classification output")
        return None

    return parsed


def run_update(concept_path, target_path, case, book_title, author, prompts_dir) -> bool:
    """
    Updates an existing merged concept packet with content from the new concept.
    Returns True on success, False on failure.
    """
    concept_path = Path(concept_path)
    target_path = Path(target_path)
    prompts_dir = Path(prompts_dir)

    books = get_books_from_frontmatter(target_path)
    if book_title in books:
        print("  → skip (already merged)")
        return True

    prompt = build_prompt(prompts_dir / "phase2a-update.md", {
        "new_concept": concept_path.read_text(encoding="utf-8"),
        "existing_merged_packet": target_path.read_text(encoding="utf-8"),
        "case": str(case),
        "new_book_title": book_title,
        "new_author": author,
    })

    result = run_claude(prompt)
    if result:
        target_path.write_text(result, encoding="utf-8")
        return True

    return False


def run_create(concept_path, merged_concepts_dir, merged_index, book_title, author, prompts_dir) -> tuple:
    """
    Creates a new merged concept packet from a new-book concept.
    Returns (success, output_path).
    """
    concept_path = Path(concept_path)
    merged_concepts_dir = Path(merged_concepts_dir)
    prompts_dir = Path(prompts_dir)

    output_filename = concept_path.name
    output_path = merged_concepts_dir / output_filename
    if output_path.exists():
        output_path = merged_concepts_dir / ("new-" + output_filename)

    prompt = build_prompt(prompts_dir / "phase2a-create.md", {
        "new_concept": concept_path.read_text(encoding="utf-8"),
        "new_book_title": book_title,
        "new_author": author,
        "merged_index": merged_index,
    })

    result = run_claude(prompt)
    if result:
        output_path.write_text(result, encoding="utf-8")
        return (True, output_path)

    return (False, output_path)


def run_pipeline2a(extraction_dir, book_title, author, base_dir, prompts_dir):
    """
    Runs Phase 2A: integrates all concept packets from extraction_dir into the
    merged knowledge base at base_dir/merged/.
    """
    extraction_dir = Path(extraction_dir)
    base_dir = Path(base_dir)
    prompts_dir = Path(prompts_dir)

    merged_dir = base_dir / "merged"
    merged_concepts_dir = merged_dir / "concepts"
    novel_md_path = merged_dir / "novel-concepts.md"
    plan_dir = extraction_dir / "2a-plan"
    plan_dir.mkdir(exist_ok=True)

    concepts_dir = extraction_dir / "concepts"
    concept_files = sorted(concepts_dir.glob("*.md"))

    merged_index = build_merged_index(merged_concepts_dir)
    if not merged_index:
        print(f"  ✗ No merged concepts found in {merged_concepts_dir} — aborting Phase 2A")
        return

    novel_list = []
    classified = 0
    updated = 0
    created = 0
    skipped = 0
    failed = 0

    print(f"=== Phase 2A: {book_title} ===")
    print(f"Concepts to process: {len(concept_files)}")
    print(f"Existing merged concepts: {len(list(merged_concepts_dir.glob('*.md')))}")

    for concept_file in concept_files:
        print(f"\n[{concept_file.name}]")

        classification = run_classify(concept_file, merged_index, prompts_dir, plan_dir)
        if classification is None:
            failed += 1
            continue

        classified += 1
        case = classification["case"]
        target = classification["target"]
        print(f"  Case {case}: {classification['reasoning']}")

        if case in (1, 2, 3, 4):
            if not target:
                print(f"  ✗ No target filename returned for Case {case}")
                failed += 1
                continue
            target_path = merged_concepts_dir / target
            if not target_path.exists():
                print(f"  ✗ Target '{target}' not found in merged/concepts/")
                failed += 1
                continue
            ok = run_update(concept_file, target_path, case, book_title, author, prompts_dir)
            if ok:
                updated += 1
                print(f"  ✓ Updated {target}")
            else:
                failed += 1
                print(f"  ✗ Update failed")

        elif case == 5:
            ok, out_path = run_create(concept_file, merged_concepts_dir, merged_index, book_title, author, prompts_dir)
            if ok:
                created += 1
                print(f"  ✓ Created {out_path.name}")
            else:
                failed += 1
                print(f"  ✗ Create failed")

        elif case == 6:
            novel_list.append(concept_file)
            skipped += 1
            print(f"  → Unique — will add to novel-concepts.md")

    # Handle novel concepts
    if novel_list:
        print(f"\n[Novel Concepts — {len(novel_list)} to add to novel-concepts.md]")
        for cp in novel_list:
            content = cp.read_text(encoding="utf-8")

            # Set novelty: unique if not already
            for old_novelty in ("novelty: core", "novelty: supporting"):
                if old_novelty in content:
                    content = content.replace(old_novelty, "novelty: unique")

            # Add only-in if not present
            if "only-in:" not in content and "novelty: unique" in content:
                content = content.replace("novelty: unique", f"novelty: unique\nonly-in: {book_title}")

            cp.write_text(content, encoding="utf-8")

            # Extract title for index entry
            title = ""
            for line in content.splitlines():
                if line.strip().startswith("title:"):
                    title = line.split("title:", 1)[1].strip().strip('"').strip("'")
                    break

            # Append to novel-concepts.md
            if novel_md_path.exists():
                with open(novel_md_path, "a", encoding="utf-8") as f:
                    f.write(f"- [[{cp.stem}|{title}]] — {book_title} — _(description needed)_\n")

            print(f"  ✓ {cp.name}")

    print(f"""
=== Phase 2A complete ===
Concepts classified:        {classified}
Merged packets updated:     {updated}
New merged packets created: {created}
Unique/novel flagged:       {skipped}
Failed:                     {failed}
""")

    if failed > 0:
        print(f"Re-run to retry failed concepts (already-classified concepts will be skipped).")
