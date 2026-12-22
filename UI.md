# UI, UX and accessibility check

An optional check of how your app feels to use. It sits beside the 25 touch-points and does not change your score.

## Run the automatic part

It opens your site in Chrome, clicks, presses keys and looks, on a desktop and a phone size, in light and dark. You need Python 3.9 or later and Google Chrome (or Chromium or Edge), on macOS or Linux. Nothing else is installed.

```bash
git clone https://github.com/rahujeyarose/shiplist
```

```bash
python3 shiplist/shiplist.py ui https://your-site.example
```

It works on a local address too, such as `http://localhost:3000`. It uses a fresh browser profile, so it sees what a signed-out visitor sees, and it blocks POST and other write requests. It cannot block WebSocket messages, so run it only on sites you own or may test.

| # | Check | Passes when |
|---|---|---|
| U1 | No outline left behind | A mouse user is not left with a focus outline after clicking, or after closing with Escape |
| U2 | Keyboard focus is visible | Every Tab stop looks different from before |
| U3 | Keyboard reaches everything | Nothing works by mouse only, and Tab never gets stuck |
| U4 | Controls have names | Every button, link and field has a name a screen reader can say |
| U5 | Images have alt text | Every visible image has alt text, empty if it is decoration |
| U6 | Text is readable | Contrast is at least 4.5 to 1, or 3 to 1 for large text, in light and dark |
| U7 | Page basics | The language, title and main heading are set |
| U8 | Zoom is allowed | Nothing stops people zooming |
| U9 | Fits a phone | There is no sideways scroll at 375 pixels wide |
| U10 | Tap targets are big enough | Buttons and links are at least 24 pixels each way |
| U11 | Reduced motion is respected | Long and endless animation stops for people who ask for less motion |
| U12 | Loads without errors | There are no console errors or failed requests |
| U13 | In-page links work | Every link to a part of the page has somewhere to go |

## Responsiveness and light and dark

These run in the same command and always run. They are separate rows so the numbered list above stays as it was.

| # | Check | Passes when |
|---|---|---|
| R1 | Fits every width | There is no sideways scroll at 320, 375, 768, 1024 and 1440 pixels wide |
| R2 | Text is not cut off | No text is clipped by the box it sits in |
| R3 | Text is a readable size | Nothing is smaller than 12 pixels |
| R4 | Controls do not overlap | No button or link sits on top of another |
| R5 | Reflows at 200% and 400% zoom | Content reflows with no sideways scroll, and no fixed bar takes over the screen |
| P1 | Dark mode follows the system | The page changes with the light or dark setting; N/A when it looks the same in both |
| P2 | Text reads in light and dark | No text is readable in one mode and lost in the other |
| P3 | Icons survive dark mode | Inline icons keep at least 3 to 1 contrast against their background in both modes |
| P4 | Native controls follow the scheme | A page with a dark mode sets `color-scheme`, so scrollbars and form controls follow |

Pictures and logos that are image files are not judged: the check cannot see inside them, so look at them in dark mode yourself.

## WCAG 2.2 (optional)

Add `--wcag` to the same command, or to `run` together with `--url`. The rows are tested in Chrome and shown in their own table. They never change your score. Passing them is not a claim of WCAG conformance: they cover the parts of level A and AA that a program can see.

```bash
python3 shiplist/shiplist.py ui https://your-site.example --wcag
```

