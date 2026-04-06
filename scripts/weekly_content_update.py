#!/usr/bin/env python3
"""Generate a weekly markdown report for downloads and PubMed deltas.

This script does not modify site content or open pull requests. It writes:
- reports/weekly-content-report.md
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
KNOWN_PMIDS_PATH = ROOT / "data" / "known_pmids.txt"
REPORT_PATH = ROOT / "reports" / "weekly-content-report.md"

PUBMED_SEARCH_TERM = '(Alsoud D[Author] OR "Alsoud Dahham"[Author])'
PUBMED_DB = "pubmed"
PUBMED_RETMAX = 200
CRAN_PACKAGE = "phdcocktail"
CRAN_START_DATE = "2017-01-01"


def fetch_json(url: str) -> object:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "dahhamalsoud-site-monitor/1.0 (+https://github.com/DahhamAlsoud/dahhamalsoud-site-src)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def load_known_pmids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    values = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and line.isdigit():
            values.add(line)
    return values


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
            pub_date = clean_text(str(rec.get("pubdate") or "N/A"))
            authors_obj = rec.get("authors", [])
            authors: List[str] = []
            if isinstance(authors_obj, list):
                for author in authors_obj:
                    if isinstance(author, dict) and author.get("name"):
                        authors.append(clean_text(str(author["name"])))

            result[str(pmid)] = {
                "title": title,
                "journal": journal,
                "pub_date": pub_date,
                "authors": authors,
            }

    return result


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


def build_markdown_report(
    generated_at: dt.datetime,
    downloads: int,
    known_pmids: set[str],
    all_pubmed_pmids: Sequence[str],
    new_pmids: Sequence[str],
    summaries: Dict[str, Dict[str, object]],
) -> str:
    generated_utc = generated_at.astimezone(dt.timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )
    lines: List[str] = []
    lines.append("# Weekly Content Monitor Report")
    lines.append("")
    lines.append(f"- Generated: `{generated_utc}`")
    lines.append("- Scope: `phdcocktail` downloads and PubMed delta check")
    lines.append("")
    lines.append("## Downloads")
    lines.append("")
    lines.append(f"- Package: `{CRAN_PACKAGE}`")
    lines.append(f"- Date window: `{CRAN_START_DATE}` to `{generated_at.date().isoformat()}`")
    lines.append(f"- Total downloads: **{downloads:,}**")
    lines.append(
        f"- Source: https://cranlogs.r-pkg.org/downloads/total/{CRAN_START_DATE}:{generated_at.date().isoformat()}/{CRAN_PACKAGE}"
    )
    lines.append("")
    lines.append("## PubMed Monitor")
    lines.append("")
    lines.append(f"- Search term: `{PUBMED_SEARCH_TERM}`")
    lines.append(f"- PMIDs found in PubMed: **{len(all_pubmed_pmids)}**")
    lines.append(f"- PMIDs in baseline (`data/known_pmids.txt`): **{len(known_pmids)}**")
    lines.append(f"- New PMIDs vs baseline: **{len(new_pmids)}**")
    lines.append("")
    lines.append("## New Publications")
    lines.append("")

    if not new_pmids:
        lines.append("No new publications detected.")
        lines.append("")
        return "\n".join(lines)

    for idx, pmid in enumerate(new_pmids, start=1):
        summary = summaries.get(pmid, {})
        title = clean_text(str(summary.get("title") or "Title unavailable"))
        journal = clean_text(str(summary.get("journal") or "Journal unavailable"))
        pub_date = clean_text(str(summary.get("pub_date") or "N/A"))
        authors_obj = summary.get("authors", [])
        authors = (
            ", ".join(authors_obj)
            if isinstance(authors_obj, list) and authors_obj
            else "N/A"
        )
        pubmed_link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"

        lines.append(f"### {idx}. {title}")
        lines.append(f"- Journal: {journal}")
        lines.append(f"- Publication date: {pub_date}")
        lines.append(f"- PMID: {pmid}")
        lines.append(f"- PubMed: {pubmed_link}")
        lines.append(f"- Authors: {authors}")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date().isoformat()

    known_pmids = load_known_pmids(KNOWN_PMIDS_PATH)
    all_pubmed_pmids = fetch_pubmed_pmids()
    new_pmids = [pmid for pmid in all_pubmed_pmids if pmid not in known_pmids]
    summaries = fetch_pubmed_summaries(new_pmids)
    downloads = fetch_cran_download_total(CRAN_PACKAGE, CRAN_START_DATE, today)

    report = build_markdown_report(
        generated_at=now,
        downloads=downloads,
        known_pmids=known_pmids,
        all_pubmed_pmids=all_pubmed_pmids,
        new_pmids=new_pmids,
        summaries=summaries,
    )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report + "\n", encoding="utf-8")

    print(f"Report written: {REPORT_PATH}")
    print(f"Downloads: {downloads}")
    print(f"New PMIDs: {len(new_pmids)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
