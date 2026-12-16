# Run the scan

The [scorecard](REPORT.md) is an AI reading your code. `shiplist.py` is one file that runs real tests for it, with nothing to install except Python 3.9 or newer.

Optional, none of which change your score:

- the [UI, UX and accessibility check](UI.md), with `--wcag`, `--lang` and `--mobile` for WCAG 2.2, other languages and mobile apps
- [`watch`](WATCH.md), which alerts you when your site stops answering

## What it tests

| # | Touch-point | How it is tested |
|---|---|---|
| 1 | API keys hidden | Known key formats in your built app, or in your source if you give no build |
| 2 | Environment variables safe | `.env` files tracked by git, and secret-sounding variables with a public prefix |
| 4 | Admin routes protected | Opens common admin addresses on your live site as a stranger |
| 6 | SQL and query injection | Queries built by joining strings |
| 7 | Database secured | Row-level security in Supabase migrations |
| 8 | Git history clean | The same key formats, in every commit ever made |
| 9 | No exposed files | Asks your live site for `.env`, `.git`, backup and database files |
| 10 | Passwords hashed | Weak hashes and plain-text comparison |
| 11 | XSS blocked | Raw HTML written from visitor data |
| 12, 13 | Input and rate limits | Whether a validation or rate-limit library is used (not load-tested) |
| 14, 16 | Debug mode, error handling | A missing page and a malformed address on your live site |
| 15 | Dependencies updated | Your lockfiles, looked up on [osv.dev](https://osv.dev) |
| 18 | CORS strict | Calls your API as a website it has never heard of |
| 20, 23 | AI spending, indexes | Token limits, and indexes in your migrations |
| 21 | Security headers | One request to your live address, plus cookie flags and the http to https redirect |
| 22 | No unused packages | Packages listed but never imported |
| 24 | Logging and monitoring | A scheduled uptime watch (`schedule github` writes one), or an error-tracking or logging tool |

## Needs a human

Some things a program cannot decide. These show as **Needs a human**, with the question to ask, and never count toward the score: sign-in and roles (3), own data only (5), reset links (17), prompt injection (19) and rollback (25). Admin routes, the database, AI spending and indexes can be flagged Red when something is wrong, but a program can never clear them.

`python3 shiplist.py list` prints all 98 items and says which are tested by a program, which partly, and which need a person.

## Run

```bash
git clone https://github.com/rahujeyarose/shiplist
python3 shiplist/shiplist.py run my-app --url https://your-app.com --build my-app/dist --api https://your-app.com/api/me
```

For `--api`, pick an address that returns a signed-in user's data. Repeat `--api` to test more than one. Add `--out scorecard.md` to save it, or `--json` to get data instead of a table. Each Red or Black result gets a prompt you can paste into your AI tool to fix it.

Add `--wcag`, `--lang en,ar` or `--mobile` to run those optional rows too. `--wcag` and `--lang` need `--url` and Chrome. `--mobile` reads your project's source and config, and with `--url` also tests the web app.

To see what changed between two runs:

```bash
python3 shiplist/shiplist.py compare scorecard-before.md scorecard-after.md
```

## What it sends

- To **your site**, only GET, HEAD and OPTIONS requests. The Chrome tests block every other method, and `watch` only loads the page.
- To **osv.dev**, only package names and versions from your lockfiles, to look up known problems. Add `--no-osv` to skip that.
- To **a webhook, only if you give one** to `watch --webhook`: a short message saying your site is down or back, which includes the address you are watching. It goes to the address you chose and nowhere else.
- Nowhere else. No account, no telemetry, nothing sent to the shiplist author.

## What it keeps

- Chrome tests use a temporary browser profile that is deleted afterwards. Nothing you type or any cookie is kept.
- `watch` saves one small file, `.shiplist-watch.json`, next to where you run it, holding only whether the site was down and since when.
- It changes nothing in your project and never prints a secret value, only the file and the rule that matched. `schedule github` writes one workflow file, and only when you run it.

## Ignore on purpose

- Put `shiplist:allow` on a line to skip it, the way `gitleaks:allow` works.
- List files or folders in a `.shiplistignore` file in your project, one per line (`tests/`, `fixtures/*.sample`).
- Test folders and files like `*.test.js` and `test_*.py` are left out of the code checks, because they are often bad on purpose.

## Know the limits

- **Not tested is not a pass.** A missing address, an offline lookup or a blocked request is always shown that way.
- **Green means nothing was found,** not that nothing is there. Unusual key formats and unusual code can slip through.
- Your host may block your connection for a while when it sees the file requests. Run the live tests sparingly.
- gitleaks, if installed, is used as an extra; it is not needed.
