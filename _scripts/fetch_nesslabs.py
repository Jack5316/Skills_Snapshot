#!/usr/bin/env python3
"""Fetch all NessLabs best articles with full content and save to vault."""

import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime

import requests
from bs4 import BeautifulSoup

VAULT_PATH = Path(__file__).parent.parent
OUTPUT_DIR = VAULT_PATH / "Sources" / "NessLabs"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

ARTICLE_URLS = [
    "https://nesslabs.com/10000-hour-rule",
    "https://nesslabs.com/active-reading",
    "https://nesslabs.com/ambition-trilemma",
    "https://nesslabs.com/asynchronous-communication",
    "https://nesslabs.com/beyond-human-consciousness",
    "https://nesslabs.com/brain-limitations",
    "https://nesslabs.com/brain-training",
    "https://nesslabs.com/brainstorming",
    "https://nesslabs.com/burnout-vs-boreout",
    "https://nesslabs.com/cobra-effect",
    "https://nesslabs.com/confirmation-bias",
    "https://nesslabs.com/creating-calm-manage-stress",
    "https://nesslabs.com/creative-input-output",
    "https://nesslabs.com/dear-diary",
    "https://nesslabs.com/decision-making",
    "https://nesslabs.com/divergent-thinking",
    "https://nesslabs.com/dunning-kruger-effect",
    "https://nesslabs.com/dust-procrastination",
    "https://nesslabs.com/eisenhower-matrix",
    "https://nesslabs.com/emotional-agility",
    "https://nesslabs.com/ethos-pathos-logos",
    "https://nesslabs.com/fail-like-a-scientist",
    "https://nesslabs.com/fear-of-failure",
    "https://nesslabs.com/feynman-technique",
    "https://nesslabs.com/flow",
    "https://nesslabs.com/fobo",
    "https://nesslabs.com/focused-mind",
    "https://nesslabs.com/free-will",
    "https://nesslabs.com/generation-effect",
    "https://nesslabs.com/genetics-of-happiness",
    "https://nesslabs.com/good-questions",
    "https://nesslabs.com/gratitude",
    "https://nesslabs.com/growth-mindset",
    "https://nesslabs.com/habits-routines-rituals",
    "https://nesslabs.com/hobbies-versus-hustles",
    "https://nesslabs.com/how-much-work-is-enough-work",
    "https://nesslabs.com/how-to-build-a-support-group",
    "https://nesslabs.com/how-to-read-a-book",
    "https://nesslabs.com/ikigai-neuroscience",
    "https://nesslabs.com/illusion-of-productivity",
    "https://nesslabs.com/illusory-correlations",
    "https://nesslabs.com/impossible-colors",
    "https://nesslabs.com/impostor-syndrome",
    "https://nesslabs.com/improve-memory",
    "https://nesslabs.com/information-diet",
    "https://nesslabs.com/inner-child-and-inner-critic",
    "https://nesslabs.com/inspiration-to-idea-sex",
    "https://nesslabs.com/interstitial-journaling",
    "https://nesslabs.com/intrinsic-motivation",
    "https://nesslabs.com/jomo",
    "https://nesslabs.com/learning-how-to-learn",
    "https://nesslabs.com/learning-loops",
    "https://nesslabs.com/learning-to-let-go",
    "https://nesslabs.com/loneliness-solitude",
    "https://nesslabs.com/manage-conflict",
    "https://nesslabs.com/marshmallow-test",
    "https://nesslabs.com/mental-gym",
    "https://nesslabs.com/mental-health-budget",
    "https://nesslabs.com/mental-models",
    "https://nesslabs.com/metacognition",
    "https://nesslabs.com/mind-garden",
    "https://nesslabs.com/mind-mapping",
    "https://nesslabs.com/mind-wandering",
    "https://nesslabs.com/mindframing",
    "https://nesslabs.com/mindframing-guide",
    "https://nesslabs.com/mindframing-writing-personal-growth",
    "https://nesslabs.com/mindful-context-switching",
    "https://nesslabs.com/mindful-productivity",
    "https://nesslabs.com/mnemonics",
    "https://nesslabs.com/motivation-beyond-money",
    "https://nesslabs.com/motivation-components",
    "https://nesslabs.com/nasa-risk-matrix",
    "https://nesslabs.com/neuroeducation",
    "https://nesslabs.com/neuromyths",
    "https://nesslabs.com/neuroproductivity",
    "https://nesslabs.com/neuroscience-of-procrastination",
    "https://nesslabs.com/note-taking",
    "https://nesslabs.com/occams-razor",
    "https://nesslabs.com/optionality-fallacy",
    "https://nesslabs.com/pari",
    "https://nesslabs.com/parkinson-law",
    "https://nesslabs.com/planning-fallacy",
    "https://nesslabs.com/productive-cognitive-load",
    "https://nesslabs.com/productivity-porn",
    "https://nesslabs.com/programmed-creativity",
    "https://nesslabs.com/psychology-of-happiness",
    "https://nesslabs.com/pygmalion-effect",
    "https://nesslabs.com/rational-benefits-of-emotions",
    "https://nesslabs.com/reading-benefits",
    "https://nesslabs.com/remember-what-you-read",
    "https://nesslabs.com/roam-research",
    "https://nesslabs.com/roam-research-beginner-guide",
    "https://nesslabs.com/roam-research-javascript-plugins",
    "https://nesslabs.com/roam-research-templates-tutorial",
    "https://nesslabs.com/roam-research-themes-custom-styling-css",
    "https://nesslabs.com/roam-research-workflow-tips",
    "https://nesslabs.com/science-based-benefits-writing",
    "https://nesslabs.com/science-of-curiosity",
    "https://nesslabs.com/second-level-thinking",
    "https://nesslabs.com/self-authorship",
    "https://nesslabs.com/self-competition",
    "https://nesslabs.com/self-education",
    "https://nesslabs.com/sleep-better",
    "https://nesslabs.com/smart-goals-pact",
    "https://nesslabs.com/soft-skills",
    "https://nesslabs.com/spaced-repetition",
    "https://nesslabs.com/speed-reading",
    "https://nesslabs.com/start-now",
    "https://nesslabs.com/systematic-inventive-thinking-inside-the-box",
    "https://nesslabs.com/taking-note-of-nature",
    "https://nesslabs.com/temporal-discounting",
    "https://nesslabs.com/ten-minute-rule",
    "https://nesslabs.com/the-best-css-themes-for-roam-research",
    "https://nesslabs.com/thinking-in-maps",
    "https://nesslabs.com/time-anxiety",
    "https://nesslabs.com/time-management",
    "https://nesslabs.com/too-busy-to-enjoy-life",
    "https://nesslabs.com/triggers",
    "https://nesslabs.com/untranslatable-words",
    "https://nesslabs.com/validity-reliability-mental-models",
    "https://nesslabs.com/why-we-worry",
    "https://nesslabs.com/work-anxiety",
    "https://nesslabs.com/work-in-public",
    "https://nesslabs.com/worrying-well",
    "https://nesslabs.com/writing-habit",
    "https://nesslabs.com/writing-thinking-tool",
]


