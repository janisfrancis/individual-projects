# Audit: pre-publication check

Sanitized record of the audit run before publishing this project. It contains no secret values or private details.

- **Tool:** Claude Code (Claude Opus 5.5). Each run used a fresh assistant session with no knowledge of the build.
- **Prompt:** the course audit prompt, unchanged, run from this project's folder (`01-momentum-dash/`)
- **Runs:** 2026-12-18: run 1, fixes, run 2 (re-check)

## 1. What was checked

- Secrets, credentials, personal or sensitive data: every tracked file, every commit touching this folder
  (pattern search for keys, tokens, passwords, emails, local paths), and image metadata of the PNGs
- Files that should be excluded (local config, caches, dependency folders, generated files) and `git status --ignored`
- `.gitignore` coverage, including Chrome's packing output (`*.crx`, and `*.pem`, the extension's private signing key)
- Dependencies, setup instructions and configuration examples
- README coverage: purpose, data collection, persistence, user interaction, setup, learning, limitations

**Result on secrets:** none found in files or history. The project needs no keys: it uses only the `storage`
permission, and the photo (Lorem Picsum) and weather (Open-Meteo) services are keyless. Commits use a GitHub
no-reply address.

## 2. Findings from the first run

| # | Finding | Location | Confirmed or possible | Action needed? | Why |
|---|---------|----------|-----------------------|----------------|-----|
| 1 | Learning section is still a placeholder | `README.md` | Confirmed | Yes | Required README section; must be in my own words |
| 2 | AI-tools and tutorials lines are placeholders | `README.md` | Confirmed | Yes | Honest disclosure is required |
| 3 | `AUDIT.md` is an empty template | `AUDIT.md` | Confirmed | Yes | This file |
| 4 | README claimed requests are sent "without cookies or referrer", but the photo request had no referrer policy | `README.md`, `newtab.js`, `newtab.html` | Confirmed | Yes | Documentation must match the code; privacy claim |
| 5 | Screenshot shows a first name and a city | `screenshots/newtab.png` | Possible | Decision | Personal data in a public repo, low sensitivity |
| 6 | Unpushed commits will become public; other folders had uncommitted changes | repository | Possible | Process | Stage only intended files; review before pushing |
| 7 | `quotes.js` header says all quotes are well sourced, but two are marked "(attributed)" | `quotes.js` | Confirmed | Yes | Inaccurate comment |
| 8 | No "not affiliated with Momentum" note | `README.md` | Possible | Yes | Uses a third-party product name |
| 9 | Clearing the city left cached weather (with the old city name) in storage | `newtab.js` | Possible | Yes | Data minimisation |
| 10 | Photo credit names Lorem Picsum, not the photographer | `README.md` | Possible | Note only | Picsum serves Unsplash-licensed photos; no credit required |
| 11 | No folder `.gitignore` | repository root | Confirmed (minor) | No | Root `.gitignore` already covers `.pem`, `.crx`, `.zip`, `.DS_Store`, editors |
| 12 | No dependencies or config needed | `README.md` | Confirmed | No | Nothing to install, no keys |

## 3. Fixes made

| # | Fix | Commit |
|---|-----|--------|
| 4 | `<meta name="referrer" content="no-referrer">` for the page and `referrerPolicy` on the photo request; README states exactly what is sent | `f7e79f7` |
| 7 | Corrected the `quotes.js` header | `f7e79f7` |
| 8 | Added "independent learning project, not affiliated with or endorsed by Momentum" | `f7e79f7` |
| 9 | Changing or clearing the city now deletes the cached weather | `f7e79f7` |
| 10 | README notes the photo source and licence | `f7e79f7` |
| 3 | This audit record | this commit |
| 1, 2 | Learning section, AI-assistance statement and references written | `ed558ac` |
| 5 | Screenshot retaken with a placeholder name and city; the original image was replaced in the not-yet-pushed history, so it was never published | this commit |

After the fixes the extension was loaded again in Chrome and exercised end to end (name, focus, to-dos,
settings, photo, weather, persistence after restart) with no page errors.

## 4. Re-run result

Run 2 (fresh session, same prompt) confirmed:
- no secrets or credentials in files or history;
- only the `storage` permission, no host permissions, no inline scripts, user and API data written with `textContent`;
- all run-1 fixes in place.

It flagged again only the items that need my own writing (Learning, assistance lines) and this file, plus the
screenshot decision (resolved: retaken with a placeholder name). It recommended stating which features need network access, which was added in `3ec49e7`.

## 5. Remaining limitations

- The audit is pattern-based; finding no issues does not prove the project is safe.
- The licence of the specific screenshot photo and the privacy practices of Lorem Picsum and Open-Meteo were not verified.
- The auditor did not run the extension; runtime behaviour was tested separately in headless Chrome on macOS only.

## 6. Final check after publishing (run 3)

After the repository was made public and a GitHub Pages preview was added, the same prompt was run once more in a
fresh session against the published state.

- **Result:** no confirmed issues. No secrets or excluded files; all 12 commits use the no-reply address; the
  screenshot shows only a placeholder name, and no earlier version of it exists in the published history.
- **Possible concerns acted on (`e9fb781`):** "not affiliated with Momentum" added to `manifest.json`; a successful
  weather request now clears the stored error; README notes that the online preview's `localStorage` is shared with other
  pages on `janisfrancis.github.io`; the Learning text says the headless-Chrome test script is not included; one more
  quote marked "(attributed)".
- **Not acted on:** a folder-level `.gitignore` (the root one covers everything) and verifying the licence of the
  specific Unsplash photo in the screenshot.
- The extension was loaded and tested again in Chrome after the changes: no page errors.
