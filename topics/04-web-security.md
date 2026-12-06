# Web security

Settings that protect every request.

[Back to the full list](../README.md#the-list)

## HTTPS and TLS are on everywhere

**Before you ship**

**Why it matters:** Without them, passwords and sessions can be read in transit.

**Try it:** Visit the `http://` address and confirm it redirects. Run an online TLS test.

**Ask your AI tool:**

```text
Force HTTPS, add HSTS, remove mixed content, disable old TLS versions and make certificate renewal automatic.
```

## Security headers are set

**Before you ship**

**Why it matters:** A few response headers switch on protections the browser already has.

**Try it:** Run your site through a header scanner such as securityheaders.com.

**Ask your AI tool:**

```text
Add Strict-Transport-Security, X-Content-Type-Options, Referrer-Policy and Permissions-Policy, and remove headers that reveal server versions.
```

## A Content Security Policy is in place

**Before you ship**

**Why it matters:** It limits what a page may load, which contains the damage of an injected script.

**Try it:** Open the browser console and look for policy violations while using the app.

**Ask your AI tool:**

```text
Write a Content Security Policy for this app. Start in report-only mode, avoid `unsafe-inline` and `unsafe-eval`, then enforce it.
```

## Clickjacking is blocked

**Before you ship**

**Why it matters:** Another site can load yours invisibly and trick people into clicking.

**Try it:** Try to load your page in an iframe on a different origin.

**Ask your AI tool:**

```text
Set `frame-ancestors` in the Content Security Policy, allowing only the sites that need to embed the app.
```

## CORS is strict

**Before you ship**

**Why it matters:** A wide-open setting lets other websites read responses from your API.

**Try it:** Send a request with a made-up `Origin` header and inspect the response headers.

**Ask your AI tool:**

```text
Replace wildcard or reflected CORS origins with an explicit list, especially where credentials are allowed. CORS is not authentication, so keep server permissions in place.
```

## Requests are rate limited

**Before you ship**

**Why it matters:** Without limits, one script can guess passwords, spam sign-ups or drain a paid API. Large DDoS attacks also need protection from your host or CDN.

**Try it:** Send many sign-in attempts to your own app and confirm they are slowed or refused.

**Ask your AI tool:**

```text
Add rate limits to sign-in, sign-up, password reset and any costly endpoint, return status 429, and tell me what DDoS protection my host offers.
```

## An API gateway fronts your services

**As you grow**

**Why it matters:** One front door keeps authentication, limits and logging consistent.

**Try it:** See whether any service can be reached while bypassing the gateway.

**Ask your AI tool:**

```text
Recommend whether this app needs an API gateway. If it does, set one up and close direct access to the services behind it.
```