def html_to_markdown(element):
    """Convert BeautifulSoup element to clean markdown."""
    lines = []
    for child in element.children:
        if hasattr(child, 'name'):
            tag = child.name
            text = child.get_text(strip=True)
            if not text and tag not in ['hr', 'br']:
                continue
            if tag in ['h1']:
                lines.append(f"\n# {text}\n")
            elif tag in ['h2']:
                lines.append(f"\n## {text}\n")
            elif tag in ['h3']:
                lines.append(f"\n### {text}\n")
            elif tag in ['h4']:
                lines.append(f"\n#### {text}\n")
            elif tag == 'p':
                if text:
                    lines.append(f"\n{text}\n")
            elif tag in ['ul', 'ol']:
                for i, li in enumerate(child.find_all('li', recursive=False)):
                    li_text = li.get_text(strip=True)
                    if tag == 'ul':
                        lines.append(f"- {li_text}")
                    else:
                        lines.append(f"{i+1}. {li_text}")
                lines.append("")
            elif tag == 'blockquote':
                bq_text = text.replace('\n', '\n> ')
                lines.append(f"\n> {bq_text}\n")
            elif tag in ['hr']:
                lines.append("\n---\n")
            elif tag in ['strong', 'b']:
                lines.append(f"**{text}**")
            elif tag in ['em', 'i']:
                lines.append(f"*{text}*")
        else:
            # Text node
            t = str(child).strip()
            if t:
                lines.append(t)
    return '\n'.join(lines)


