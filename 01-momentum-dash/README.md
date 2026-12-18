# Momentum Dash replica (Chrome extension)

![New tab with clock, greeting, focus, to-do panel and quote](screenshots/newtab.png)

## Purpose

A Chrome extension that replaces the new tab page with a personal dashboard, modelled on
[Momentum](https://momentumdash.com/). It shows:

- a large clock (12 or 24 hour) and a greeting by time of day with your name
- a "main focus for today" that you can tick off or clear; it resets the next day
- a to-do list (add, tick, delete)
- a quote of the day from a bundled list
- a daily background photo, with a time-of-day colour gradient when the photo is off or offline
- optional current weather for a city you choose

Plain HTML, CSS and JavaScript. No build step, no backend, no API keys.

An independent learning project, not affiliated with or endorsed by Momentum.

## Data collection

All content is local except two optional, keyless public services:

| Data | Source | How |
| --- | --- | --- |
| Time, date, greeting | Your computer's clock | `Date` in JavaScript, no network |
| Quote of the day | `quotes.js` in this folder (25 quotes) | Index = days since 1970 modulo list length, so the quote changes once a day |
| Background photo | [Lorem Picsum](https://picsum.photos/) | Image request to `https://picsum.photos/seed/<YYYY-MM-DD>/1920/1080`; the date as seed gives the same photo all day. Can be turned off in Settings |
| Weather (optional) | [Open-Meteo](https://open-meteo.com/) | Only if you enter a city. 1) `geocoding-api.open-meteo.com/v1/search?name=<city>` turns the city into coordinates, 2) `api.open-meteo.com/v1/forecast?latitude=…&longitude=…&current=temperature_2m,weather_code` returns the current temperature and a weather code |

What leaves the browser: the date (in the photo URL) and, if you set one, the city name and
its coordinates. Requests are sent without cookies (weather) and without a referrer (all requests:
`<meta name="referrer" content="no-referrer">` plus `referrerPolicy` on the photo and weather requests). Your name, focus and to-dos
are never sent anywhere. No analytics, no tracking.

## Data persistence

- **What:** settings (`name`, `city`, `use24h`, `showPhoto`), today's focus (text, done flag, date),
  the to-do list, and the last weather result with its timestamp (plus the time of the last failed
  weather request, so the extension does not retry on every tab).
- **Where:** `chrome.storage.local`, inside your Chrome profile on this computer. When
  `newtab.html` is opened directly as a file (no extension APIs), the same data goes to the page's
  `localStorage` instead, so the page can be previewed without installing it.
- **Why local and not `chrome.storage.sync`:** the data is personal and only needed on this device.
  It stays on the computer, needs no account or server, and is not uploaded to Google's sync.
- **Caching:** weather is reused for 30 minutes so opening tabs does not call the API each time.
  After a failure it waits 5 minutes before trying again.
- **Deleting:** Settings → "Delete all my data", or remove the extension. Changing or clearing the
  city also deletes the cached weather for the old city.

## User interaction

1. Open a new tab. The first time, type your name and press Enter.
2. Type your main focus for today and press Enter. Tick the box when done, or × to clear it.
   It disappears automatically the next day.
3. Click **Todo** (bottom right) to open the list. Type and press Enter to add; tick to complete;
   × to delete. The button shows how many are still open.
4. Click **Settings** (bottom left) to change your name, set a city for weather (empty = off),
   switch to a 24-hour clock or turn the background photo off. Click **Save**.
5. Press **Esc** to close the panels.

## Setup

Requirements: Google Chrome (or another Chromium browser such as Edge or Brave). No
dependencies, no build step, no configuration file, no API keys.
Network access is only needed for the optional photo (`picsum.photos`) and weather
(`open-meteo.com`); everything else works offline.

1. Clone or download this repository.
2. Open `chrome://extensions` in Chrome.
3. Turn on **Developer mode** (top right).
4. Click **Load unpacked** and select the `01-momentum-dash` folder.
5. Open a new tab. Chrome may ask whether to keep the changed new tab page: choose **Keep it**.

To preview without installing, open `newtab.html` directly in the browser; data is then kept
in `localStorage`.

**Permissions:** only `storage` (to save your data). No `host_permissions`: the Picsum image is
loaded as a normal image, and Open-Meteo allows cross-origin requests from any origin (CORS),
so the extension does not need access to any website.

**Files:**

| File | Role |
| --- | --- |
| `manifest.json` | Manifest V3: new tab override, `storage` permission, icons |
| `newtab.html` | Page structure (no inline scripts, which MV3 forbids) |
| `newtab.js` | All behaviour: storage, clock, focus, to-dos, quote, photo, weather, settings |
| `quotes.js` | The bundled quote list |
| `styles.css` | Layout and look, including the time-of-day gradients |
| `icons/` | Extension icons (16, 48, 128 px) |

## Learning

<!-- TODO (student, in your own words): what you learned, one challenge you hit, and how you
approached it. Real challenges from building this, pick one or more:
1. Manifest V3 blocks inline <script> and onclick="..." attributes, so all JavaScript had to move
   to separate files and use addEventListener.
2. chrome.storage does not exist when newtab.html is opened as a plain file, so a small wrapper
   falls back to localStorage. This made previewing and screenshotting possible.
3. Weather needs two API calls (city -> coordinates -> forecast), and the results have to be
   checked before use; a 30-minute cache avoids calling the API on every new tab.
4. Showing user input safely: using textContent instead of innerHTML so a name like
   <img src=x onerror=...> is shown as text and never runs.
5. Making the focus reset at midnight: storing the date with the focus and comparing it with
   today, also while a tab stays open past midnight.
-->

## Limitations and assistance

**Limitations**

- Temperature is shown in °C only; there is no °F option.
- Weather picks the first geocoding match for the city name; ambiguous names (e.g. "Springfield")
  may show the wrong place.
- The background photo is random per day from Lorem Picsum; you cannot choose or skip a photo,
  and the credit links to Lorem Picsum rather than the individual photographer (Picsum serves
  photos from Unsplash under the Unsplash licence; the screenshot uses one of them).
- Quotes are a fixed list of 25; some are marked "attributed" because their origin is disputed.
- Data is not synced between computers (by design, see Data persistence).
- Not published on the Chrome Web Store; it must be loaded as an unpacked extension.
- Only tested in Google Chrome on macOS.

**Assistance**

- **AI tools:** Claude Code (Anthropic) was used to write most of the code (HTML, CSS, JavaScript),
  generate the icons, test the extension in headless Chrome and draft this README.
  <!-- TODO: adjust to describe your own part honestly -->
- **Tutorials / external code:** <!-- TODO: list any tutorials or docs you used (e.g. Chrome
  extension docs, Open-Meteo docs), or write "None". --> No external libraries or copied code.
  APIs used: Lorem Picsum and Open-Meteo (see Data collection).
