# Momentum Dash replica (Chrome extension)

![New tab with clock, greeting, focus, to-do panel and quote](screenshots/newtab.png)

## Purpose

A Chrome extension that replaces the new tab page with a personal dashboard, modelled on
[Momentum](https://momentumdash.com/). It shows a clock and a greeting with your name, a "main focus for today"
(resets the next day), a to-do list, a quote of the day, a daily background photo and, if you want, the weather
for a city you choose. Plain HTML, CSS and JavaScript: no build step, no backend, no API keys.

An independent learning project, not affiliated with or endorsed by Momentum.

## Data collection

| Data | Source |
| --- | --- |
| Time, date, greeting | Your computer's clock (no network) |
| Quote of the day | `quotes.js` in this folder (25 quotes, one per day) |
| Background photo | [Lorem Picsum](https://picsum.photos/), a free image service; the date is used as the seed, so the photo stays the same all day. Can be turned off in Settings |
| Weather (optional) | [Open-Meteo](https://open-meteo.com/), a free weather API. Only used if you enter a city: first the city is turned into coordinates, then the current temperature is requested |

Only the date (photo) and, if you set one, the city (weather) leave the browser. Your name, focus and to-dos are never sent anywhere.

## Data persistence

- **What:** your settings (name, city, 12/24 h, photo on/off), today's focus, the to-do list and the last weather result.
- **Where:** `chrome.storage.local`, inside your Chrome profile on your computer. If `newtab.html` is opened as a plain
  file, the browser's `localStorage` is used instead, so the page can be previewed without installing.
- **Why:** the data is personal and only needed on one device, so no account or server is needed.
- **Deleting:** Settings → "Delete all my data", or remove the extension.
- The online preview keeps its data in the browser's `localStorage` for the whole `janisfrancis.github.io` site, so don't
  type anything private there. Use the installed extension for that.

## User interaction

1. Open a new tab and type your name the first time.
2. Type your main focus for today and press Enter. Tick it when done or click × to clear it.
3. **Todo** (bottom right) opens the list: type and press Enter to add, tick to complete, × to delete.
4. **Settings** (bottom left): change your name, set a city for the weather, switch to a 24-hour clock or turn the photo off.
5. **Esc** closes the panels.

## Setup

Needs Google Chrome (or Edge/Brave). No dependencies, no configuration, no API keys.

1. Clone or download this repository.
2. Open `chrome://extensions` and turn on **Developer mode**.
3. Click **Load unpacked** and select the `01-momentum-dash` folder.
4. Open a new tab (if Chrome asks, choose **Keep it**).

To look without installing, open `newtab.html` in a browser or use the
[online preview](https://janisfrancis.github.io/individual-projects/01-momentum-dash/newtab.html).

Files: `manifest.json` (extension settings), `newtab.html` (page), `newtab.js` (all behaviour),
`quotes.js` (quote list), `styles.css` (look), `icons/`.

## Learning

I thought Momentum would be simple, but it does a lot. My first decision was what to leave out: I kept the parts that
make it feel like Momentum (clock, focus, to-dos, quote, photo, weather) and dropped anything that needs a server or an
account. Everything is saved on your own computer.

The hardest part was that Chrome would not run my first version. Extensions have stricter safety rules than normal web
pages, and my code written directly inside the HTML was blocked. I had to move it into separate files. That also made me
think about text that people type: I show it as plain text only, and when I typed a bit of code as my name it appeared as
ordinary words instead of running.

The audit also taught me something. My README said no referrer was sent with the photo request, but the code did not
actually make sure of it. A README is a promise about the code, so I now check what I write against what the code does.

## Limitations and assistance

**Limitations**

- Temperature is only in °C.
- Weather uses the first city that matches the name, so names like "Springfield" may show the wrong place.
- The photo is random per day: you can't choose or skip one.
- 25 fixed quotes. Data is not synced between computers (on purpose).
- Not on the Chrome Web Store, so it has to be loaded as an unpacked extension. Only tested in Chrome on macOS.
- No automated tests in the repository: I tested it in Chrome with a script during development that is not included.

**Assistance**

- **AI:** I used Claude Code (Anthropic). I decided what to build, what to leave out and where data is stored, and I
  reviewed the audit findings and chose which to fix. Claude Code wrote most of the code, made the icons, tested the
  extension, ran the audits and drafted this README.
- **External code:** none, no libraries. Services used: Lorem Picsum and Open-Meteo. I followed the Chrome for Developers
  guides on [Manifest V3](https://developer.chrome.com/docs/extensions/develop/migrate/what-is-mv3) and
  [overriding the new tab page](https://developer.chrome.com/docs/extensions/develop/ui/override-chrome-pages).
