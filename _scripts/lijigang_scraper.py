"""Fetch all articles from lijigang.com and save as Obsidian notes."""

import argparse
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from config import save_note

BASE_URL = "https://www.lijigang.com"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
DELAY = 0.5  # seconds between requests


def fetch_html(url: str, retries: int = 3) -> str:
    """Fetch HTML content from a URL with retry."""
    for attempt in range(retries):
        try:
            response = requests.get(
                url,
                headers={"User-Agent": USER_AGENT},
                timeout=30,
            )
            response.raise_for_status()
            response.encoding = response.apparent_encoding or "utf-8"
            return response.text
        except requests.RequestException as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
    return ""


def get_all_article_links() -> list[dict]:
    """Fetch homepage and extract all article links with metadata."""
    print(f"Fetching article list from {BASE_URL}...")
    html = fetch_html(BASE_URL)
    soup = BeautifulSoup(html, "html.parser")

    articles = []
    seen = set()

    # Find all <a> tags pointing to /posts/
    for a in soup.find_all("a", href=re.compile(r"^/posts/")):
        href = a.get("href", "").strip()
        if not href or href in seen:
            continue
        seen.add(href)

        full_url = urljoin(BASE_URL, href)
        title = a.get_text(strip=True) or href

        # Try to get category from sibling/parent context
        category = ""
        parent = a.parent
        for _ in range(4):
            if parent is None:
                break
            cat_tag = parent.find(class_=re.compile(r"categ|tag|label|type", re.I))
            if cat_tag:
                category = cat_tag.get_text(strip=True)
                break
            parent = parent.parent

        articles.append({"url": full_url, "title": title, "category": category})

    print(f"Found {len(articles)} articles.")
    return articles


def extract_article_content(soup: BeautifulSoup) -> dict:
    """Extract title, date, category, and full text from article page."""
    # Title
    title = ""
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(strip=True)
    if not title:
        og = soup.find("meta", {"property": "og:title"})
        title = og["content"].strip() if og and og.get("content") else "Untitled"

    # Date
    date = ""
    for selector in [
        {"property": "article:published_time"},
        {"name": "date"},
        {"name": "publish_date"},
    ]:
        tag = soup.find("meta", selector)
        if tag and tag.get("content"):
            date = tag["content"][:10]
            break
    if not date:
        time_tag = soup.find("time")
        if time_tag:
            date = (time_tag.get("datetime") or time_tag.get_text(strip=True))[:10]

    # Category/tags
    category = ""
    for cls in [r"categ|tag|label|type|topic"]:
        tag = soup.find(class_=re.compile(cls, re.I))
        if tag:
            category = tag.get_text(strip=True)
            break

    # Main content — remove noise
    for tag in soup.find_all(["script", "style", "nav", "footer", "header", "aside", "iframe"]):
        tag.decompose()

    container = (
        soup.find("article")
        or soup.find("main")
        or soup.find("div", class_=re.compile(r"post|article|content|entry|body", re.I))
        or soup.body
    )

    content_md = ""
    if container:
        # Convert headings and paragraphs to markdown
        parts = []
        for elem in container.find_all(
            ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "blockquote", "pre", "code"]
        ):
            text = elem.get_text(strip=True)
            if not text:
                continue
            tag_name = elem.name
            if tag_name == "h1":
                parts.append(f"# {text}")
            elif tag_name == "h2":
                parts.append(f"## {text}")
            elif tag_name == "h3":
                parts.append(f"### {text}")
            elif tag_name in ("h4", "h5", "h6"):
                parts.append(f"#### {text}")
            elif tag_name == "blockquote":
                parts.append(f"> {text}")
            elif tag_name in ("pre", "code"):
                parts.append(f"```\n{text}\n```")
            elif tag_name == "li":
                parts.append(f"- {text}")
            else:
                parts.append(text)
        content_md = "\n\n".join(parts)

    return {"title": title, "date": date, "category": category, "content": content_md}


def build_note(meta: dict, url: str) -> str:
    """Build Obsidian note content from extracted article data."""
    safe_title = re.sub(r'[\\/*?:"<>|]', "", meta["title"])[:80].strip()
    domain = urlparse(url).netloc

    fm_lines = [
        "---",
        "type: article",
        f'title: "{meta["title"]}"',
        f"url: {url}",
        f'site: "{domain}"',
    ]
    if meta["date"]:
        fm_lines.append(f"date_published: {meta['date']}")
    if meta["category"]:
        fm_lines.append(f'category: "{meta["category"]}"')
    fm_lines += [
        "tags:",
        "  - source/lijigang",
        "---",
    ]
    frontmatter = "\n".join(fm_lines)

    info_parts = [f"[{domain}]({url})"]
    if meta["date"]:
        info_parts.append(meta["date"])
    if meta["category"]:
        info_parts.append(meta["category"])
    info_line = " | ".join(info_parts)

    return f"""{frontmatter}

# {meta['title']}

> [!info] {info_line}

{meta['content']}
"""


def process_article(article: dict, dry_run: bool = False) -> tuple[bool, str, str]:
    """Fetch and save a single article. Returns (success, title, path)."""
    url = article["url"]
    try:
        time.sleep(DELAY)
        html = fetch_html(url)
        soup = BeautifulSoup(html, "html.parser")
        meta = extract_article_content(soup)

        # Fallback title from link listing if page title extraction fails
        if meta["title"] == "Untitled" and article.get("title"):
            meta["title"] = article["title"]

        note = build_note(meta, url)
        safe_title = re.sub(r'[\\/*?:"<>|]', "", meta["title"])[:80].strip()
        path = f"Sources/lijigang/{safe_title}.md"

        if not dry_run:
            save_note(path, note)

        return True, meta["title"], path
    except Exception as e:
        return False, article.get("title", url), str(e)


def main():
    parser = argparse.ArgumentParser(description="Fetch all articles from lijigang.com")
    parser.add_argument("--dry-run", action="store_true", help="Parse only, do not save notes")
    parser.add_argument("--workers", type=int, default=4, help="Parallel workers (default: 4)")
    parser.add_argument("--limit", type=int, default=0, help="Limit to N articles (0 = all)")
    args = parser.parse_args()

    articles = get_all_article_links()
    if args.limit:
        articles = articles[: args.limit]

    total = len(articles)
    success, failed = 0, 0

    print(f"\nFetching full content for {total} articles ({args.workers} workers)...\n")

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(process_article, art, args.dry_run): art for art in articles
        }
        for i, future in enumerate(as_completed(futures), 1):
            ok, title, info = future.result()
            status = "✓" if ok else "✗"
            suffix = f"→ {info}" if ok else f"ERROR: {info}"
            print(f"[{i:2d}/{total}] {status} {title[:60]}  {suffix}")
            if ok:
                success += 1
            else:
                failed += 1

    print(f"\nDone: {success} saved, {failed} failed.")
    if not args.dry_run and success:
        print(f"Notes saved to Sources/lijigang/")


if __name__ == "__main__":
    main()
