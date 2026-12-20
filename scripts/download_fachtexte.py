#!/usr/bin/env python3
"""
Download all Fachtexte from DZ archive.
Handles PDF links that redirect to actual PDF files.

Kategorien:
  - "Fachtext" / "Publikation": verlinkte PDF wird geladen (die Website hat
    neue Papiere ab ca. Nov. 2026 von "Fachtext" auf "Publikation" umgestellt).
  - "Geldbrief": hat keine eigene PDF; die Webseite wird per Headless-Chrome
    als "<Titel> - Dezernat Zukunft.pdf" gedruckt (Konvention der bestehenden
    Geldbrief-PDFs). Nur Geldbriefe ab GELDBRIEF_SINCE, sonst kaeme das ganze
    Archiv (~170 Stueck).
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from datetime import date
import tempfile
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Configuration
BASE_URL = "https://dezernatzukunft.org"
ARCHIVE_URL = f"{BASE_URL}/publikationen"
OUTPUT_DIR = Path(__file__).parent.parent / "publikationen"
DELAY = 0.5  # seconds between requests
MAX_PAGES = 30  # safety cap; loop stops early once a page has no article cards
WIKI_DIR = Path(__file__).parent.parent / "wiki" / "publikationen"

PDF_CATEGORIES = ("Fachtext", "Publikation")
GELDBRIEF_CATEGORY = "Geldbrief"
GELDBRIEF_SINCE = date(2026, 10, 19)  # aeltere Geldbriefe werden nicht automatisch geholt
GELDBRIEF_SUFFIX = " - Dezernat Zukunft"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chrome",
]

GERMAN_MONTHS = {
    "januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4, "mai": 5,
    "juni": 6, "juli": 7, "august": 8, "september": 9, "oktober": 10,
    "november": 11, "dezember": 12,
}


def parse_german_date(text: str):
    """'10. Dezember 2026' -> date(2026, 12, 10); None if unparsable."""
    m = re.match(r"\s*(\d{1,2})\.\s*([A-Za-zÄÖÜäöü]+)\s+(\d{4})", text or "")
    if not m:
        return None
    month = GERMAN_MONTHS.get(m.group(2).lower())
    if not month:
        return None
    try:
        return date(int(m.group(3)), month, int(m.group(1)))
    except ValueError:
        return None

def get_archive_page(page_num: int) -> str:
    """Fetch an archive listing page (1-indexed; page 1 has no /page: suffix)."""
    url = ARCHIVE_URL if page_num == 1 else f"{ARCHIVE_URL}/page:{page_num}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.text

def extract_articles(html: str) -> list:
    """Extract article cards from an archive listing page.

    The listing shows every category (Fachtext, Publikation, Geldbrief,
    Dashboard, ...) on the same unfiltered page; each card carries its
    category as visible text in `.article-card__category`, so filtering
    happens here rather than via a URL query param (the site's category
    filter is client-side JS, no server-rendered filtered URL exists).

    Returns dicts {url, category, kind, title, date} for PDF categories and
    Geldbriefe; other categories are dropped.
    """
    soup = BeautifulSoup(html, 'html.parser')
    articles = []
    seen = set()

    for card in soup.find_all('a', class_=re.compile(r'\barticle-card\b')):
        href = card.get('href')
        if not href or not href.startswith(BASE_URL) or href in seen:
            continue
        category_tag = card.find(class_='article-card__category')
        category = category_tag.get_text(strip=True) if category_tag else ''
        if category in PDF_CATEGORIES:
            kind = 'pdf'
        elif category == GELDBRIEF_CATEGORY:
            kind = 'geldbrief'
        else:
            continue
        title_tag = card.find(class_='article-card__title')
        date_tag = card.find(class_='article-card__date')
        seen.add(href)
        articles.append({
            'url': href,
            'category': category,
            'kind': kind,
            'title': title_tag.get_text(strip=True) if title_tag else '',
            'date': parse_german_date(date_tag.get_text(strip=True) if date_tag else ''),
        })

    return articles


def extract_article_links(html: str) -> list:
    """URLs of cards that carry a PDF (Fachtext/Publikation)."""
    return [a['url'] for a in extract_articles(html) if a['kind'] == 'pdf']


def find_chrome():
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
        found = shutil.which(c)
        if found:
            return found
    return None


def print_page_to_pdf(url: str, output_path: Path, chrome: str) -> bool:
    """Render a web page to PDF with headless Chrome/Edge."""
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--virtual-time-budget=15000",
           f"--print-to-pdf={output_path}", url]
    try:
        subprocess.run(cmd, capture_output=True, timeout=120)
    except Exception as e:
        print(f"  Print error: {e}")
        return False
    return output_path.exists() and output_path.stat().st_size > 10_000


def wiki_web_slugs() -> set:
    """Last path segment of every web_url in wiki/publikationen/*.md."""
    slugs = set()
    for md in WIKI_DIR.glob('*.md'):
        try:
            head = md.read_text(encoding='utf-8')[:4000]
        except Exception:
            continue
        m = re.search(r'^web_url:\s*"?([^"\n]+)"?', head, re.M)
        if m:
            slugs.add(m.group(1).strip().rstrip('/').split('/')[-1].lower())
    return slugs


def find_pdf_link(article_url: str) -> tuple:
    """
    Visit article page and find PDF download link.
    Handles redirects to actual PDF files.
    Returns (pdf_url, title, final_pdf_url).
    """
    try:
        response = requests.get(article_url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Get title
        title_tag = soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else "Unknown"

        pdf_link = None

        # Method 0: current site template marks the PDF card with class "file--pdf"
        file_link = soup.find('a', class_=re.compile(r'\bfile--pdf\b'))
        if file_link and file_link.get('href'):
            pdf_link = file_link['href']

        # Method 1: Look for "Download PDF" links (case insensitive)
        if not pdf_link:
            for link in soup.find_all('a', href=True):
                link_text = link.get_text(strip=True).lower()
                if 'download' in link_text and 'pdf' in link_text:
                    pdf_link = link['href']
                    break
                if link_text == 'pdf' or link_text == 'download':
                    pdf_link = link['href']
                    break

        # Method 2: Look for links containing author-year pattern (common for DZ)
        if not pdf_link:
            for link in soup.find_all('a', href=True):
                href = link['href']
                # Pattern: /author-year-title/ or direct .pdf
                if re.search(r'/[a-z]+-\d{4}-', href.lower()) or href.endswith('.pdf'):
                    pdf_link = href
                    break

        # Method 3: Look for wp-content/uploads PDF links
        if not pdf_link:
            for link in soup.find_all('a', href=True):
                href = link['href']
                if 'wp-content/uploads' in href and '.pdf' in href:
                    pdf_link = href
                    break

        # Method 4: Any .pdf link
        if not pdf_link:
            for link in soup.find_all('a', href=True):
                if link['href'].endswith('.pdf'):
                    pdf_link = link['href']
                    break

        if not pdf_link:
            return None, title, None

        # Make absolute URL
        if not pdf_link.startswith('http'):
            pdf_link = urljoin(article_url, pdf_link)

        # Follow redirects to get actual PDF URL
        try:
            head_response = requests.head(pdf_link, allow_redirects=True, timeout=30)
            final_url = head_response.url

            # Check if it's actually a PDF
            content_type = head_response.headers.get('content-type', '')
            if 'pdf' in content_type or final_url.endswith('.pdf'):
                return pdf_link, title, final_url
            else:
                # Try GET request to follow redirects
                get_response = requests.get(pdf_link, allow_redirects=True, timeout=30, stream=True)
                final_url = get_response.url
                if final_url.endswith('.pdf'):
                    return pdf_link, title, final_url
        except requests.RequestException:
            pass

        return pdf_link, title, pdf_link

    except Exception as e:
        print(f"  Error: {e}")
        return None, None, None

def download_pdf(pdf_url: str, output_path: Path) -> bool:
    """Download a PDF file, following redirects."""
    try:
        response = requests.get(pdf_url, timeout=60, stream=True, allow_redirects=True)
        response.raise_for_status()

        # Verify it's a PDF
        content_type = response.headers.get('content-type', '')
        if 'pdf' not in content_type and not response.url.endswith('.pdf'):
            print(f"  Not a PDF: {content_type}")
            return False

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return True
    except Exception as e:
        print(f"  Download error: {e}")
        return False

def file_md5(path: Path) -> str:
    """MD5 of a file's bytes, read in chunks."""
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build_hash_index(directory: Path) -> dict:
    """Map md5 -> filename for every PDF already on disk.

    The site serves the same PDF under varying filenames (en dash vs hyphen,
    typographic vs straight apostrophe, long vs short title), so a filename
    check alone re-downloads files we already have. Content hashing catches
    those.
    """
    index = {}
    for pdf in directory.glob('*.pdf'):
        index.setdefault(file_md5(pdf), pdf.name)
    return index


def sanitize_filename(name: str) -> str:
    """Create a safe filename from title."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    if len(name) > 100:
        name = name[:100]
    return name

def main():
    print("DZ Fachtexte Downloader v2")
    print("=" * 50)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Get existing files (case-insensitive matching)
    existing = {f.stem.lower() for f in OUTPUT_DIR.glob('*.pdf')}
    print(f"Bereits vorhanden: {len(existing)} PDFs")
    print("Baue Hash-Index der vorhandenen PDFs...")
    hash_index = build_hash_index(OUTPUT_DIR)
    print(f"  {len(hash_index)} verschiedene Inhalte")

    # Collect all article links from Fachtexte pages
    print("\nSammle Fachtexte-Links...")
    all_articles = []
    geldbriefe = []

    for page in range(1, MAX_PAGES + 1):
        print(f"  Seite {page}...")
        try:
            html = get_archive_page(page)
            cards = extract_articles(html)
            links = [a['url'] for a in cards if a['kind'] == 'pdf']
            gb = [a for a in cards if a['kind'] == 'geldbrief']
            print(f"    {len(links)} Fachtext/Publikation-Links, {len(gb)} Geldbriefe")
            if not cards and page > 1:
                break
            all_articles.extend(links)
            geldbriefe.extend(gb)
        except Exception as e:
            print(f"    Fehler: {e}")
            break
        time.sleep(DELAY)

    # Deduplicate
    all_articles = list(dict.fromkeys(all_articles))
    print(f"\nGesamt: {len(all_articles)} Artikel")

    # Process each article
    print("\nVerarbeite Artikel...")
    results = {
        'downloaded': [],
        'skipped': [],
        'duplicates_removed': [],
        'no_pdf': [],
        'error': [],
        'geldbriefe_skipped': [],
    }

    for i, article_url in enumerate(all_articles, 1):
        slug = article_url.rstrip('/').split('/')[-1]
        print(f"\n[{i}/{len(all_articles)}] {slug[:50]}")

        # Find PDF
        pdf_link, title, final_url = find_pdf_link(article_url)

        if not pdf_link:
            print("  Kein PDF gefunden")
            results['no_pdf'].append({'url': article_url, 'title': title})
            continue

        if not title:
            title = slug

        # Create filename
        filename = sanitize_filename(title) + ".pdf"
        output_path = OUTPUT_DIR / filename

        # Check if exists
        if sanitize_filename(title).lower() in existing or output_path.exists():
            print("  Uebersprungen (existiert)")
            results['skipped'].append(filename)
            continue

        # Download to a temp file first, so a duplicate never lands in the corpus
        download_url = final_url if final_url else pdf_link
        print(f"  Lade: {filename[:60]}...")

        fd, tmp_name = tempfile.mkstemp(suffix='.pdf', dir=str(OUTPUT_DIR))
        os.close(fd)
        tmp_path = Path(tmp_name)

        if download_pdf(download_url, tmp_path):
            digest = file_md5(tmp_path)
            if digest in hash_index:
                tmp_path.unlink()
                print(f"  Duplikat von '{hash_index[digest]}' - verworfen")
                results['duplicates_removed'].append({
                    'filename': filename,
                    'duplicate_of': hash_index[digest],
                })
            else:
                tmp_path.replace(output_path)
                print("  OK")
                results['downloaded'].append(filename)
                existing.add(sanitize_filename(title).lower())
                hash_index[digest] = filename
        else:
            tmp_path.unlink(missing_ok=True)
            print("  FEHLER")
            results['error'].append({'filename': filename, 'url': download_url})

        time.sleep(DELAY)

    # Geldbriefe: print web page to PDF (only those since GELDBRIEF_SINCE)
    new_gb = [g for g in geldbriefe if g['date'] and g['date'] >= GELDBRIEF_SINCE]
    print(f"\nGeldbriefe seit {GELDBRIEF_SINCE.isoformat()}: {len(new_gb)}")
    if new_gb:
        chrome = find_chrome()
        known_slugs = wiki_web_slugs()
        if not chrome:
            print("  Kein Chrome/Edge gefunden - Geldbriefe uebersprungen")
        for g in new_gb:
            slug = g['url'].rstrip('/').split('/')[-1].lower()
            stem = sanitize_filename(g['title'] or slug) + GELDBRIEF_SUFFIX
            filename = stem + ".pdf"
            output_path = OUTPUT_DIR / filename
            print(f"\n[Geldbrief] {slug[:50]}")
            if slug in known_slugs or stem.lower() in existing or output_path.exists():
                print("  Uebersprungen (existiert)")
                results['geldbriefe_skipped'].append(filename)
                continue
            if not chrome:
                results['error'].append({'filename': filename, 'url': g['url']})
                continue
            if print_page_to_pdf(g['url'], output_path, chrome):
                print("  OK (Webseite gedruckt)")
                results['downloaded'].append(filename)
                existing.add(stem.lower())
            else:
                output_path.unlink(missing_ok=True)
                print("  FEHLER beim Drucken")
                results['error'].append({'filename': filename, 'url': g['url']})
            time.sleep(DELAY)

    # Summary
    print("\n" + "=" * 50)
    print("Zusammenfassung")
    print("=" * 50)
    print(f"Heruntergeladen: {len(results['downloaded'])}")
    print(f"Uebersprungen:   {len(results['skipped'])}")
    print(f"Duplikate:       {len(results['duplicates_removed'])}")
    print(f"Kein PDF:        {len(results['no_pdf'])}")
    print(f"Fehler:          {len(results['error'])}")

    if results['no_pdf']:
        print("\nArtikel ohne PDF:")
        for item in results['no_pdf'][:10]:
            print(f"  - {item.get('title', item.get('url', 'Unknown'))}")
        if len(results['no_pdf']) > 10:
            print(f"  ... und {len(results['no_pdf']) - 10} weitere")

    # Save results
    results_file = OUTPUT_DIR / "download_log.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nLog: {results_file}")

    # Final count
    final_count = len(list(OUTPUT_DIR.glob('*.pdf')))
    print(f"\nPDFs gesamt: {final_count}")

if __name__ == '__main__':
    main()
