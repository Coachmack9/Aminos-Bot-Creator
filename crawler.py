"""Website crawling helpers: find a client's pages and pull readable text from them."""
import time
from collections import deque
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from defusedxml import ElementTree as ET

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ClientOnboardingBot/1.0)"}
TIMEOUT = 10
MAX_SITEMAP_LINKS = 500
MAX_CRAWL_PAGES = 100
MAX_CHARS_PER_PAGE = 6000
SITEMAP_NS = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def normalize_url(url):
    """Return a clean http(s) URL, or None if the input is not usable."""
    url = (url or "").strip()
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    return url


def _get(url):
    return requests.get(url, headers=HEADERS, timeout=TIMEOUT)


def extract_text(html):
    """Return (title, text) from raw HTML, keeping headings, paragraphs and list items."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "noscript"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    parts = [el.get_text(" ", strip=True) for el in soup.find_all(["h1", "h2", "h3", "p", "li"])]
    text = " ".join(p for p in parts if p)
    return title, text[:MAX_CHARS_PER_PAGE]


def scrape_pages(urls, log=lambda msg: None, delay=0.5):
    """Fetch each URL and return {url: (title, text)}. Failures are logged and skipped."""
    pages = {}
    for raw in urls:
        url = normalize_url(raw)
        if not url or url in pages:
            continue
        try:
            log(f"Reading {url}")
            resp = _get(url)
            resp.raise_for_status()
            title, text = extract_text(resp.content)
            if text:
                pages[url] = (title or url, text)
            time.sleep(delay)
        except Exception as exc:  # network errors should not stop onboarding
            log(f"Could not read {url}: {exc}")
    return pages


def parse_sitemap(sitemap_url, depth=0):
    """Collect page URLs from a sitemap or sitemap index (nested up to 3 levels)."""
    links = set()
    if depth > 3:
        return links
    try:
        resp = _get(sitemap_url)
        if resp.status_code != 200:
            return links
        root = ET.fromstring(resp.content)
        if root.tag.endswith("sitemapindex"):
            for loc in root.findall("ns:sitemap/ns:loc", SITEMAP_NS):
                if loc.text:
                    links |= parse_sitemap(loc.text.strip(), depth + 1)
                if len(links) >= MAX_SITEMAP_LINKS:
                    break
        elif root.tag.endswith("urlset"):
            for loc in root.findall(".//ns:loc", SITEMAP_NS):
                if loc.text:
                    links.add(loc.text.strip())
    except Exception:
        pass
    return links


def get_site_links(url, log=lambda msg: None):
    """Return up to 500 links from the sitemap, or crawl up to 100 pages if none exists."""
    parsed = urlparse(url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    links = set()
    for name in ("sitemap.xml", "sitemap_index.xml", "sitemap-index.xml"):
        sitemap_url = urljoin(base, name)
        log(f"Checking {sitemap_url}")
        links |= parse_sitemap(sitemap_url)
        if links:
            break
    if links:
        return sorted(links)[:MAX_SITEMAP_LINKS]

    log("No sitemap found, crawling the site")
    visited, queue, found = set(), deque([url]), set()
    while queue and len(found) < MAX_CRAWL_PAGES:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        try:
            resp = _get(current)
            soup = BeautifulSoup(resp.content, "html.parser")
            found.add(current)
            for a in soup.find_all("a", href=True):
                full = urljoin(current, a["href"]).split("#")[0]
                if urlparse(full).netloc == parsed.netloc and full not in visited:
                    queue.append(full)
        except Exception:
            continue
    return sorted(found)