def fetch_article(url):
    """Fetch a single article and return (url, title, content) or (url, None, error)."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Title
        title_tag = soup.find('h1', class_=re.compile(r'entry-title|post-title|article-title')) \
                    or soup.find('h1') \
                    or soup.find('title')
        title = title_tag.get_text(strip=True) if title_tag else url.split('/')[-1]

        # Content — try common article content selectors
        content_el = (
            soup.find('div', class_=re.compile(r'entry-content|post-content|article-content|post-body'))
            or soup.find('article')
            or soup.find('main')
        )

        if not content_el:
            return url, title, "Could not find article content"

        # Remove unwanted elements
        for el in content_el.find_all(['script', 'style', 'nav', 'footer',
                                        'aside', 'form', 'button', 'iframe',
                                        'figure']):
            el.decompose()
        for el in content_el.find_all(class_=re.compile(
                r'share|social|comment|newsletter|signup|related|sidebar|cta|widget|ad-')):
            el.decompose()

        # Get clean text
        paragraphs = []
        for el in content_el.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'ul', 'ol', 'blockquote', 'hr']):
            tag = el.name
            text = el.get_text(separator=' ', strip=True)
            if not text and tag != 'hr':
                continue
            if tag == 'h1':
                paragraphs.append(f"\n## {text}\n")
            elif tag == 'h2':
                paragraphs.append(f"\n## {text}\n")
            elif tag == 'h3':
                paragraphs.append(f"\n### {text}\n")
            elif tag == 'h4':
                paragraphs.append(f"\n#### {text}\n")
            elif tag == 'p':
                paragraphs.append(text)
            elif tag in ['ul', 'ol']:
                items = []
                for i, li in enumerate(el.find_all('li', recursive=False)):
                    li_text = li.get_text(separator=' ', strip=True)
                    if tag == 'ul':
                        items.append(f"- {li_text}")
                    else:
                        items.append(f"{i+1}. {li_text}")
                paragraphs.append('\n'.join(items))
            elif tag == 'blockquote':
                bq = text.replace('\n', '\n> ')
                paragraphs.append(f"> {bq}")
            elif tag == 'hr':
                paragraphs.append("---")

        content = '\n\n'.join(paragraphs)

        # Try to get date
        date_el = (soup.find('time') or
                   soup.find(class_=re.compile(r'date|published|post-date')))
        date_str = ""
        if date_el:
            date_str = date_el.get('datetime', date_el.get_text(strip=True))

        return url, title, content, date_str

    except Exception as e:
        return url, None, str(e), ""


def save_article(url, title, content, date_str=""):
    """Save article as markdown file."""
    slug = url.split('/')[-1]
    safe_title = re.sub(r'[^\w\s-]', '', title).strip()
    safe_title = re.sub(r'\s+', ' ', safe_title)[:80]

    filename = f"{slug}.md"
    filepath = OUTPUT_DIR / filename

    md = f"# {title}\n\n"
    md += f"**Source**: {url}\n"
    if date_str:
        md += f"**Date**: {date_str}\n"
    md += f"**Retrieved**: {datetime.now().strftime('%Y-%m-%d')}\n\n"
    md += "---\n\n"
    md += content

    filepath.write_text(md, encoding='utf-8')
    return filepath


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Fetching {len(ARTICLE_URLS)} articles → {OUTPUT_DIR}")

    ok = 0
    fail = 0
    failed_urls = []

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(fetch_article, url): url for url in ARTICLE_URLS}
        for future in as_completed(futures):
            result = future.result()
            url = result[0]
            if result[1] is None:
                print(f"  FAIL  {url}: {result[2]}")
                fail += 1
                failed_urls.append(url)
            else:
                _, title, content, date_str = result
                filepath = save_article(url, title, content, date_str)
                print(f"  OK    {title[:60]}")
                ok += 1

    print(f"\nDone: {ok} saved, {fail} failed")
    if failed_urls:
        print("Failed:")
        for u in failed_urls:
            print(f"  {u}")

    # Create index note
    index_path = OUTPUT_DIR / "_index.md"
    files = sorted(OUTPUT_DIR.glob("*.md"))
    files = [f for f in files if f.name != "_index.md"]
    index_lines = [
        "# NessLabs Best Articles",
        f"\nFetched {len(files)} articles from https://nesslabs.com/best",
        f"Retrieved: {datetime.now().strftime('%Y-%m-%d')}\n",
        "---\n",
    ]
    for f in files:
        slug = f.stem
        url = f"https://nesslabs.com/{slug}"
        # Read title from file
        content = f.read_text(encoding='utf-8')
        title_match = re.match(r'^# (.+)', content)
        title = title_match.group(1) if title_match else slug
        index_lines.append(f"- [[NessLabs/{f.stem}|{title}]]")

    index_path.write_text('\n'.join(index_lines), encoding='utf-8')
    print(f"Index: {index_path}")


if __name__ == "__main__":
    main()
