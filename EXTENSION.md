# Shiplist browser extension

A button for your toolbar. Open it on any page and it looks at that page and tells you what is wrong with it, in two views: **Problems**, a short list with a fix prompt for each one, and **Scorecard**, every row it could judge.

It is the page side of shiplist, the same rows and the same wording as `shiplist.py`, run inside the tab you are looking at. It does not replace the desktop tool: some rows need things a browser extension is not allowed to do, and it says so rather than guess.

## Install it

Get it from the [Chrome Web Store](https://chromewebstore.google.com/detail/shiplist/phafflnjcjjhnnhfalpaaikhokfhjjkb) and choose **Add to Chrome**. It works in Chrome, and in Edge and Brave, which can install from the same store. Then open your own site, click the shiplist button, and read the answer.

**Or load it from the repository,** if you want to read or change the code first:

1. Download or clone [shiplist](https://github.com/rahujeyarose/shiplist).
2. Open `chrome://extensions` and switch on **Developer mode**.
3. Choose **Load unpacked** and pick the `extension` folder.

To open it without the mouse, press Alt+Shift+S. You can change the keys at `chrome://extensions/shortcuts`. The round arrow at the top right is **Run again**: fix something, reload your page, and press it to read the page afresh without closing the popup. On the Problems tab, **Copy all fix prompts** puts every problem in one prompt, worst first. The top of the Scorecard shows a bar of green, orange and red rows, which is a count and never a launch score. Run it again after a fix and the Problems tab says what changed, such as "1 fixed, 1 new, 2 still open"; it remembers only while the popup is open and stores nothing. Each finding names the element it means, using its id, a visible word, its placeholder or its field name. Each fix prompt carries a one-line way to fix the row and how to check it again. On the Scorecard, **Copy scorecard** puts the whole scorecard on your clipboard as text for a pull request or a ticket, and **Share** opens your system share sheet with a short message (or copies it when there is none); both act only when you press them. The GitHub icon at the top right opens the project, and **Rate Shiplist** at the bottom opens the Chrome Web Store reviews page.

A page opened from your disk (`file://`) is only readable if you also switch on **Allow access to file URLs** for the extension.

## What it judges

These rows are decided from the page as it is now, so nothing has to be clicked, resized or reloaded.

| # | Row | What it looks for |
|---|---|---|
| U5 | Images have alt text | Every visible image has alt text |
| U7 | Page basics | Language, title and main heading are set |
| U8 | Zoom is allowed | Nothing stops people zooming |
| U13 | In-page links work | Every link to a part of the page has somewhere to go |
| R2 | Text is not cut off | No text is clipped by its box, at the width of the tab |
| R3 | Text is a readable size | Nothing is smaller than 12px |
| R4 | Controls do not overlap | No button or link sits on top of another |
| W1 | Form fields have labels (1.3.1) | Every form field has a label |
| W2 | Identity fields say what they are for (1.3.5) | Email, phone and password fields carry autocomplete |
| W3 | There is a way to skip repeated blocks (2.4.1) | A main landmark or a skip link is there |
| W4 | Link text says where it goes (2.4.4) | No link says only click here or more |
| W5 | Headings do not skip levels (1.3.1) | Heading levels go down one at a time |
| W7 | Targets are 24px or have space around them (2.5.8) | Small targets have 24px of clear space |
| W8 | Visible text is part of the accessible name (2.5.3) | Every aria-label contains the words shown |
| W11 | Moving and autoplay media can be stopped (2.2.2) | Autoplaying media has controls |
| W12 | Video has captions (1.2.2) | Every video has captions |
| W13 | ARIA references point at something real (4.1.2) | ARIA references point at real ids |
| L1 | Page language is declared and matches its text | lang is a valid code and fits the text |
| L2 | Text is UTF-8 and nothing is garbled | The page is UTF-8 and nothing is garbled |
| M10 | Web app manifest makes it installable | Name, start_url, display and 192 and 512 icons |
| M12 | Phone meta tags are set | Viewport, theme-color and apple-touch-icon |
| M13 | Phone controls follow Material and Human Interface sizes | Targets of 44px and inputs of 16px, at the width of the tab |
| S1 | Title and description say what the page is | The title is your own, not a starter one, and there is a meta description |
| S2 | A shared link shows a preview | `og:title`, `og:description` and `og:image` are set (the image is not loaded here) |
| S3 | Search engines are not told to stay away | No robots meta tag says `noindex` (headers and `robots.txt` are not read here) |
| S4 | The canonical address is this site | A canonical link, if set, points to the host of the page |

The S rows are about link previews and search. They are never Red, and an app behind a sign-in does not need to be found by search.

The rows that look at layout (R and M13) use the width of the tab as it is, so open the page at the size you care about. The score is never the 25-point score of the desktop tool. It is a count: how many of the rows judged on this page are green.

## What it cannot judge here

Each of these needs something an extension may not do without a warning bar and wide permissions, such as pressing keys, resizing the window or switching dark mode. They are listed on the scorecard as needing the desktop tool and are never counted as a pass.

| # | Row | Why not here |
|---|---|---|
| U1 | No outline left behind | it clicks things and presses Escape |
| U2 | Keyboard focus is visible | it presses Tab through the page |
| U3 | Keyboard reaches everything | it presses Tab through the page |
| U4 | Controls have names | it reads the browser's accessibility tree through the debugger |
| U6 | Text is readable | it checks contrast on every view in light and dark |
| U9 | Fits a phone | it resizes the window to a phone |
| U10 | Tap targets are big enough | it resizes the window to a phone |
| U11 | Reduced motion is respected | it asks the browser for reduced motion |
| U12 | Loads without errors | it listens to the page while it loads |
| R1 | Fits every width | it resizes the window to five widths |
| R5 | Reflows at 200% and 400% zoom | it zooms to 200% and 400% |
| P1 | Dark mode follows the system | it switches the page between light and dark |
| P2 | Text reads in light and dark | it switches the page between light and dark |
| P3 | Icons survive dark mode | it switches the page between light and dark |
| P4 | Native controls follow the scheme | it switches the page between light and dark |
| W6 | Focus is not hidden behind other content (2.4.11) | it presses Tab through the page |
| W9 | Sign-in allows paste and password managers (3.3.8) | it sends the page a paste event |
| W10 | Text spacing does not break the page (1.4.12) | it changes the page's text spacing |
| L3 | Other languages are offered and linked | it compares against the languages you ask for |
| L4 | Each language page declares its language and direction | it opens the other language pages |
| L5 | Layout survives right-to-left | it mirrors the page right to left |
| L6 | Layout mirrors in right-to-left | it mirrors the page right to left |
| L7 | Free-text fields accept either direction | it mirrors the page right to left |
| L8 | Longer translations fit | it makes the text longer |
| M11 | Service worker keeps it working offline | it turns the network off and reloads |

Rows that need a person (for example W14, L9 and M14 to M16) are listed as such. Rows M1 to M9 read an app's source code, so they need the project folder. To cover everything, run `python3 shiplist.py ui ADDRESS --wcag --lang en --mobile` from the repository. The scorecard shows the command for the page you were on.

## What it can see, send and keep

Permissions: activeTab and scripting.

- It runs only when you open it, on the tab you opened it on. It has no access to your other tabs and no access to a site before you click.
- Nothing is sent anywhere. The extension has no server and makes no request of its own. To read a web app manifest and its icons (row M10) the page-side code asks the same site for those two files, as the page itself would.
- Nothing is stored. The answer lives in the popup until you close it.
- It never changes the page. The probes only read, and anything they add is removed before they finish. Rows that would need to send the page an event or change its styles are left to the desktop tool for that reason.
- What the page says (an image name, a link label) is shown as plain text. It is never run or drawn as markup.

The same promises are written out in [PRIVACY.md](PRIVACY.md), and the terms of use are in [TERMS.md](TERMS.md). The popup links to both, and to the repository, on GitHub.

## If you work on it

The page probes are the ones in `shiplist.py`, so the two cannot drift apart. After you change a probe or a row table, regenerate the extension's copy:

```bash
python3 shiplist.py extension --out extension
```

A test fails if the committed `extension/probes.js` is out of date, and another runs the same probe data through Python and through `extension/page.js` and fails if the rows differ.

[Back to shiplist](README.md)
