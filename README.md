# shiplist

**Everything to sort out before real users arrive.**

83 things to look at before and after you launch an app, in plain language. Each one says why it matters, how to try it yourself, and what to ask your AI coding tool. It works for any stack, whether you vibe coded the app or wrote it by hand.

## How to use it

1. Start with [the basics](#the-basics). For more, move on to [the full list](#the-list): **Before you ship** (52 items), then **As you grow** (31 items) when you need it.
2. Copy either one into an issue in your own repository, so you can tick items off.
3. Open an item, try it on your app, and paste its prompt into your AI tool if it needs work.
4. Skip what doesn't apply. An app with no accounts has no password reset.

To get a first overview, paste this into your AI tool from inside your project:

```text
Read this project. Using the list at https://github.com/rahujeyarose/shiplist, tell me for each "Before you ship" item whether it is done, missing or not applicable. Cite the file that shows it. If you can't verify something, say so. Don't change any code yet.
```

## A word of caution

- This list helps you catch common problems. It does not prove an app is secure.
- AI tools can be wrong or say something is done when it isn't. Read the changes and try them.
- Test only apps you own or have permission to test.
- If your app handles money, health or children's data, get a qualified person to review it. Legal and privacy duties are not covered here.

## The basics

Twelve things for any basic AI app. The last two matter only if your app calls an AI model.

| # | Basic | Pass when | How |
|---|---|---|---|
| 1 | **Secrets stay private** | No keys in the frontend, public files or git history | [1](topics/01-secrets.md#api-keys-are-out-of-the-frontend "API keys are out of the frontend") [2](topics/01-secrets.md#environment-variables-are-not-exposed "Environment variables are not exposed") [3](topics/01-secrets.md#no-files-are-exposed "No files are exposed") [4](topics/01-secrets.md#git-history-holds-no-secrets "Git history holds no secrets") |
| 2 | **Sign-in is solid** | The server enforces sign-in, roles and admin pages. If you store passwords, they are hashed and reset links expire in 30 minutes | [1](topics/02-sign-in-and-access.md#authentication-and-authorisation-are-enforced "Authentication and authorisation are enforced") [2](topics/02-sign-in-and-access.md#roles-are-enforced-on-the-server "Roles are enforced on the server") [3](topics/02-sign-in-and-access.md#admin-routes-are-protected "Admin routes are protected") [4](topics/02-sign-in-and-access.md#passwords-are-hashed-and-salted "Passwords are hashed and salted") [5](topics/02-sign-in-and-access.md#password-reset-links-expire-in-30-minutes "Password reset links expire in 30 minutes") |
| 3 | **Users see only their own data** | User B cannot open user A's records | [1](topics/02-sign-in-and-access.md#users-can-only-reach-their-own-data "Users can only reach their own data") |
| 4 | **The database is locked** | It cannot be read with only public access | [1](topics/05-data.md#the-database-is-locked-down "The database is locked down") |
| 5 | **Input can't attack you** | Forms are validated, and SQL injection and XSS are blocked | [1](topics/03-input-and-attacks.md#input-is-validated-and-sanitised "Input is validated and sanitised") [2](topics/03-input-and-attacks.md#sql-injection-is-closed "SQL injection is closed") [3](topics/03-input-and-attacks.md#cross-site-scripting-is-blocked "Cross-site scripting is blocked") |
| 6 | **Requests are limited** | Repeated attempts are slowed or refused | [1](topics/04-web-security.md#requests-are-rate-limited "Requests are rate limited") |
| 7 | **Live settings are safe** | Debug is off, CORS is strict and security headers are set | [1](topics/07-seeing-whats-happening.md#debug-mode-is-off-in-production "Debug mode is off in production") [2](topics/04-web-security.md#cors-is-strict "CORS is strict") [3](topics/04-web-security.md#security-headers-are-set "Security headers are set") |
| 8 | **Packages are clean** | No known vulnerabilities or unused packages | [1](topics/09-code-and-release.md#dependencies-are-updated-and-free-of-known-holes "Dependencies are updated and free of known holes") [2](topics/09-code-and-release.md#unused-packages-are-removed "Unused packages are removed") |
| 9 | **Failures are visible** | Users get a clear message and you get a log | [1](topics/06-failures.md#no-error-goes-unhandled "No error goes unhandled") [2](topics/06-failures.md#failure-states-have-their-own-screens "Failure states have their own screens") [3](topics/07-seeing-whats-happening.md#logs-are-structured "Logs are structured") |
| 10 | **You can undo a bad release** | You have tried rolling back once | [1](topics/09-code-and-release.md#you-can-roll-back-quickly "You can roll back quickly") |
| 11 | **Prompt injection is contained** | Text from users or documents cannot make the AI reveal data or take actions the user is not allowed to | [1](topics/11-ai-features.md#prompt-injection-is-contained "Prompt injection is contained") |
| 12 | **AI spending is capped** | There is a limit per user, and a hard budget with your provider where offered | [1](topics/11-ai-features.md#ai-spending-is-capped "AI spending is capped") |

## The list

### Before you ship

**Secrets**

- [ ] [API keys are out of the frontend](topics/01-secrets.md#api-keys-are-out-of-the-frontend)
- [ ] [Environment variables are not exposed](topics/01-secrets.md#environment-variables-are-not-exposed)
- [ ] [Secrets and API keys are managed properly](topics/01-secrets.md#secrets-and-api-keys-are-managed-properly)
- [ ] [Git history holds no secrets](topics/01-secrets.md#git-history-holds-no-secrets)
- [ ] [No files are exposed](topics/01-secrets.md#no-files-are-exposed)

**Sign-in and access**

- [ ] [Authentication and authorisation are enforced](topics/02-sign-in-and-access.md#authentication-and-authorisation-are-enforced)
- [ ] [Roles are enforced on the server](topics/02-sign-in-and-access.md#roles-are-enforced-on-the-server)
- [ ] [Admin routes are protected](topics/02-sign-in-and-access.md#admin-routes-are-protected)
- [ ] [Users can only reach their own data](topics/02-sign-in-and-access.md#users-can-only-reach-their-own-data)
- [ ] [Passwords are hashed and salted](topics/02-sign-in-and-access.md#passwords-are-hashed-and-salted)
- [ ] [Password reset links expire in 30 minutes](topics/02-sign-in-and-access.md#password-reset-links-expire-in-30-minutes)
- [ ] [Sessions are managed safely](topics/02-sign-in-and-access.md#sessions-are-managed-safely)

**Input and attacks**

- [ ] [Input is validated and sanitised](topics/03-input-and-attacks.md#input-is-validated-and-sanitised)
- [ ] [Data is validated on the server](topics/03-input-and-attacks.md#data-is-validated-on-the-server)
- [ ] [SQL injection is closed](topics/03-input-and-attacks.md#sql-injection-is-closed)
- [ ] [Cross-site scripting is blocked](topics/03-input-and-attacks.md#cross-site-scripting-is-blocked)
- [ ] [Cross-site request forgery is blocked](topics/03-input-and-attacks.md#cross-site-request-forgery-is-blocked)
- [ ] [Command injection is closed](topics/03-input-and-attacks.md#command-injection-is-closed)
- [ ] [Server-side request forgery is blocked](topics/03-input-and-attacks.md#server-side-request-forgery-is-blocked)
- [ ] [Redirects cannot be hijacked](topics/03-input-and-attacks.md#redirects-cannot-be-hijacked)

**Web security**

- [ ] [HTTPS and TLS are on everywhere](topics/04-web-security.md#https-and-tls-are-on-everywhere)
- [ ] [Security headers are set](topics/04-web-security.md#security-headers-are-set)
- [ ] [A Content Security Policy is in place](topics/04-web-security.md#a-content-security-policy-is-in-place)
- [ ] [Clickjacking is blocked](topics/04-web-security.md#clickjacking-is-blocked)
- [ ] [CORS is strict](topics/04-web-security.md#cors-is-strict)
- [ ] [Requests are rate limited](topics/04-web-security.md#requests-are-rate-limited)

**Data**

- [ ] [The database is locked down](topics/05-data.md#the-database-is-locked-down)
- [ ] [Main queries are indexed](topics/05-data.md#main-queries-are-indexed)
- [ ] [Schema changes use migrations](topics/05-data.md#schema-changes-use-migrations)
- [ ] [Backups exist and restore](topics/05-data.md#backups-exist-and-restore)
- [ ] [Race conditions are handled](topics/05-data.md#race-conditions-are-handled)
- [ ] [Repeated requests are safe](topics/05-data.md#repeated-requests-are-safe)

**Failures**

- [ ] [No error goes unhandled](topics/06-failures.md#no-error-goes-unhandled)
- [ ] [Failure states have their own screens](topics/06-failures.md#failure-states-have-their-own-screens)
- [ ] [Async code is awaited correctly](topics/06-failures.md#async-code-is-awaited-correctly)
- [ ] [HTTP status codes are accurate](topics/06-failures.md#http-status-codes-are-accurate)
- [ ] [Every outside call has a timeout](topics/06-failures.md#every-outside-call-has-a-timeout)
- [ ] [A health endpoint reports status](topics/06-failures.md#a-health-endpoint-reports-status)

**Seeing what's happening**

- [ ] [Debug mode is off in production](topics/07-seeing-whats-happening.md#debug-mode-is-off-in-production)
- [ ] [Logs are structured](topics/07-seeing-whats-happening.md#logs-are-structured)
- [ ] [Errors are tracked](topics/07-seeing-whats-happening.md#errors-are-tracked)
- [ ] [Uptime is monitored](topics/07-seeing-whats-happening.md#uptime-is-monitored)
- [ ] [Alerts reach a person](topics/07-seeing-whats-happening.md#alerts-reach-a-person)
- [ ] [Costs are watched](topics/07-seeing-whats-happening.md#costs-are-watched)

**Code and release**

- [ ] [Dependencies are updated and free of known holes](topics/09-code-and-release.md#dependencies-are-updated-and-free-of-known-holes)
- [ ] [Unused packages are removed](topics/09-code-and-release.md#unused-packages-are-removed)
- [ ] [You can roll back quickly](topics/09-code-and-release.md#you-can-roll-back-quickly)

**Final pass**

- [ ] [It works on phones](topics/10-final-pass.md#it-works-on-phones)
- [ ] [Character encoding is correct](topics/10-final-pass.md#character-encoding-is-correct)
- [ ] [A full security audit is done](topics/10-final-pass.md#a-full-security-audit-is-done)

**AI features**

- [ ] [Prompt injection is contained](topics/11-ai-features.md#prompt-injection-is-contained)
- [ ] [AI spending is capped](topics/11-ai-features.md#ai-spending-is-capped)

### As you grow

**Sign-in and access**

- [ ] [Magic links are single use](topics/02-sign-in-and-access.md#magic-links-are-single-use)
- [ ] [Single sign-on works for teams](topics/02-sign-in-and-access.md#single-sign-on-works-for-teams)

**Web security**

- [ ] [An API gateway fronts your services](topics/04-web-security.md#an-api-gateway-fronts-your-services)

**Data**

- [ ] [Soft deletes protect against mistakes](topics/05-data.md#soft-deletes-protect-against-mistakes)
- [ ] [Read replicas carry heavy reading](topics/05-data.md#read-replicas-carry-heavy-reading)

**Failures**

- [ ] [Retries back off exponentially](topics/06-failures.md#retries-back-off-exponentially)
- [ ] [Circuit breakers stop cascading failures](topics/06-failures.md#circuit-breakers-stop-cascading-failures)
- [ ] [Shutdown is graceful](topics/06-failures.md#shutdown-is-graceful)

**Seeing what's happening**

- [ ] [You have proper debugging tools](topics/07-seeing-whats-happening.md#you-have-proper-debugging-tools)
- [ ] [The app is profiled](topics/07-seeing-whats-happening.md#the-app-is-profiled)
- [ ] [Memory leaks are found](topics/07-seeing-whats-happening.md#memory-leaks-are-found)
- [ ] [Error messages get read](topics/07-seeing-whats-happening.md#error-messages-get-read)

**Speed and scale**

- [ ] [Load is balanced](topics/08-speed-and-scale.md#load-is-balanced)
- [ ] [Caching is used where it helps](topics/08-speed-and-scale.md#caching-is-used-where-it-helps)
- [ ] [Cached data is refreshed correctly](topics/08-speed-and-scale.md#cached-data-is-refreshed-correctly)
- [ ] [A CDN serves static files](topics/08-speed-and-scale.md#a-cdn-serves-static-files)
- [ ] [Services are stateless](topics/08-speed-and-scale.md#services-are-stateless)
- [ ] [There is a scaling plan, up and out](topics/08-speed-and-scale.md#there-is-a-scaling-plan-up-and-out)

**Code and release**

- [ ] [Code is reviewed](topics/09-code-and-release.md#code-is-reviewed)
- [ ] [Tests run automatically](topics/09-code-and-release.md#tests-run-automatically)
- [ ] [CI/CD builds and deploys](topics/09-code-and-release.md#cicd-builds-and-deploys)
- [ ] [Docker images are safe and small](topics/09-code-and-release.md#docker-images-are-safe-and-small)
- [ ] [Feature flags control releases](topics/09-code-and-release.md#feature-flags-control-releases)
- [ ] [Blue-green deploys avoid downtime](topics/09-code-and-release.md#blue-green-deploys-avoid-downtime)
- [ ] [There is a disaster recovery plan](topics/09-code-and-release.md#there-is-a-disaster-recovery-plan)
- [ ] [Versions are numbered meaningfully](topics/09-code-and-release.md#versions-are-numbered-meaningfully)
- [ ] [The API is versioned](topics/09-code-and-release.md#the-api-is-versioned)
- [ ] [The API is documented](topics/09-code-and-release.md#the-api-is-documented)
- [ ] [Official documentation gets read](topics/09-code-and-release.md#official-documentation-gets-read)
- [ ] [Technical debt is kept in view](topics/09-code-and-release.md#technical-debt-is-kept-in-view)

**Final pass**

- [ ] [The app has been penetration tested](topics/10-final-pass.md#the-app-has-been-penetration-tested)

## Contributing

Suggestions and corrections are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). Use it, copy it and adapt it.
