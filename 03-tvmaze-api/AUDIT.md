# Audit: pre-publication check

Sanitized record of the audit run before publishing this project. It contains no secret values or private details.

- **Tool:** Claude Code (Claude Opus 5.5). Each run used a fresh assistant session with no knowledge of the build.
- **Prompt:** the course audit prompt, unchanged, run from this project's folder (`03-tvmaze-api/`)
- **Runs:** 2026-12-18: run 1, fixes, run 2 (re-check)

Before the audit, a separate security review of the code fixed several issues: unchecked `javascript:` links from
API data, missing `noreferrer`, unvalidated `localStorage`, no Content Security Policy, and cache file names built
from user input in the CLI (commits `31cab34`, `2b420d0`).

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
| 3 | README distinguishes the web page (aired only) from the CLI (all episodes) | `2bce8d3` |
| 4 | README credits the poster images to their rights holders, outside the MIT licence | `2bce8d3` |
| 5 | `urllib3` added to `requirements.txt` and the README | `2bce8d3`, `4d42f26` |
| 7 | Clear message on Python older than 3.10 | `2bce8d3` |
| 8 | User-Agent names the project | `2bce8d3` |
| 1 | This audit record | this commit |
| 2 | Learning and assistance written by me | <!-- TODO: commit hash after writing them --> |

The CLI was run again after the fixes in a clean virtual environment and worked.

## 4. Re-run result

Run 2 (fresh session, same prompt) confirmed:
- no secrets, credentials or excluded files in the tree or history;
- no `innerHTML`, `eval` or `document.write`, and the CSP hash matches the script;
- all run-1 fixes in place.

It flagged again the items that need my own writing (Learning, assistance) and this file. One new minor point
(the README listed only `requests`) was fixed in `4d42f26`.

## 5. Remaining limitations

- The audit is pattern-based; finding no issues does not prove the project is safe.
- The original repository (`janisfrancis/TVMaze-Episode-Finder`) and its history were not part of this audit;
  this repository copies the files without that history.
- Image rights for the posters in the screenshots were not verified.
- The CSP is set with a `<meta>` tag, which cannot set `frame-ancestors`; this would matter only if the page were hosted.
- The auditor did not run the code; the page and CLI were tested separately in headless Chrome and a terminal.
