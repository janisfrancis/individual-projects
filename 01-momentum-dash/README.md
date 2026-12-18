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
- **Online preview:** the GitHub Pages preview keeps its data in `localStorage` of `janisfrancis.github.io`, which other
  pages on that site could read. For anything private, use the installed extension.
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

To preview without installing, open `newtab.html` directly in the browser, or use the online preview at
https://janisfrancis.github.io/individual-projects/01-momentum-dash/newtab.html. Data is then kept in that browser's `localStorage`.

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

**From the example to my version.** Momentum looks simple, but it does a lot: photos, weather, quotes, focus,
to-dos, sync and accounts. My first decision was scope: keep the features that define the experience (clock,
greeting, daily focus, to-dos, quote, photo, weather) and drop what needs a server or an account. Everything is
local, and the only outside services are ones that need no API key. Keys hidden in a browser extension are not
secret: anyone can open the extension's files and read them.

**Main challenge: Manifest V3 rules and safe rendering.** The extension page blocked my first instinct, inline
`<script>` and `onclick` attributes. I learned this is Chrome's Content Security Policy for extensions, so all code
moved into separate files using `addEventListener`. In the same way, I learned to treat everything typed by the user,
or returned by an API, as untrusted. It is written with `textContent`, never `innerHTML`. Typing
`<img src=x onerror=alert(1)>` as the name showed it as plain text, which proved the point.

**Other things I had to work out**
- `chrome.storage` does not exist when `newtab.html` is opened as a normal file, so a small storage wrapper falls
  back to `localStorage`. This made previewing and screenshots possible.
- The "focus for today" has to reset at midnight, even while a tab stays open, so it is stored together with its date.
- Weather needs two calls (city → coordinates → forecast). A 30-minute cache stops every new tab from calling the API.
- Testing an extension automatically was harder than testing a web page: this Chrome version ignored the usual
  command-line flag for loading extensions, so the test loads it through Chrome's DevTools protocol instead (that test script was used during development and is
  not included in the repository).
- The audit found that my README promised "no referrer is sent" while the photo request did not enforce it. Lesson:
  documentation is a claim about the code, and claims have to be checked like code.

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

- **AI tools:** I used Claude Code (Anthropic) as a coding assistant. I decided the scope, features, storage approach
  and privacy rules, and reviewed the audit findings and which to act on. Claude Code wrote most of the code (HTML,
  CSS, JavaScript), generated the icons, tested the extension in headless Chrome, ran the audits and drafted this README.
- **External code:** none. No libraries, frameworks or copied code; the APIs used are Lorem Picsum and Open-Meteo.
- **Documentation and best practices the implementation follows** (also good further reading):
  - Chrome for Developers: [What is Manifest V3](https://developer.chrome.com/docs/extensions/develop/migrate/what-is-mv3),
    [Override Chrome pages](https://developer.chrome.com/docs/extensions/develop/ui/override-chrome-pages),
    [chrome.storage](https://developer.chrome.com/docs/extensions/reference/api/storage),
    [Extension Content Security Policy](https://developer.chrome.com/docs/extensions/reference/manifest/content-security-policy),
    [Stay secure](https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure)
  - [Open-Meteo forecast API](https://open-meteo.com/en/docs) and [geocoding API](https://open-meteo.com/en/docs/geocoding-api); [Lorem Picsum](https://picsum.photos/)
  - [OWASP XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
  - MDN: [textContent](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent),
    [Referrer-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy),
    [rel="noopener"](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/noopener)
