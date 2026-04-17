# Design Decisions

This file records durable project decisions with rationale and operational impact.

## 2026-03-29 - Use two-repo model (private source + public deploy)
- Decision: Keep website source in private repo and publish rendered output to a separate public repo.
- Rationale: Protect source code and drafting history while keeping the site publicly accessible.
- Impact: All authoring and automation changes must be made in `dahhamalsoud-site-src`; `dahhamalsoud.github.io` is deployment output only.

## 2026-03-29 - Deploy from private `docs/` to both public root and public `docs/`
- Decision: Copy rendered output to both locations during publish workflow.
- Rationale: Avoid GitHub Pages/Jekyll source ambiguity and prevent intermittent build failures.
- Impact: Publish workflow intentionally performs a dual copy; keep this behavior unless Pages config is simplified and verified.

## 2026-03-29 - Restrict rendered website scope to active pages
- Decision: Render and maintain only `index.qmd`, `publications.qmd`, and `software.qmd`.
- Rationale: Reduce stale outputs and accidental publication of obsolete files.
- Impact: New pages must be intentionally added to `_quarto.yml` render list.

## 2026-03-30 - Stanford-aligned visual direction
- Decision: Align page styling and component choices with Stanford tone and consistency.
- Rationale: Improve coherence, readability, and professional identity across pages.
- Impact: New UI/content blocks should preserve current typography, palette accents, and card/list consistency.

## 2026-03-30 - Surface `IBD LitMonitor` prominently
- Decision: Place `IBD LitMonitor` in navbar and as first software item.
- Rationale: It is a flagship tool and should be discoverable quickly.
- Impact: Keep this ordering unless a deliberate portfolio reprioritization is made.

## 2026-03-30 - Peer review counts source-of-truth is Web of Science
- Decision: Use Web of Science counts rather than ORCID-synced counts.
- Rationale: ORCID records were observed to include duplicates for this profile.
- Impact: Do not publish ORCID-derived peer-review totals without manual reconciliation.

## 2026-03-30 - Public image policy
- Decision: Treat all published images as publicly downloadable and publish only intentional assets.
- Rationale: Privacy control and reduction of accidental exposure.
- Impact: Keep personal/unused photos out of deployed folders unless explicitly approved.

## 2026-04-05 - Replace auto-PR updater with report-only weekly monitor
- Decision: Weekly automation now generates a markdown report and does not edit files or open PRs.
- Rationale: Simpler, more reliable operations and explicit human review before site changes.
- Impact:
  - Workflow: `.github/workflows/weekly-content-refresh.yml`
  - Script output: `reports/weekly-content-report.md`
  - Website changes from report are applied manually and then pushed to `main`.

## 2026-04-06 - PubMed baseline comparison uses canonical PMID list
- Decision: Detect new publications by comparing PubMed result PMIDs to `data/known_pmids.txt`.
- Rationale: Deterministic delta tracking and reproducible updates.
- Impact: Maintain the baseline file whenever publications are added to the site.

## 2026-04-17 - Continuity standardization
- Decision: Maintain `PROJECT_REFERENCE.md` and `DESIGN_DECISIONS.md` as required continuity artifacts.
- Rationale: Faster onboarding for future sessions and reduced operational drift.
- Impact: Update both files whenever deployment workflow, automation behavior, or content governance changes.
