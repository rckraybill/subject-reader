# Handles EPUB file parsing and text extraction

import sys
import warnings
from bs4 import XMLParsedAsHTMLWarning
from ebooklib import epub, ITEM_DOCUMENT
from bs4 import BeautifulSoup

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


def extract_metadata(epub_path):
    """
    Reads EPUB metadata using ebooklib.

    Returns {"title": str or None, "author": str or None}, or None if both
    fields are missing or empty.
    """
    try:
        book = epub.read_epub(epub_path)

        title = None
        author = None

        title_meta = book.get_metadata('DC', 'title')
        if title_meta:
            raw = title_meta[0][0]
            if raw and raw.strip():
                title = raw.strip()

        author_meta = book.get_metadata('DC', 'creator')
        if author_meta:
            raw = author_meta[0][0]
            if raw and raw.strip():
                author = raw.strip()

        if title is None and author is None:
            return None

        return {"title": title, "author": author}

    except Exception as e:
        print(f"epub_parser.extract_metadata: error reading {epub_path}: {e}")
        return None


def parse_epub(epub_path):
    """
    Parses an EPUB file and returns structured chapter data.

    Returns:
        {
            "title": str or None,
            "author": str or None,
            "chapters": [{"index": int, "title": str, "text": str}, ...]
        }
    or None if no chapters were found or an exception occurred.
    """
    try:
        book = epub.read_epub(epub_path)

        metadata = extract_metadata(epub_path)
        if metadata:
            title = metadata.get("title")
            author = metadata.get("author")
        else:
            title = None
            author = None

        chapters = []
        chapter_index = 1

        for item_id, _ in book.spine:
            item = book.get_item_with_id(item_id)

            if item is None:
                continue
            if item.get_type() != ITEM_DOCUMENT:
                continue

            content = item.get_content()
            soup = BeautifulSoup(content, 'lxml')
            text = soup.get_text(separator='\n', strip=True)

            if len(text) < 200:
                continue

            chapter_title = None
            for tag in ('h1', 'h2', 'h3'):
                heading = soup.find(tag)
                if heading:
                    heading_text = heading.get_text(strip=True)
                    if heading_text:
                        chapter_title = heading_text
                        break

            if chapter_title is None:
                chapter_title = f"Chapter {chapter_index}"

            chapters.append({
                "index": chapter_index,
                "title": chapter_title,
                "text": text,
            })
            chapter_index += 1

        if not chapters:
            return None

        return {"title": title, "author": author, "chapters": chapters}

    except Exception as e:
        print(f"epub_parser.parse_epub: error parsing {epub_path}: {e}")
        return None


def get_raw_sample(epub_path, max_chars=8000):
    """
    Returns a raw text sample from the first few EPUB spine items.

    Concatenates extracted text until max_chars is reached, then trims to
    max_chars. Returns None on any exception.
    """
    try:
        book = epub.read_epub(epub_path)

        collected = []
        total = 0

        for item_id, _ in book.spine:
            item = book.get_item_with_id(item_id)
            if item is None:
                continue
            if item.get_type() != ITEM_DOCUMENT:
                continue

            content = item.get_content()
            soup = BeautifulSoup(content, 'lxml')
            text = soup.get_text(separator='\n', strip=True)

            collected.append(text)
            total += len(text)

            if total >= max_chars:
                break

        return ''.join(collected)[:max_chars]

    except Exception as e:
        print(f"epub_parser.get_raw_sample: error reading {epub_path}: {e}")
        return None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python epub_parser.py path/to/book.epub")
        sys.exit(1)

    path = sys.argv[1]
    result = parse_epub(path)

    if result is None:
        print("Failed to parse EPUB or no chapters found.")
        sys.exit(1)

    print(f"Title:    {result['title']}")
    print(f"Author:   {result['author']}")
    print(f"Chapters: {len(result['chapters'])}")

    if result['chapters']:
        first = result['chapters'][0]
        print(f"\nChapter 1 — {first['title']}")
        print(first['text'][:200])
