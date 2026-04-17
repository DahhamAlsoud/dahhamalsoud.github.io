# Project Reference

## Project Identity
- Project: Personal academic website for Dahham Alsoud
- Private source repo: `DahhamAlsoud/dahhamalsoud-site-src`
- Public deploy repo: `DahhamAlsoud/dahhamalsoud.github.io`
- Local root: `C:\Users\dalsoud\OneDrive\Academic\dahhamalsoud.github.io`

## Architecture
- Authoring happens in private source files (`*.qmd`, styles, scripts, workflows).
- Quarto output is built into `docs/` (`_quarto.yml` sets `output-dir: docs`).
- Private workflow `publish-to-public.yml` mirrors rendered output from private `docs/` into the public repo root and `public/docs/`.
- Public repo is deployment output only. Source stays private.

## Main Content Files
- Home: `index.qmd`
- Publications: `publications.qmd`
- Software: `software.qmd`
- Theme/layout: `styles.css`, `_quarto.yml`
- Publication baseline PMIDs: `data/known_pmids.txt`

## Automation Workflows

### 1) Publish site to public repo
- File: `.github/workflows/publish-to-public.yml`
- Trigger: push to `main` and manual dispatch
- Required secret in private repo: `PUBLIC_REPO_PAT`
- PAT scope needed: repository contents read/write for `DahhamAlsoud/dahhamalsoud.github.io`
- Behavior:
  1. Checkout private source
  2. Best-effort Quarto render
  3. Clone public repo using PAT
  4. Replace public repo content with private `docs/`
  5. Copy again into `public/docs/` for Pages compatibility
  6. Commit and push only if changes exist

### 2) Weekly monitoring report (no PR, no content edits)
- File: `.github/workflows/weekly-content-refresh.yml`
- Trigger: Friday weekly schedule and manual dispatch
- Cron: `0 14 * * 5` (Fridays 14:00 UTC)
- Script: `scripts/weekly_content_update.py`
- Output: `reports/weekly-content-report.md` (workflow summary + artifact)
- Report includes:
  - Current `phdcocktail` total downloads from CRAN logs
  - PubMed results for Dahham Alsoud query
  - New PMIDs vs `data/known_pmids.txt`
  - Full metadata for new papers (title, journal, date, PMID, PubMed link, authors)

## Standard Operating Procedure

### Update website after weekly report
1. Run weekly workflow manually or wait for Friday run.
2. Open Actions run summary and artifact report.
3. If downloads changed, update:
   - `software.qmd`
   - `docs/software.html`
4. If new papers exist, add entries to:
   - `publications.qmd`
   - `docs/publications.html`
   - `data/known_pmids.txt`
5. Commit to `main` in private repo.
6. Verify publish workflow pushes updated site to public repo.

### Quick local checks
- Repo status: `git status -sb`
- Push current branch: `git push origin main`
- Run report locally: `python scripts/weekly_content_update.py`

## Troubleshooting
- Error `Missing secret: PUBLIC_REPO_PAT`:
  - Add secret in private repo: Settings > Secrets and variables > Actions.
- Pages/public deploy mismatch:
  - Confirm publish workflow passed in private repo.
  - Confirm public repo received a deploy commit.
- Weekly report workflow fails:
  - Check network calls to NCBI E-utilities and `cranlogs.r-pkg.org`.
  - Confirm `reports/weekly-content-report.md` was created.

## Continuity Notes
- Branch policy: work on `main` unless a deliberate feature branch is required.
- Keep source private, deploy output public.
- Keep this file and `DESIGN_DECISIONS.md` updated when workflows/policies change.
