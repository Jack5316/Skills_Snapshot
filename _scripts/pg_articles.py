"""Scrape all Paul Graham essays with full content into Obsidian notes."""

import argparse
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from config import save_note, VAULT_PATH

BASE_URL = "https://www.paulgraham.com/"
INDEX_URL = BASE_URL + "articles.html"
OUTPUT_DIR = "Sources/Paul Graham"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": USER_AGENT})


def fetch(url: str, retries: int = 3) -> str:
    """Fetch HTML from a URL with retries."""
    for attempt in range(retries):
        try:
            resp = SESSION.get(url, timeout=30)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
    return ""


def get_article_links() -> list[tuple[str, str]]:
    """Return list of (title, url) for all PG essays."""
    html = fetch(INDEX_URL)
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        title = a.get_text(strip=True)
        # Only article pages (relative .html links, no subdirs, no mailto)
        if (
            href.endswith(".html")
            and "/" not in href
            and href != "articles.html"
            and title
            and len(title) > 3
        ):
            results.append((title, BASE_URL + href))
    return results


def extract_article(html: str) -> tuple[str, str]:
    """Extract (date, full_text_markdown) from a PG article HTML page."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove scripts/styles
    for tag in soup.find_all(["script", "style"]):
        tag.decompose()

    # PG's site uses a simple table layout; the essay is in the widest font block
    # Try to find the main content table cell
    body = soup.body or soup

    # Look for the date — PG often puts it near the top in a small font or table
    date = ""
    # Try to find date patterns like "Month YYYY" in first few text nodes
    full_text = body.get_text(separator="\n")
    date_match = re.search(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b",
        full_text[:500],
    )
    if date_match:
        date = date_match.group(0)

    # Extract content: PG pages use <font> tags inside <table> cells
    # Find the largest block of paragraph text
    paragraphs = []

    # Try font tags (PG's old-style markup)
    font_blocks = body.find_all("font")
    if font_blocks:
        # Pick the block with the most text
        best = max(font_blocks, key=lambda f: len(f.get_text()))
        paragraphs = _extract_paragraphs(best)

    # Fallback: just grab all <p> tags from body
    if not paragraphs:
        p_tags = body.find_all("p")
        paragraphs = [p.get_text(strip=True) for p in p_tags if p.get_text(strip=True)]

    # Final fallback: raw body text
    if not paragraphs:
        paragraphs = [line.strip() for line in full_text.split("\n") if line.strip()]

    return date, "\n\n".join(paragraphs)


def _extract_paragraphs(element) -> list[str]:
    """Walk an element and collect paragraph-level text chunks."""
    chunks = []
    # Treat <p> and <br><br> as paragraph separators
    # Collect text by iterating direct children
    current = []
    for child in element.children:
        if hasattr(child, "name"):
            if child.name in ("p", "br"):
                # flush
                text = " ".join(current).strip()
                if text:
                    chunks.append(text)
                current = []
                if child.name == "p":
                    text = child.get_text(strip=True)
                    if text:
                        chunks.append(text)
            elif child.name in ("h1", "h2", "h3", "h4"):
                text = " ".join(current).strip()
                if text:
                    chunks.append(text)
                current = []
                heading_text = child.get_text(strip=True)
                if heading_text:
                    level = "#" * int(child.name[1])
                    chunks.append(f"{level} {heading_text}")
            else:
                inner = child.get_text(separator=" ", strip=True)
                if inner:
                    current.append(inner)
        else:
            # NavigableString
            text = str(child).strip()
            if text:
                current.append(text)

    text = " ".join(current).strip()
    if text:
        chunks.append(text)

    return [c for c in chunks if c.strip()]


def safe_filename(title: str) -> str:
    """Convert title to a filesystem-safe filename."""
    name = re.sub(r'[\\/*?:"<>|]', "", title)
    name = name.strip().strip(".")
    return name[:100]


def article_exists(title: str) -> bool:
    """Check if we already scraped this article."""
    path = VAULT_PATH / OUTPUT_DIR / f"{safe_filename(title)}.md"
    return path.exists()


def scrape_article(title: str, url: str) -> dict:
    """Fetch and save a single article. Returns status dict."""
    try:
        html = fetch(url)
        date, content = extract_article(html)

        if not content:
            return {"title": title, "status": "empty", "url": url}

        # Build note
        date_line = f"\n**Date:** {date}" if date else ""
        note = f"""# {title}
{date_line}
**Source:** [{url}]({url})
**Author:** Paul Graham

---

{content}
"""
        fname = safe_filename(title)
        save_note(f"{OUTPUT_DIR}/{fname}.md", note)
        return {"title": title, "status": "ok", "url": url}

    except Exception as e:
        return {"title": title, "status": "error", "error": str(e), "url": url}


def main():
    parser = argparse.ArgumentParser(description="Scrape all Paul Graham essays into Obsidian")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent fetch workers (default: 5)")
    parser.add_argument("--skip-existing", action="store_true", default=True, help="Skip already-saved articles")
    parser.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds delay between batches (default: 0.5)")
    args = parser.parse_args()

    print("Fetching article index from paulgraham.com...")
    articles = get_article_links()
    print(f"Found {len(articles)} articles.")

    if args.skip_existing:
        to_scrape = [(t, u) for t, u in articles if not article_exists(t)]
        skipped = len(articles) - len(to_scrape)
        if skipped:
            print(f"Skipping {skipped} already-saved articles.")
    else:
        to_scrape = articles

    print(f"Scraping {len(to_scrape)} articles with {args.workers} workers...\n")

    ok, errors, empty = [], [], []

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(scrape_article, t, u): (t, u) for t, u in to_scrape}
        for i, future in enumerate(as_completed(futures), 1):
            result = future.result()
            status = result["status"]
            if status == "ok":
                ok.append(result["title"])
                print(f"[{i}/{len(to_scrape)}] ✓ {result['title']}")
            elif status == "empty":
                empty.append(result["title"])
                print(f"[{i}/{len(to_scrape)}] ○ {result['title']} (empty)")
            else:
                errors.append(result)
                print(f"[{i}/{len(to_scrape)}] ✗ {result['title']} — {result.get('error', '?')}")

            # Gentle rate limiting between batches
            if i % args.workers == 0:
                time.sleep(args.delay)

    print(f"\n=== Done ===")
    print(f"  Saved:  {len(ok)}")
    print(f"  Empty:  {len(empty)}")
    print(f"  Errors: {len(errors)}")
    if errors:
        print("\nFailed articles:")
        for e in errors:
            print(f"  - {e['title']}: {e.get('error', '?')}")
    print(f"\nNotes saved to: {VAULT_PATH / OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