| # | Check | Passes when |
|---|---|---|
| W1 | Form fields have labels (1.3.1) | Every field has a label, an aria-label or a title |
| W2 | Identity fields say what they are for (1.3.5) | Email, phone, password and name fields carry an autocomplete value |
| W3 | There is a way to skip repeated blocks (2.4.1) | The page has a main landmark or a skip link |
| W4 | Link text says where it goes (2.4.4) | No link says only "click here" or "more" |
| W5 | Headings do not skip levels (1.3.1) | Heading levels go down one at a time |
| W6 | Focus is not hidden behind other content (2.4.11) | Tabbing never lands under a fixed bar or banner |
| W7 | Targets are 24px or have space around them (2.5.8) | A target under 24 pixels has no other target within a 24 pixel circle |
| W8 | Visible text is part of the accessible name (2.5.3) | Every aria-label contains the words shown on the control |
| W9 | Sign-in allows paste and password managers (3.3.8) | Password fields accept paste and do not turn autocomplete off |
| W10 | Text spacing does not break the page (1.4.12) | Nothing is cut off when line, letter and word spacing are loosened |
| W11 | Moving and autoplay media can be stopped (2.2.2) | Autoplaying media has controls and nothing scrolls on its own |
| W12 | Video has captions (1.2.2) | Every video has a captions or subtitles track |
| W13 | ARIA references point at something real (4.1.2) | aria-labelledby and similar point at real ids, and nothing hidden can be tabbed to |
| W14 | Dragging has a click alternative (2.5.7) | Needs a person |
| W15 | Help is in the same place on every page (3.2.6) | Needs a person |
| W16 | Nothing is asked for twice (3.3.7) | Needs a person |

## Languages and right-to-left (optional)

Add `--lang` with the languages you serve. It works with `ui`, and with `run` together with `--url`. Rows L1 to L4 and L8 run for any language. Rows L5 to L7 run only when one of the languages reads right to left (Arabic, Hebrew, Persian, Urdu and a few more), by turning the page around in Chrome and comparing it with the original.

```bash
python3 shiplist/shiplist.py ui https://your-site.example --lang en,ar,de
```

| # | Check | Passes when |
|---|---|---|
| L1 | Page language is declared and matches its text | `lang` is a valid code and the script of the text fits it |
| L2 | Text is UTF-8 and nothing is garbled | The page is UTF-8 and shows no signs of broken characters |
| L3 | Other languages are offered and linked | Each language asked for has an `hreflang` link from the page |
| L4 | Each language page declares its language and direction | Each linked page has the right `lang`, and `dir="rtl"` where it reads right to left |
| L5 | Layout survives right-to-left | Mirroring the page adds no sideways scroll and no overlapping controls |
| L6 | Layout mirrors in right-to-left | Buttons, links and images swap sides, and no text is stuck to the left |
| L7 | Free-text fields accept either direction | Text fields set `dir="auto"` so typing in either direction works |
| L8 | Longer translations fit | Nothing overflows when every text is made 40% longer |
| L9 | Dates, numbers and currency follow the language | Needs a person |
| L10 | Plurals and word order come from the translation system | Needs a person |
| L11 | A native speaker has reviewed the translations | Needs a person |

These are layout, encoding and markup tests. They cannot judge whether a translation is right, whether an arrow or icon should be flipped, or how Chrome compares with Safari for a given script.

## Mobile apps and installable web apps (optional)

Add `--mobile`. With `run PROJECT --mobile` it reads the project's source and config for React Native, Expo, Flutter, native Android and native iOS. It never runs the app. Add `--url` and it also tests the web app side in Chrome on a phone-sized screen. `ui ADDRESS --mobile` runs only that web app side.

```bash
python3 shiplist/shiplist.py run ./my-app --mobile
python3 shiplist/shiplist.py run ./my-app --mobile --url https://your-site.example
```

