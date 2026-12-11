"""Open the SEC filings cited in the evidence ledgers and look for each figure.

Run: SEC_CONTACT="name@example.com" python scripts/check_sec_sources.py
sec.gov refuses clients that do not declare a contact address, so the address
is read from the SEC_CONTACT environment variable and never stored. Filings
are saved under data/raw/sec/ (gitignored). The output lists, per ledger row,
whether the value appears in the filing text and the surrounding words, for a
person to confirm before a row is marked `verified-primary`.
"""
import csv
import hashlib
import html
import os
import re
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

LEDGERS = ("research/ai-venture/evidence.csv", "research/longevity/evidence.csv")


def text_of(page):
    """Visible text of an HTML page with whitespace collapsed."""
    page = re.sub(r"(?is)<(script|style).*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def spellings(value):
    """Ways a ledger number may be printed: 1306 -> 1306, 1,306, 1.306."""
    try:
        number = float(value)
    except ValueError:
        return []
    number = abs(number)
    forms = {f"{number:g}", f"{number:,.0f}" if number == int(number)
             else f"{number:,}", f"{number:.1f}"}
    if number >= 1000:
        forms.add(f"{number / 1000:g}")
    return sorted(forms, key=len, reverse=True)


def find(text, value, width=90):
    """First occurrence of the value as a whole number, with context."""
    for form in spellings(value):
        match = re.search(rf"(?<![\d.,]){re.escape(form)}(?![\d]|[.,]\d)", text)
        if match:
            return text[max(0, match.start() - width):match.end() + width]
    return None


def main():
    contact = os.environ.get("SEC_CONTACT", "").strip()
    if not contact:
        sys.exit("set SEC_CONTACT to the contact address sec.gov should see")
    cache = Path("data/raw/sec")
    cache.mkdir(parents=True, exist_ok=True)
    pages = {}
    for ledger in LEDGERS:
        with open(ledger, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                url = row["source_url"]
                if "sec.gov" not in url:
                    continue
                if url not in pages:
                    target = cache / (hashlib.sha1(url.encode()).hexdigest()[:12]
                                      + ".htm")
                    if not target.exists():
                        request = Request(url, headers={
                            "User-Agent": f"Asymmetrica research {contact}"})
                        with urlopen(request, timeout=60) as response:
                            target.write_bytes(response.read())
                        time.sleep(0.5)
                    pages[url] = text_of(target.read_text(errors="replace"))
                context = find(pages[url], row["value"])
                print(f"{'FOUND  ' if context else 'MISSING'} "
                      f"{row['entity']} | {row['metric']} | {row['value']} "
                      f"{row['unit']}\n    {url}\n    {context or ''}\n")


if __name__ == "__main__":
    main()
