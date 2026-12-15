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
