# Upload Instructions

## GitHub Code Repository

This artifact follows the same workspace convention as prior public code releases:
create a standalone GitHub repository under `ictu-se`, then push this directory
as the repository root. Do not upload the manuscript source, PDF, or IEEE
template files.

Recommended repository name:

```text
ictu-se/nl2vis-cross-benchmark-robustness
```

From this directory:

```powershell
gh auth login --hostname github.com --git-protocol https --web
gh repo create ictu-se/nl2vis-cross-benchmark-robustness --public --source=. --remote=origin --push
```

For double-blind or pre-review use, create the repository as private first:

```powershell
gh repo create ictu-se/nl2vis-cross-benchmark-robustness --private --source=. --remote=origin --push
```

If the empty repository already exists on GitHub:

```powershell
git remote add origin https://github.com/ictu-se/nl2vis-cross-benchmark-robustness.git
git branch -M main
git push -u origin main
```

After upload, verify the public artifact from a fresh clone:

```powershell
pip install -r requirements.txt
python scripts\verify_public_package.py
python scripts\reproduce_all.py --skip-inference
```
