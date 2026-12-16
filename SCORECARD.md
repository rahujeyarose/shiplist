# Shiplist score for shiplist.si

shiplist run on its own website, as a sample. [See it on the site](https://shiplist.si/#scorecard), or [get your own scorecard](REPORT.md).

**Score 97/100, based on 10 of 25 items. Confirm the orange items first.**

🟢 Green 9 · 🟠 Orange 1 · 🔴 Red 0 · ⚫ Black 0 · ⚪ N/A 15

Dated 14 December 2026. It is written by hand and does not update itself. Run again with `shiplist.py` on 16 December 2026, it confirmed touch-points 1, 8, 14, 16, 21 and 24 as Green. The host then blocked the live file test, so 9 could not be repeated. Most items don't apply: the site is a single static page with no sign-in, database, forms, packages or AI.

## Critical

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 1 | API keys hidden | 🟢 Green | 6/6 | Found no key formats in the published folder (Gitleaks, then shiplist.py) |
| 2 | Environment variables safe | 🟢 Green | 6/6 | No tracked `.env` files; the host holds no environment variables |
| 3 | Sign-in and roles | ⚪ N/A | – | No sign-in |
| 4 | Admin routes protected | ⚪ N/A | – | No admin routes |
| 5 | Own data only | ⚪ N/A | – | No user records |
| 6 | SQL and query injection | ⚪ N/A | – | No queries |
| 7 | Database secured | ⚪ N/A | – | No database |
| 8 | Git history clean | 🟢 Green | 6/6 | No key formats in the full history (Gitleaks, then shiplist.py) |
| 9 | No exposed files | 🟢 Green | 6/6 | Only the site folder is published; shiplist's file test was blocked by the host |
| 10 | Passwords hashed | ⚪ N/A | – | No passwords |

## Important

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 11 | XSS blocked | ⚪ N/A | – | No user content |
| 12 | Input sanitised | ⚪ N/A | – | No forms or uploads |
| 13 | Rate limiting | ⚪ N/A | – | No sign-in or costly endpoints |
| 14 | Debug mode off | 🟢 Green | 3/3 | Static files only; a missing page showed no stack trace |
| 15 | Dependencies updated | ⚪ N/A | – | No packages |
| 16 | Error handling | 🟢 Green | 3/3 | Run with JavaScript off: links and pages work, and nothing dead is offered |
| 17 | Reset links expire | ⚪ N/A | – | No reset links |
| 18 | CORS strict | 🟢 Green | 3/3 | Public, read-only, with no sign-in or cookies |
| 19 | Prompt injection contained | ⚪ N/A | – | No AI |
| 20 | AI spending capped | ⚪ N/A | – | No AI |

## Lesser

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 21 | Security headers | 🟢 Green | 2/2 | Present on the live site |
| 22 | No unused packages | ⚪ N/A | – | No packages |
| 23 | Queries indexed | ⚪ N/A | – | No database |
| 24 | Logging and monitoring | 🟢 Green | 2/2 | The page is loaded every five minutes from outside. A test alert reached the owner's inbox |
| 25 | Rollback ready | 🟠 Orange | 1/2 | Earlier versions are kept, but rolling back has not been tried |

## UI, UX and accessibility

The optional [UI check](UI.md), run on 11 December 2026 in Chrome. 13 of 13 passed. It does not change the score.

| # | Check | Result |
|---|---|---|
| U1 | No outline left behind | 🟢 Green |
| U2 | Keyboard focus is visible | 🟢 Green |
| U3 | Keyboard reaches everything | 🟢 Green |
| U4 | Controls have names | 🟢 Green |
| U5 | Images have alt text | 🟢 Green |
| U6 | Text is readable | 🟢 Green |
| U7 | Page basics | 🟢 Green |
| U8 | Zoom is allowed | 🟢 Green |
| U9 | Fits a phone | 🟢 Green |
| U10 | Tap targets are big enough | 🟢 Green |
| U11 | Reduced motion is respected | 🟢 Green |
| U12 | Loads without errors | 🟢 Green |
| U13 | In-page links work | 🟢 Green |

An AI tool can miss things or be wrong. A high score is not proof that a site is secure.

[Back to shiplist](README.md)
