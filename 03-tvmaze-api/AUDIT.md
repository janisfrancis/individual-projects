# Audit: pre-publication check

Sanitized record of the audit run before publishing this project. It contains no secret values or private details.

- **Tool:** Claude Code (Claude Opus 5.5). Each run used a fresh assistant session with no knowledge of the build.
- **Prompt:** the course audit prompt, unchanged, run from this project's folder (`03-tvmaze-api/`)
- **Runs:** 2026-12-18: run 1, fixes, run 2 (re-check)

Before the audit, a separate security review of the code fixed several issues: unchecked `javascript:` links from
API data, missing `noreferrer`, unvalidated `localStorage`, no Content Security Policy, and cache file names built
from user input in the CLI (commits `b14c711`, `ecc1e15`).

## 1. What was checked

- Secrets, credentials, personal or sensitive data: tracked files, every commit touching this folder (pattern
  search for keys, tokens, passwords, JWTs, emails, local paths) and screenshot metadata
- Files that should be excluded: `.tvmaze_cache/`, `.venv/`, `__pycache__/`, `.DS_Store` (checked with `git check-ignore`)
- `.gitignore` coverage
- Dependencies, setup instructions and configuration examples
- README coverage: purpose, data collection, persistence, user interaction, setup, learning, limitations
- That the Content Security Policy hash matches the page's script

**Result on secrets:** none found. TVmaze needs no API key. Matches for "token" are internal counters
(`homeToken`) that discard stale responses, not credentials. Commits use a GitHub no-reply address.

## 2. Findings from the first run

| # | Finding | Location | Confirmed or possible | Action needed? | Why |
|---|---------|----------|-----------------------|----------------|-----|
| 1 | `AUDIT.md` is an empty template | `AUDIT.md` | Confirmed | Yes | This file |
| 2 | Learning section and three Limitations bullets are placeholders | `README.md` | Confirmed | Yes | Required sections; Learning must be in my own words |
| 3 | "Only aired episodes are listed" is true for the web page but not the CLI | `README.md` | Possible | Yes | Documentation must match behaviour |
| 4 | Screenshots contain copyrighted posters | `screenshots/*.png` | Possible | Yes (note) | Not covered by the repo's MIT licence |
| 5 | Script imports `urllib3` directly but only `requests` is listed | `requirements.txt` | Confirmed | Yes | Explicit dependencies |
| 6 | No automated tests | folder | Confirmed | No | Disclosed in Limitations; scope of a course project |
| 7 | Python 3.10+ not enforced | `tvmaze_episodes.py` | Possible | Yes | Clear error instead of a crash |
| 8 | Generic User-Agent | `tvmaze_episodes.py` | Possible | Yes | TVmaze asks API users to identify their app |
| 9 | Ignore rules, CSP hash, README coverage | various | Confirmed (fine) | No | Already correct |

## 3. Fixes made

| # | Fix | Commit |
|---|-----|--------|
| 3 | README distinguishes the web page (aired only) from the CLI (all episodes) | `a42775c` |
| 4 | README credits the poster images to their rights holders, outside the MIT licence | `a42775c` |
| 5 | `urllib3` added to `requirements.txt` and the README | `a42775c`, `6acf36b` |
| 7 | Clear message on Python older than 3.10 | `a42775c` |
| 8 | User-Agent names the project | `a42775c` |
| 1 | This audit record | this commit |
| 2 | Learning section, AI-assistance statement and references written | `ed558ac` |

The CLI was run again after the fixes in a clean virtual environment and worked.

## 4. Re-run result

Run 2 (fresh session, same prompt) confirmed:
- no secrets, credentials or excluded files in the tree or history;
- no `innerHTML`, `eval` or `document.write`, and the CSP hash matches the script;
- all run-1 fixes in place.

It flagged again the items that need my own writing (Learning, assistance) and this file. One new minor point
(the README listed only `requests`) was fixed in `6acf36b`.

## 5. Remaining limitations

- The audit is pattern-based; finding no issues does not prove the project is safe.
- The original separate repository and its history were not part of this audit; this repository copies the files
  without that history, and the README no longer links to it (run 3).
- Image rights for the posters in the screenshots were not verified.
- The page is now hosted on GitHub Pages, where `frame-ancestors` / `X-Frame-Options` cannot be set (a `<meta>` CSP cannot
  set them). Accepted risk: the page has no login, payments or sensitive actions; stated in the README limitations.
- The auditor did not run the code; the page and CLI were tested separately in headless Chrome and a terminal.

## 6. Final check after publishing (run 3)

After publishing, the page was also hosted on GitHub Pages. The same prompt was then run once more in a fresh session.

- **Result:** no secrets in files or history, no excluded files, the CSP hash matches, and there is no `innerHTML`/`eval`.
- **Confirmed issues fixed (`3e7bbb6`):**
  - The README linked to the original repository, whose old commits show a personal email address. The link was removed.
  - This record's note about hosting was out of date. It now states the accepted framing risk on GitHub Pages, also listed in the README.
  - The root README said the project only lists aired episodes (true for the web page, not the CLI). It now says both.
  - The root README's CLI quick start skipped installing `requirements.txt`. It now includes it.
  - The README now says the headless-Chrome test script is not included.
- **Not acted on:** automated tests and exact version pins (disclosed limitations, optional for this project).
