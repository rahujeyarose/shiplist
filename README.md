<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/shiplist-logo-dark.svg">
    <img src="brand/shiplist-logo.svg" alt="shiplist" width="280">
  </picture>
</h1>

**Your app works. Is it ready to ship?**

Vibe coded or written by hand, [get its scorecard](REPORT.md) before you go live. Plain language, any stack.

Website: [shiplist.si](https://shiplist.si)

## Get your shiplist score

Paste one prompt into your AI coding tool and get a score out of 100, with 25 touch-points marked 🟢 Green, 🟠 Orange, 🔴 Red or ⚫ Black.

**[Get your scorecard](REPORT.md)** · [shiplist's own scorecard, 97/100](SCORECARD.md) · [An example for an app with accounts](SAMPLE-REPORT.md)

Each Red or Black comes with a prompt to fix it, and you can compare a new scorecard with an old one. In Claude Code, [install it as a skill](REPORT.md#easier-start-with-claude-code) and type `/shiplist`.

Want real tests for leaked keys, exposed files, vulnerable packages, CORS and headers too? **[Run the scan](SCAN.md)**. It is one file, `shiplist.py`, that needs only Python 3.9 or newer.

## The basics

Twelve things for any basic AI app. Each says what passing looks like and links to how. The last two matter only if your app calls an AI model.

1. **Secrets stay private**<br>
    No keys in the frontend, public files or git history.<br>
    How: [API keys](topics/01-secrets.md#api-keys-are-out-of-the-frontend) · [Environment variables](topics/01-secrets.md#environment-variables-are-not-exposed) · [Exposed files](topics/01-secrets.md#no-files-are-exposed) · [Git history](topics/01-secrets.md#git-history-holds-no-secrets)
2. **Sign-in is solid**<br>
    The server enforces sign-in, roles and admin pages. If you store passwords, they are hashed and reset links expire in 30 minutes.<br>
    How: [Sign-in](topics/02-sign-in-and-access.md#authentication-and-authorisation-are-enforced) · [Roles](topics/02-sign-in-and-access.md#roles-are-enforced-on-the-server) · [Admin pages](topics/02-sign-in-and-access.md#admin-routes-are-protected) · [Password hashing](topics/02-sign-in-and-access.md#passwords-are-hashed-and-salted) · [Reset links](topics/02-sign-in-and-access.md#password-reset-links-expire-in-30-minutes)
3. **Users see only their own data**<br>
    User B cannot open user A's records.<br>
    How: [Own data only](topics/02-sign-in-and-access.md#users-can-only-reach-their-own-data)
4. **The database is locked**<br>
    It cannot be read with only public access.<br>
    How: [Database access](topics/05-data.md#the-database-is-locked-down)
5. **Input can't attack you**<br>
    Forms are validated, and SQL injection and XSS are blocked.<br>
    How: [Input validation](topics/03-input-and-attacks.md#input-is-validated-and-sanitised) · [SQL injection](topics/03-input-and-attacks.md#sql-injection-is-closed) · [XSS](topics/03-input-and-attacks.md#cross-site-scripting-is-blocked)
6. **Requests are limited**<br>
    Repeated attempts are slowed or refused.<br>
    How: [Rate limiting](topics/04-web-security.md#requests-are-rate-limited)
7. **Live settings are safe**<br>
    Debug is off, CORS is strict and security headers are set.<br>
    How: [Debug mode](topics/07-seeing-whats-happening.md#debug-mode-is-off-in-production) · [CORS](topics/04-web-security.md#cors-is-strict) · [Security headers](topics/04-web-security.md#security-headers-are-set)
8. **Packages are clean**<br>
    No known vulnerabilities or unused packages.<br>
    How: [Vulnerable packages](topics/09-code-and-release.md#dependencies-are-updated-and-free-of-known-holes) · [Unused packages](topics/09-code-and-release.md#unused-packages-are-removed)
9. **Failures are visible**<br>
    Users get a clear message and you get a log.<br>
    How: [Error handling](topics/06-failures.md#no-error-goes-unhandled) · [Failure screens](topics/06-failures.md#failure-states-have-their-own-screens) · [Logging](topics/07-seeing-whats-happening.md#logs-are-structured)
10. **You can undo a bad release**<br>
    You have tried rolling back once.<br>
    How: [Rollback](topics/09-code-and-release.md#you-can-roll-back-quickly)
11. **Prompt injection is contained**<br>
    Text from users or documents cannot make the AI reveal data or take actions the user is not allowed to.<br>
    How: [Prompt injection](topics/11-ai-features.md#prompt-injection-is-contained)
12. **AI spending is capped**<br>
    There is a limit per user, and a hard budget with your provider where offered.<br>
    How: [AI spending](topics/11-ai-features.md#ai-spending-is-capped)

**Optional: how it feels to use.** A [UI, UX and accessibility check](UI.md) clicks and tabs through your site in a real browser (Chrome) and tests it at phone, tablet and desktop widths, and in light and dark. Add flags for more, none of which change your score:

- `--wcag` for WCAG 2.2
- `--lang en,ar,de` for other languages and right-to-left layouts
- `--mobile` for mobile apps (React Native, Expo, Flutter, Android, iOS) and installable web apps
- `--seo` for link previews and search settings (never scored)

Anything a program cannot judge shows as **Needs a human**.

**Optional: know when it goes down.** [`watch`](WATCH.md) loads your site on repeat and alerts you when it stops answering and when it is back. `schedule` sets it up on GitHub or cron.

**Optional: on the page you have open.** The [browser extension](https://chromewebstore.google.com/detail/shiplist/phafflnjcjjhnnhfalpaaikhokfhjjkb) ([guide](EXTENSION.md)) runs the page rows on the tab you are looking at and shows what is wrong, with a fix prompt for each, and a scorecard of what it could judge. It reads the page only when you click, and sends nothing anywhere.

## Pages to have

Most apps need a Privacy Policy, Terms of Use and a way to contact you. **[See which pages your app needs](PAGES.md)**.

## Mobile apps

Shipping to an app store? Use [what's different for mobile](topics/13-mobile.md) along with the rest.

## The full list

**[98 items](LIST.md)** for going further: 67 before you ship and 31 as you grow. Each says why it matters, how to try it yourself and what to ask your AI tool.

## A word of caution

- This helps you catch common problems. It does not prove an app is secure.
- AI tools can be wrong or say something is done when it isn't. Read the changes and try them.
- Test only apps you own or have permission to test.
- If your app handles money, health or children's data, get a qualified person to review it. Legal duties differ by country, and nothing here is legal advice.

## Contributing

Suggestions and corrections are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

© 2026 rahujeyarose.

- The wordmark is drawn from Inter, under the SIL Open Font License.
- Real tests run with Gitleaks, OSV-Scanner and pip-audit.
- The GitHub mark on the website belongs to GitHub, Inc.

## Licence

[MIT](LICENSE). Use it, copy it and adapt it.
