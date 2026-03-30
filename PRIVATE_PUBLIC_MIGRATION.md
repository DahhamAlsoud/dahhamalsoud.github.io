# Private Source + Public Site Migration

This project currently points to the public repo `DahhamAlsoud/dahhamalsoud.github.io`.

Goal:
- Source code in a private repo.
- Rendered website in public `dahhamalsoud.github.io` only.

## 1) Create private source repository (GitHub UI)

Create a new **private** repository (example name: `dahhamalsoud-site-src`).
Do not initialize it with README or license.

## 2) Repoint this local folder to private repo

Run these commands from this project folder:

```powershell
git remote rename origin public-site
git remote add origin https://github.com/DahhamAlsoud/dahhamalsoud-site-src.git
git push -u origin main
```

After this:
- `origin` = private source repo
- `public-site` = public website repo

## 3) Create token and secret for deployment

Create a Fine-grained Personal Access Token with:
- Repository access: `DahhamAlsoud/dahhamalsoud.github.io`
- Permissions: `Contents: Read and write`

Add it in the private source repo secrets as:
- Name: `PUBLIC_REPO_PAT`
- Value: the token

## 4) Enable GitHub Pages in public repo

In `DahhamAlsoud/dahhamalsoud.github.io` settings:
- Pages -> Build and deployment -> Source: `Deploy from a branch`
- Branch: `main` and folder `/ (root)`

## 5) One-time cleanup of public repo to remove source files

Only do this after private repo is ready and the workflow exists.
This rewrites the public repo history to output-only files.

```powershell
quarto render
$TempDir = Join-Path $env:TEMP ("public-site-clean-" + [guid]::NewGuid().ToString())
git clone https://github.com/DahhamAlsoud/dahhamalsoud.github.io.git $TempDir
Set-Location $TempDir
git checkout --orphan clean-main
Get-ChildItem -Force | Where-Object { $_.Name -ne '.git' } | Remove-Item -Recurse -Force
Copy-Item -Path "C:\Users\dalsoud\OneDrive\Academic\dahhamalsoud.github.io\docs\*" -Destination . -Recurse -Force
New-Item -ItemType File -Path .nojekyll -Force | Out-Null
git add -A
git commit -m "Reset to published site only"
git branch -M main
git push --force origin main
```

## 6) Ongoing workflow

- Edit source only in private repo.
- Push to private `main`.
- Action `Publish Quarto Site To Public Repo` updates public repo automatically.
