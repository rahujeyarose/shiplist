# Sample scorecard

An invented example: an AI recipe app with accounts. It is not a real project. To get your own, [get your scorecard](REPORT.md).

**Score 77/100, based on 23 of 25 items. Do not launch.**

🟢 Green 14 · 🟠 Orange 5 · 🔴 Red 3 · ⚫ Black 1 · ⚪ N/A 2

## Critical

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 1 | API keys hidden | 🟢 Green | 6/6 | Model key is read only on the server, `api/chat.ts` |
| 2 | Environment variables safe | 🟢 Green | 6/6 | No secret has a public prefix; `.env` is ignored by git |
| 3 | Sign-in and roles | 🟢 Green | 6/6 | Every private route goes through `requireUser` |
| 4 | Admin routes protected | ⚪ N/A | – | There are no admin routes |
| 5 | Own data only | ⚫ Black | 0/6 | `api/recipes/[id].ts` returns any recipe by ID without comparing owners |
| 6 | SQL and query injection | 🟢 Green | 6/6 | All queries go through the query builder |
| 7 | Database secured | 🟢 Green | 6/6 | Row-level security is on for every table in `schema.sql` |
| 8 | Git history clean | 🟢 Green | 6/6 | Secret scan of the full history found nothing |
| 9 | No exposed files | 🟢 Green | 6/6 | No config, backup or log file under `public/` |
| 10 | Passwords hashed | 🟢 Green | 6/6 | Sign-in is handled by an auth provider |

## Important

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 11 | XSS blocked | 🟢 Green | 3/3 | No raw HTML rendering of user content |
| 12 | Input sanitised | 🟠 Orange | 1.5/3 | Forms are validated; image uploads have no size limit |
| 13 | Rate limiting | 🔴 Red | 0/3 | Nothing limits calls to `api/chat.ts` |
| 14 | Debug mode off | 🟢 Green | 3/3 | Production build shows a plain error page |
| 15 | Dependencies updated | 🟢 Green | 3/3 | `npm audit` reports no high or critical issues |
| 16 | Error handling | 🔴 Red | 0/3 | A failed save is caught and the screen still says Saved |
| 17 | Reset links expire | ⚪ N/A | – | The auth provider handles password resets |
| 18 | CORS strict | 🟢 Green | 3/3 | Only the app's own origin is allowed |
| 19 | Prompt injection contained | 🟠 Orange | 1.5/3 | Tools act as the user, but recipes can be deleted without confirmation |
| 20 | AI spending capped | 🔴 Red | 0/3 | No per-user limit or provider budget found |

## Lesser

| # | Touch-point | Status | Score | Evidence |
|---|---|---|---|---|
| 21 | Security headers | 🟠 Orange | 1/2 | Most headers set; the Content Security Policy only reports |
| 22 | No unused packages | 🟢 Green | 2/2 | `knip` finds no unused packages |
| 23 | Queries indexed | 🟢 Green | 2/2 | Recipes are indexed by owner |
| 24 | Logging and monitoring | 🟠 Orange | 1/2 | Errors are logged; no alert has been tried |
| 25 | Rollback ready | 🟠 Orange | 1/2 | Host supports rollback; no record it was tried |

## Fix first

**1. Own data only:** anyone can open any recipe by its ID.

```text
Fix "Own data only". api/recipes/[id].ts returns any recipe by ID. Compare the recipe's owner with the signed-in user before returning or changing it. Done means a second user gets "not found" for the first user's recipe; add a test for that. Explain the change before making it.
```

**2. Rate limiting:** nothing limits the chat route.

```text
Fix "Rate limiting". Limit requests to api/chat.ts per user and per address. Done means requests over the limit are refused with status 429; add a test for that. Explain the change before making it.
```

**3. Error handling:** a failed save still says Saved.

```text
Fix "Error handling". Show Saved only after the server confirms the save, and offer a retry otherwise. Done means a forced server error shows the failure; add a test for that. Explain the change before making it.
```

**4. AI spending capped:** one user can run up any bill.

```text
Fix "AI spending capped". Cap AI requests per user per day on the server. Done means the next request after the cap is refused with a clear message; add a test for that. Tell me how to set a budget with the model provider, which I will do myself. Explain the change before making it.
```

## Not verified

Hosting settings, the live database and behaviour under heavy traffic.

[Back to shiplist](README.md)
