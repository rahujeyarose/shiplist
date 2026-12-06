# Secrets

Keys and passwords that must never reach the public.

[Back to the full list](../README.md#the-list)

## API keys are out of the frontend

**Before you ship**

**Why it matters:** Anything sent to the browser or bundled into a mobile app can be read by anyone, and a leaked key can run up your bill or expose your data.

**Try it:** Build the app, then search the built files and the browser's network tab for your key values and for strings such as `sk_`, `secret` and `Bearer`.

**Ask your AI tool:**

```text
Find every API key or token that reaches the browser or app bundle. Move the calls that need them to the server, and tell me which keys I should revoke and reissue.
```

## Environment variables are not exposed

**Before you ship**

**Why it matters:** Some frameworks publish any variable with a prefix such as `NEXT_PUBLIC_` or `VITE_` to every visitor.

**Try it:** List your public-prefixed variables and ask of each one: would it matter if a stranger had this?

**Ask your AI tool:**

```text
List every environment variable this project reads and whether it ends up in client code. Flag any secret with a public prefix, and any `.env` file that is tracked by git or served by the web server.
```

## Secrets and API keys are managed properly

**Before you ship**

**Why it matters:** Keys shared in chat or reused across environments are hard to revoke when one leaks.

**Try it:** Confirm that development and production use different keys, and that you know how to replace each one.

**Ask your AI tool:**

```text
Move all secrets into a secrets manager or the host's secret settings. Add an `.env.example` with names only, give each key the fewest permissions it needs, and write down how to rotate each one.
```

## Git history holds no secrets

**Before you ship**

**Why it matters:** Deleting a key in a new commit leaves it readable in the old ones.

**Try it:** Run a secret scanner such as `gitleaks` over the whole history.

**Ask your AI tool:**

```text
Scan the full git history for keys, passwords, tokens and private data. List each finding with its commit. Treat every one as leaked: tell me what to revoke first, then how to clean the history.
```

## No files are exposed

**Before you ship**

**Why it matters:** A public `.env`, `.git` folder, database dump or backup hands over everything at once.

**Try it:** On your own site, request `/.env`, `/.git/config` and the names of any backups. All should return not found.

**Ask your AI tool:**

```text
Review what the web server and any storage buckets serve publicly. Remove or block config files, source maps you don't mean to publish, logs, backups and dumps.
```
