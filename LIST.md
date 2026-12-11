# The full list

98 items: **Before you ship** (67), then **As you grow** (31) when you need it. New here? Start with [your scorecard](REPORT.md) or [the basics](README.md#the-basics).

- To tick items off, copy the list into an issue in your own repository.
- Open an item, try it on your app, and paste its prompt into your AI tool if it needs work.
- Skip what doesn't apply. An app with no accounts has no password reset.

To get an overview, paste this into your AI tool from inside your project:

```text
Read this project. Using the list at https://github.com/rahujeyarose/shiplist/blob/main/LIST.md, tell me for each "Before you ship" item whether it is done, missing or not applicable. Cite the file that shows it. If you can't verify something, say so. Don't change any code yet.
```

Optional: the [UI, UX and accessibility check](UI.md) tests how your app feels to use.

## Before you ship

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
- [ ] [File uploads are safe](topics/03-input-and-attacks.md#file-uploads-are-safe)
- [ ] [Webhooks are verified](topics/03-input-and-attacks.md#webhooks-are-verified)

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
- [ ] [People with disabilities can use it](topics/10-final-pass.md#people-with-disabilities-can-use-it)
- [ ] [Character encoding is correct](topics/10-final-pass.md#character-encoding-is-correct)
- [ ] [A full security audit is done](topics/10-final-pass.md#a-full-security-audit-is-done)

**AI features**

- [ ] [Prompt injection is contained](topics/11-ai-features.md#prompt-injection-is-contained)
- [ ] [AI spending is capped](topics/11-ai-features.md#ai-spending-is-capped)
- [ ] [Only necessary user data goes to the AI](topics/11-ai-features.md#only-necessary-user-data-goes-to-the-ai)

**Privacy**

- [ ] [There is an honest privacy notice](topics/12-privacy.md#there-is-an-honest-privacy-notice)
- [ ] [People can have their data deleted](topics/12-privacy.md#people-can-have-their-data-deleted)

**Mobile apps**

- [ ] [Tokens are in secure device storage](topics/13-mobile.md#tokens-are-in-secure-device-storage)
- [ ] [Only needed permissions are requested](topics/13-mobile.md#only-needed-permissions-are-requested)
- [ ] [Deep links are treated as untrusted](topics/13-mobile.md#deep-links-are-treated-as-untrusted)
- [ ] [Releases can be limited and switched off](topics/13-mobile.md#releases-can-be-limited-and-switched-off)
- [ ] [Old app versions keep working](topics/13-mobile.md#old-app-versions-keep-working)
- [ ] [Weak signal and offline are handled](topics/13-mobile.md#weak-signal-and-offline-are-handled)
- [ ] [Crashes are reported and real devices tested](topics/13-mobile.md#crashes-are-reported-and-real-devices-tested)
- [ ] [Signing keys are safe and backed up](topics/13-mobile.md#signing-keys-are-safe-and-backed-up)
- [ ] [Store requirements are met](topics/13-mobile.md#store-requirements-are-met)

## As you grow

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

[Back to shiplist](README.md)