| # | Check | Passes when |
|---|---|---|
| M1 | Tokens are in secure device storage | No token, password or secret is written to AsyncStorage, shared preferences, UserDefaults or MMKV |
| M2 | Only needed permissions are requested | Never green when a sensitive permission is asked for: it lists them so you can confirm each one |
| M3 | Deep links are treated as untrusted | Never green when links are declared: it lists them so you can check every parameter |
| M4 | Traffic is encrypted | Cleartext traffic and App Transport Security exceptions are off, and no code calls an http:// address |
| M5 | Android build is not debuggable and not exposed | Not debuggable, backups off, and nothing exported without a reason |
| M6 | Touch targets meet Material 48dp and Human Interface 44pt | Styled buttons in React Native and Android layouts are big enough |
| M7 | Controls and images have accessibility labels | Buttons and images in React Native, Flutter and Android layouts are labelled or marked decorative |
| M8 | Text scales with the system font size | Nothing turns off font scaling, and Android text uses sp |
| M9 | Safe areas and the keyboard are handled | React Native and Flutter code handles safe areas, and text inputs sit inside a keyboard-avoiding view |
| M10 | Web app manifest makes it installable | Name, start_url, display and working 192 and 512 icons (needs `--url`) |
| M11 | Service worker keeps it working offline | The page still loads with the network switched off (needs `--url`) |
| M12 | Phone meta tags are set | width=device-width viewport, theme-color and apple-touch-icon (needs `--url`) |
| M13 | Phone controls follow Material and Human Interface sizes | Targets are at least 44px and inputs at least 16px so iOS does not zoom (needs `--url`) |
| M14 | Navigation and back behaviour follow the platform | Needs a person |
| M15 | A screen reader works on a real phone | Needs a person |
| M16 | Tested on real small and large devices | Needs a person |

Native and cross-platform apps are read, not run, so a rule is only as good as what shows up in the source. Rows say Not tested when the platform they read is not in the project, and N/A when there is no mobile code at all.

## Sharing and search (optional, never scored)

Add `--seo` to `ui ADDRESS`, or to `run PROJECT --url ADDRESS`. These rows are never Red and never change the score: an app behind a sign-in does not need to be found by search.

```bash
python3 shiplist/shiplist.py ui https://your-site.example --seo
```

| # | Check | Passes when |
|---|---|---|
| S1 | Title and description say what the page is | The title is your own, not a starter one, and there is a meta description |
| S2 | A shared link shows a preview | `og:title`, `og:description` and `og:image` are set, and the image loads |
| S3 | Search engines are not told to stay away | No `noindex` in a meta tag or header, and `robots.txt` does not block the page |
| S4 | The canonical address is this site | A canonical link, if set, points to the host you tested (not compared on a local address) |

The browser extension judges these rows from the page alone: it does not load the share image or read headers and `robots.txt`.

## Check the rest by hand

| # | Check | Passes when |
|---|---|---|
| U14 | Dialogs behave | They close with Escape, keep the keyboard inside while open and put it back after |
| U15 | Waiting, empty and error states | Each one says what is happening and what to do next |
| U16 | Forms help | A mistake is explained beside the field, and what was typed is kept |
| U17 | No double sends | Pressing a button twice does the thing once |
| U18 | Mistakes can be undone | Deleting or paying asks first or can be undone |
| U19 | Back, refresh and shared links | Each lands where a person would expect |
| U20 | Nothing hides behind hover | The same content can be reached by touch and keyboard |
| U21 | Screen reader journey | The main task can be finished with a screen reader |
| U22 | Zoom and long text | At 200% zoom and with long names, nothing is cut off or overlaps |
| U23 | Other browsers and a real phone | The main task works in Safari, Chrome, Firefox and on a phone |

Paste this into your AI coding tool for these:

```text
Review this app against checks U14 to U23 in https://github.com/rahujeyarose/shiplist/blob/main/UI.md. Only read, do not change anything. Mark each Green only when you have seen evidence, Orange if you cannot tell, Red if there is a gap, and N/A if it does not apply. Give a table with the columns # | Check | Result | Evidence, and keep the U in front of each number. Then give a fix prompt for each Red.
```

## What it can't tell you

The automatic part tests Chrome only, signed out, and presses only a few links and buttons on the first page. It leaves out controls that look like they delete, pay or sign out. Passing does not mean the app is easy to use: watch someone use it.

[Back to shiplist](README.md)
