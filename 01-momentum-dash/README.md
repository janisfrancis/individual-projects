# Momentum Dash replica (Chrome extension)

![Screenshot](screenshots/newtab.png)
<!-- TODO: add screenshots/newtab.png once the extension works -->

## Purpose

<!-- TODO: what you built and what it does, 2–3 sentences. Straight to the point. -->
A Chrome extension that replaces the new tab page with a personal dashboard: clock, greeting,
daily focus, a to-do list, a quote and a background image.

## Data collection

<!-- TODO: confirm once built. -->
- Clock and greeting: the computer's local time (no network).
- Quotes and backgrounds: bundled in the extension folder (no network, no API key).
- Weather (optional): [Open-Meteo](https://open-meteo.com/), a free API that needs no key.

## Data persistence

<!-- TODO: confirm once built. -->
- **What:** user name, daily focus, to-do items, settings.
- **Where:** `chrome.storage.local`, inside the user's own browser profile.
- **Why:** the data is personal and only needed on this device. No server or account means
  no credentials to manage and nothing personal leaves the browser.

## User interaction

<!-- TODO -->
Open a new tab. The dashboard appears instead of Chrome's default page. Type your name once,
set a focus for the day, add and tick off to-dos.

## Setup

No build step and no dependencies.

1. Download or clone this repository.
2. Open `chrome://extensions` in Chrome.
3. Turn on **Developer mode** (top right).
4. Click **Load unpacked** and select the `01-momentum-dash` folder.
5. Open a new tab.

Configuration: none. The extension asks only for the `storage` permission.

## Learning

<!-- TODO (in your own words): what you learned, one challenge you hit, and how you approached it. -->

## Limitations and assistance

<!-- TODO: incomplete features, known issues. -->
- **AI tools:** <!-- e.g. Claude Code was used to ... -->
- **Tutorials / external code:** <!-- list or "None" -->
