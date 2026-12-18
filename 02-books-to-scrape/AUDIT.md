# Audit: pre-publication check

Sanitized record of the audit run before publishing this project. It contains no secret values or private details.

- **Tool:** Claude Code (Claude Opus 5.5). Each run used a fresh assistant session with no knowledge of the build.
- **Prompt:** the course audit prompt, unchanged, run from this project's folder (`02-books-to-scrape/`)
- **Runs:** 2026-12-18: run 1, fixes, run 2 (re-check), fixes, dependency scan

This is the only project that uses credentials (Supabase), so the audit focused on keeping keys out of Git and
limiting what each key can do. Before the audit, a code review had already found one real issue: the app loaded the
whole `.env`, including the secret key, into its environment. It now reads only the URL and the publishable key
(commit `4183cff`).

## 1. What was checked

- Secrets: tracked files and every commit touching this folder, searched for Supabase key formats (`sb_secret_`,
  `sb_publishable_`), JWTs, `service_role`, project URLs, passwords and private keys. Values were never printed;
  for the local `.env` only the variable names were read.
- That `.env`, `.venv/` and `supabase/.temp/` (Supabase CLI link to the project) are ignored and were never committed
- Personal data: commit author emails, local paths, screenshot content and metadata
- `.gitignore` coverage
- Dependencies, setup instructions and the configuration example (`.env.example`)
- README coverage: purpose, data collection, persistence, user interaction, setup, learning, limitations
- Access control in `supabase/schema.sql` and which key each script uses

**Result on secrets:** none found in files or history. The only `sb_` strings ever committed are the placeholders
in `.env.example`. The real keys exist only in the local, ignored `.env` (owner-only file permissions).

## 2. Findings from the first run

| # | Finding | Location | Confirmed or possible | Action needed? | Why |
|---|---------|----------|-----------------------|----------------|-----|
| 1 | Learning section is a placeholder | `README.md` | Confirmed | Yes | Required section; must be in my own words |
| 2 | AI-tools and tutorials lines are placeholders | `README.md` | Confirmed | Yes | Honest disclosure is required |
| 3 | `AUDIT.md` is an empty template | `AUDIT.md` | Confirmed | Yes | This file |
| 4 | Clone command uses a `<repository-url>` placeholder | `README.md` Setup | Confirmed | Yes | Reproducibility: must be copy-paste runnable |
| 5 | Repository private and commits unpushed | repository | Confirmed (status) | Process | Publish only after all audits |
| 6 | Version ranges but no record of exact tested versions | `requirements.txt` | Possible | Yes | Reproducibility |
| 7 | README says Python 3.10+, only 3.13 tested | `README.md` | Possible | Yes | State what was tested |
| 8 | No automated tests | `scraper/` | Possible | Yes | Back up the parsing claims |
| 9 | Save errors printed the full exception message | `scraper/scrape.py` | Possible | Yes | Could include response details in shared output |
| 10 | Provenance of titles and cover images not stated | `README.md` | Possible | Yes | Clarity on third-party content |
| 11 | Empty `data/` folder added and removed in history | history | Confirmed (minor) | No | Harmless |

## 3. Fixes made

| # | Fix | Commit |
|---|-----|--------|
| 4 | Real clone URL | `ef034cd` |
| 6 | `requirements-lock.txt` with the exact tested versions | `ef034cd` |
| 7 | README states it was tested with Python 3.13 | `ef034cd` |
| 8 | `tests/test_parse.py` (4 pytest tests for parsing a listing) and `requirements-dev.txt` | `ef034cd` |
| 9 | Save errors show only the error type and code, plus a hint | `ef034cd` |
| 10 | README says titles and covers come from the books.toscrape.com sandbox | `ef034cd` |
| 3 | This audit record | this commit |
| 1, 2 | Learning section, AI-assistance statement and sources written | `ed558ac` |

## 4. Re-run result

Run 2 (fresh session, same prompt) confirmed no secrets in files or history, all ignore rules working, the app
using only the URL and publishable key, and all run-1 fixes in place. It raised small new points, handled in `f754b81`:

- `requirements-dev.txt` did not include the app requirements → now starts with `-r requirements.txt`
- lock file made on Python 3.13 only → marked as such in the README and the file header
- common Python build outputs (`.coverage`, `htmlcov/`, `*.egg-info/`, `build/`, `dist/`) added to `.gitignore`

Run 2 noted that dependencies had not been scanned for vulnerabilities, so `pip-audit` was run on the lock file.
It found one known vulnerability in `pytest` 8.4.2 (PYSEC-2026-1845, a development-only tool). `pytest` was raised to
9.0.3 or newer; a second `pip-audit` reported no known vulnerabilities. Tests (4 passed) and the app were re-checked afterwards.

Live database check (outside the audit prompt): with the publishable key, reading works and insert, update and
delete are all refused (PostgreSQL error 42501). Re-running the scraper keeps exactly 1,000 rows (no duplicates).

After the audits, a demo snapshot (`data/books_snapshot.csv`) was added so the app can be tried without a Supabase
account. It contains only the public practice-site data (titles, prices, ratings, categories, links) and was checked
for secrets before committing.

## 5. Remaining limitations

- The audit is pattern-based; finding no issues does not prove the project is safe.
- Whether a key was ever exposed outside Git (for example shell history) cannot be proven; the keys can be rotated
  in the Supabase dashboard at any time.
- Lower Python versions (3.10–3.12) were not tested.
- The app's `AppTest` checks were run during development but are not stored in the repository.

## 6. Final check after publishing (run 3)

After publishing, a demo snapshot, a fallback to it when Supabase is unreachable, and the Streamlit Community Cloud
deployment were added. The same prompt was then run once more in a fresh session.

- **Result:** no confirmed issues. No secrets in the files or in any of the 21 commits touching this folder. The only
  `sb_` strings are the `.env.example` placeholders. `.env`, `.venv/` and `supabase/.temp/` were never committed. The
  snapshot holds only public practice-site data.
- **Acted on (`28a9a11`):** the public roles now get `revoke all` followed by `grant select`, so they hold only
  `SELECT` (applied to the live database and verified: reading works, insert is refused with 42501). The README adds a
  note that the sandbox content belongs to its owners.
- **Already handled:** the online app runs in demo mode with **no secrets configured** in Streamlit Cloud. The cloud
  build resolved `app/requirements.txt`, and the live app was opened as an anonymous visitor (1,000 books, no errors).
- **Reviewed, no action taken:** the audit suggested rotating the Supabase secret key as extra insurance. I decided it
  is not required: the key exists only in the local, ignored `.env`, was never committed, and is not configured in the
  online app. It can be rotated at any time in the Supabase dashboard.
