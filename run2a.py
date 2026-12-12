# CLI entry point for Phase 2A: incremental integration of a new book into the merged knowledge base

import argparse
import sys
from pathlib import Path

import pipeline2a


def main():
    parser = argparse.ArgumentParser(
        description="Integrate a new book's concepts into the merged knowledge base (Phase 2A)."
    )
    parser.add_argument(
        "extraction_folder",
        help="Path to the [book]_Extraction/ folder (absolute, or relative to --base-dir)",
    )
    parser.add_argument(
        "--book-title",
        required=True,
        help="Book title string",
    )
    parser.add_argument(
        "--author",
        required=True,
        help="Author name string",
    )
    parser.add_argument(
        "--base-dir",
        default=None,
        help="Directory containing merged/concepts/ (default: ./output)",
    )
    args = parser.parse_args()

    # 1. Resolve paths
    script_dir = Path(__file__).parent
    prompts_dir = script_dir / "prompts"
    base_dir = Path(args.base_dir).expanduser() if args.base_dir else script_dir / "output"

    # 2. Resolve extraction_dir
    provided = Path(args.extraction_folder)
    if provided.is_absolute() and provided.exists():
        extraction_dir = provided
    else:
        candidate = base_dir / args.extraction_folder
        if candidate.exists():
            extraction_dir = candidate
        else:
            print(f"Error: extraction folder not found at '{provided}' or '{candidate}'")
            sys.exit(1)

    # 3. Validate extraction_dir has concepts/ with at least one .md file
    concepts_dir = extraction_dir / "concepts"
    concept_files = sorted(concepts_dir.glob("*.md")) if concepts_dir.exists() else []
    if not concept_files:
        print(f"No concept files found in {extraction_dir}/concepts/")
        sys.exit(1)

    # 4. Validate merged/concepts exists and has .md files
    merged_concepts_dir = base_dir / "merged" / "concepts"
    merged_files = sorted(merged_concepts_dir.glob("*.md")) if merged_concepts_dir.exists() else []
    if not merged_files:
        print("merged/concepts/ not found or empty — run Phase 2B first.")
        sys.exit(1)

    # 5. Print startup summary
    print("=== Phase 2A — Incremental Merge ===")
    print(f"Book:              {args.book_title}")
    print(f"Author:            {args.author}")
    print(f"Extraction folder: {extraction_dir}")
    print(f"Concepts to process: {len(concept_files)}")
    print(f"Existing merged concepts: {len(merged_files)}")

    # 6. Run the pipeline
    pipeline2a.run_pipeline2a(extraction_dir, args.book_title, args.author, base_dir, prompts_dir)


if __name__ == "__main__":
    main()
