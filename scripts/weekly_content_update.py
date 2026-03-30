#!/usr/bin/env python3
"""Weekly content refresh for publications and software download metrics.

Updates:
- publications.qmd: discovers new PubMed PMIDs for Dahham Alsoud and appends
  entries into the correct section (first/senior vs co-author).
- software.qmd: refreshes phdcocktail download count from CRAN logs.
- data/known_pmids.txt: updates canonical PMID baseline for delta checks.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List, Sequence


ROOT = Path(__file__).resolve().parents[1]
PUBLICATIONS_PATH = ROOT / "publications.qmd"
SOFTWARE_PATH = ROOT / "software.qmd"
KNOWN_PMIDS_PATH = ROOT / "data" / "known_pmids.txt"

PUBMED_SEARCH_TERM = '(Alsoud D[Author] OR "Alsoud Dahham"[Author])'
PUBMED_DB = "pubmed"
PUBMED_RETMAX = 200
CRAN_PACKAGE = "phdcocktail"
CRAN_START_DATE = "2017-01-01"


def fetch_json(url: str) -> object:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "dahhamalsoud-site-updater/1.0 (+https://github.com/DahhamAlsoud/dahhamalsoud-site-src)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def extract_pmids(text: str) -> set[str]:
    """Extract canonical PMIDs from both labels and PubMed links."""
    label_ids = set(re.findall(r"PMID:\s*([0-9]+)", text))
    link_ids = set(re.findall(r"pubmed\.ncbi\.nlm\.nih\.gov/([0-9]+)/", text))
    return label_ids | link_ids


def load_known_pmids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    values = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and line.isdigit():
            values.add(line)
    return values


def save_known_pmids(path: Path, pmids: Iterable[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sorted_pmids = sorted(set(pmids), key=lambda x: int(x))
    body = [
        "# Canonical known PMIDs for automated publication updates.",
        "# One PMID per line.",
        *sorted_pmids,
        "",
    ]
    path.write_text("\n".join(body), encoding="utf-8")


def fetch_pubmed_pmids() -> List[str]:
    params = {
        "db": PUBMED_DB,
        "term": PUBMED_SEARCH_TERM,
        "retmax": str(PUBMED_RETMAX),
        "retmode": "json",
        "sort": "pub+date",
    }
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
        + urllib.parse.urlencode(params)
    )
    data = fetch_json(url)
    ids = data.get("esearchresult", {}).get("idlist", [])  # type: ignore[assignment]
    return [str(x) for x in ids]


def batched(values: Sequence[str], size: int) -> Iterable[List[str]]:
    for i in range(0, len(values), size):
        yield list(values[i : i + size])


def fetch_pubmed_summaries(pmids: Sequence[str]) -> Dict[str, Dict[str, object]]:
    result: Dict[str, Dict[str, object]] = {}
    if not pmids:
        return result

    for group in batched(pmids, 100):
        params = {
            "db": PUBMED_DB,
            "id": ",".join(group),
            "retmode": "json",
        }
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
            + urllib.parse.urlencode(params)
        )
        payload = fetch_json(url)
        records = payload.get("result", {})  # type: ignore[assignment]

        for pmid in group:
            rec = records.get(str(pmid), {}) if isinstance(records, dict) else {}
            title = clean_text(str(rec.get("title", "")))
            journal = clean_text(
                str(rec.get("fulljournalname") or rec.get("source") or "Journal")
            )
            authors_obj = rec.get("authors", [])
            authors: List[str] = []
            if isinstance(authors_obj, list):
                for author in authors_obj:
                    if isinstance(author, dict) and author.get("name"):
                        authors.append(clean_text(str(author["name"])))

            result[str(pmid)] = {
                "title": title,
                "journal": journal,
                "authors": authors,
            }

    return result


def classify_author_role(authors: Sequence[str]) -> str:
    normalized = [a.lower() for a in authors]
    hits = [i for i, name in enumerate(normalized) if "alsoud" in name]
    if not hits:
        return "co"
    if 0 in hits or (len(normalized) - 1) in hits:
        return "first_senior"
    return "co"


def format_publication_entry(title: str, journal: str, pmid: str) -> List[str]:
    safe_title = title.rstrip(".").strip()
    safe_journal = journal.strip()
    return [
        f"-   {safe_title}.\\",
        f"    [*{safe_journal}*]{{style=\"color:#2e2d29\"}} [*PMID: {pmid}*](https://pubmed.ncbi.nlm.nih.gov/{pmid}/){{style=\"color:#006CB8\"}}",
    ]


def insert_entries_after_section(
    text: str, heading: str, entries: Sequence[List[str]]
) -> str:
    if not entries:
        return text

    lines = text.splitlines()
    heading_idx = next((i for i, line in enumerate(lines) if line.strip() == heading), -1)
    if heading_idx < 0:
        raise RuntimeError(f"Heading not found: {heading}")

    block_start = -1
    for i in range(heading_idx + 1, len(lines)):
        if lines[i].strip() == "::: {.pub-list}":
            block_start = i
            break
    if block_start < 0:
        raise RuntimeError(f"pub-list block not found for heading: {heading}")

    insert_at = block_start + 1
    while insert_at < len(lines) and lines[insert_at].strip() == "":
        insert_at += 1

    new_lines: List[str] = []
    for entry in entries:
        new_lines.extend(entry)

    lines[insert_at:insert_at] = new_lines
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def update_publications() -> int:
    content = PUBLICATIONS_PATH.read_text(encoding="utf-8")
    existing_pmids = extract_pmids(content)
    known_pmids = load_known_pmids(KNOWN_PMIDS_PATH) | existing_pmids

    candidate_pmids = fetch_pubmed_pmids()
    new_pmids = [p for p in candidate_pmids if p not in known_pmids]
    summaries = fetch_pubmed_summaries(new_pmids)

    first_senior_entries: List[List[str]] = []
    co_author_entries: List[List[str]] = []
    added_pmids: List[str] = []

    for pmid in new_pmids:
        summary = summaries.get(pmid)
        if not summary:
            continue
        title = clean_text(str(summary.get("title", "")))
        journal = clean_text(str(summary.get("journal", "")))
        authors = summary.get("authors", [])
        if not title or not journal:
            continue

        entry = format_publication_entry(title, journal, pmid)
        role = classify_author_role(authors if isinstance(authors, list) else [])
        if role == "first_senior":
            first_senior_entries.append(entry)
        else:
            co_author_entries.append(entry)
        added_pmids.append(pmid)

    updated = content
    updated = insert_entries_after_section(
        updated, "## As a first/senior author", first_senior_entries
    )
    updated = insert_entries_after_section(updated, "## As a co-author", co_author_entries)

    if updated != content:
        PUBLICATIONS_PATH.write_text(updated, encoding="utf-8")

    save_known_pmids(KNOWN_PMIDS_PATH, known_pmids | set(added_pmids))
    return len(added_pmids)


def fetch_cran_download_total(package: str, start_date: str, end_date: str) -> int:
    url = (
        "https://cranlogs.r-pkg.org/downloads/total/"
        f"{start_date}:{end_date}/{package}"
    )
    data = fetch_json(url)
    if not isinstance(data, list) or not data:
        raise RuntimeError(f"Unexpected CRAN response for {package}: {data!r}")
    row = data[0]
    downloads = row.get("downloads")
    if not isinstance(downloads, int):
        raise RuntimeError(f"Missing downloads in CRAN response: {row!r}")
    return downloads


def update_downloads() -> bool:
    content = SOFTWARE_PATH.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    downloads = fetch_cran_download_total(CRAN_PACKAGE, CRAN_START_DATE, today)
    replacement = f"Downloads: **{downloads:,}**"
    updated = re.sub(r"Downloads:\s*\*\*[0-9,]+\*\*", replacement, content, count=1)
    if updated != content:
        SOFTWARE_PATH.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> int:
    publications_added = update_publications()
    downloads_changed = update_downloads()

    print(f"New publications added: {publications_added}")
    print(f"Software downloads updated: {'yes' if downloads_changed else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
