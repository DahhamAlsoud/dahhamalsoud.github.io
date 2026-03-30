# Website Decision Log

This file records the important decisions used to shape this website so future updates stay consistent.

## Scope

- Private source repo: authoring, source files, workflows.
- Public repo: deployed website output only.
- Last updated: March 30, 2026.

## Decision Map

| Date | Decision | Why | Current Rule |
|---|---|---|---|
| March 29, 2026 | Use two-repo model (private source + public Pages repo). | Keep full source code private while keeping the site public. | Continue developing in private repo only; publish rendered output to public repo. |
| March 29, 2026 | Add automated publish workflow from private repo to public repo. | Avoid manual copy/paste deployments and reduce publishing mistakes. | Use `.github/workflows/publish-to-public.yml` and secret `PUBLIC_REPO_PAT`. |
| March 29, 2026 | Public repo should contain only deployable site files. | Prevent source leakage and simplify public history. | No source `.qmd`/authoring assets in public repo unless needed by final site output. |
| March 29, 2026 | Copy rendered site to both public repo root and `docs/`. | GitHub Pages/Jekyll build compatibility issues were observed. | Keep dual-copy behavior in workflow unless Pages config is changed and verified stable. |
| March 29, 2026 | Remove stale/unused generated files from website output. | Reduce clutter and avoid exposing outdated pages. | Keep render scope to active pages (`index.qmd`, `publications.qmd`, `software.qmd`). |
| March 29, 2026 | Adopt Stanford-style visual direction across all pages. | Align identity and improve visual quality/consistency. | Preserve current palette/typography/card style unless intentionally redesigned. |
| March 29, 2026 | Add `IBD LitMonitor` in navbar and software listings. | It is a key project and should be prominent. | Keep in navbar and keep as first item on Software page. |
| March 30, 2026 | Standardize Publications and Software page styling. | Improve readability and consistency with homepage theme. | Maintain styled intro blocks and card/list presentation. |
| March 30, 2026 | Use Web of Science as the peer-review source of truth. | ORCID-synced entries can contain duplicates for this profile. | Do not publish ORCID-derived peer-review counts; cite WoS profile only. |
| March 30, 2026 | Replace profile photo with `profile-20251229.jpg` and remove old photos from publish paths. | Privacy and content control for public output. | Keep only intentional public images in `images-figures/` and `docs/images-figures/`. |

## Privacy and Publishing Policy

- Any image displayed on the public website is publicly accessible by design.
- Only include images in published folders if they are acceptable for public download.
- Before each major release, review published image files for accidental exposure.

## Operational Notes

- If GitHub Pages fails but private publish workflow succeeds, inspect public repo Pages settings and build source.
- If secret-related workflow failures occur, verify `PUBLIC_REPO_PAT` exists in private repo Actions secrets and has `Contents: Read and write`.
- If style/content drift appears, use this file as the baseline reference before making changes.
