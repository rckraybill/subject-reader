# CLI entry point for the per-book extraction pipeline

import argparse
import sys
import os
from pathlib import Path

import epub_parser
import pipeline
import claude_runner


def main():
    parser = argparse.ArgumentParser(
        description="Extract structured knowledge from an EPUB book."
    )
    parser.add_argument(
        "epub_path",
        help="Path to the EPUB file",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Book title (overrides EPUB metadata)",
    )
    parser.add_argument(
        "--author",
        default=None,
        help="Author name (overrides EPUB metadata)",
    )
    parser.add_argument(
        "--slug",
        default=None,
        help="Output folder slug (generated from title if omitted)",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Directory that receives the [slug]_Extraction folder (default: ./output)",
    )
    args = parser.parse_args()

    # 1. Validate epub_path
    epub_path = args.epub_path
    if not os.path.exists(epub_path) or not epub_path.lower().endswith(".epub"):
        print(f"Error: '{epub_path}' is not a valid .epub file path.")
        sys.exit(1)

    # 2. Determine paths
    script_dir = Path(__file__).parent
    prompts_dir = script_dir / "prompts"
    base_dir = Path(args.out_dir).expanduser() if args.out_dir else script_dir / "output"
    base_dir.mkdir(parents=True, exist_ok=True)

    # 3. Try to parse the EPUB
    book = epub_parser.parse_epub(epub_path)

    # 4. Fallback to Claude if parsing failed
    if book is None:
        print("EPUB parsing failed — trying Claude fallback...")

        raw = epub_parser.get_raw_sample(epub_path)
        if raw is None:
            print("Could not read EPUB at all. Skipping.")
            sys.exit(1)

        prompt = claude_runner.build_prompt(
            prompts_dir / "epub-metadata.md",
            {"raw_text_sample": raw},
        )

        result = claude_runner.run_claude(prompt)
        if result is None:
            print("Claude metadata fallback also failed. Skipping.")
            sys.exit(1)

        parsed_title = None
        parsed_author = None
        parsed_chapters = []

        for line in result.splitlines():
            line = line.strip()
            if line.startswith("TITLE:"):
                parsed_title = line[len("TITLE:"):].strip()
            elif line.startswith("AUTHOR:"):
                parsed_author = line[len("AUTHOR:"):].strip()
            elif line.startswith("CHAPTERS:"):
                raw_chapters = line[len("CHAPTERS:"):].strip()
                parsed_chapters = [ch.strip() for ch in raw_chapters.split(",") if ch.strip()]

        book = {
            "title": parsed_title if parsed_title and parsed_title != "UNKNOWN" else None,
            "author": parsed_author if parsed_author and parsed_author != "UNKNOWN" else None,
            "chapters": [
                {"index": i + 1, "title": ch, "text": ""}
                for i, ch in enumerate(parsed_chapters)
            ],
        }

        print(
            "Warning: chapter text unavailable from fallback — "
            "chapter summaries will be empty."
        )

    # 5. Apply CLI overrides
    if args.title:
        book["title"] = args.title
    if args.author:
        book["author"] = args.author

    # 6. Generate slug
    if args.slug:
        slug = args.slug
    elif book["title"]:
        slug = pipeline.slugify(book["title"])
    else:
        slug = "unknown-book"
    print(f"Slug: {slug}")

    # 7. Set and create output directory
    output_dir = base_dir / f"{slug}_Extraction"
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}")

    # 8. Print book info
    print(f"Title:          {book['title'] or 'Unknown'}")
    print(f"Author:         {book['author'] or 'Unknown'}")
    print(f"Chapters found: {len(book['chapters'])}")

    # 9. Run the pipeline
    pipeline.run_pipeline(book, output_dir, prompts_dir)


if __name__ == "__main__":
    main()
