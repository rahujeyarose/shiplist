# Seeing what's happening

You cannot fix what you cannot see.

[Back to the full list](../README.md#the-list)

## Debug mode is off in production

**Before you ship**

**Why it matters:** Debug pages reveal code, settings and sometimes secrets.

**Try it:** Force an error on the live site. You should see a plain message.

**Ask your AI tool:**

```text
Confirm debug mode, verbose errors, test routes and sample accounts are disabled in production, and that production settings are chosen by default.
```

## Logs are structured

**Before you ship**

**Why it matters:** Searchable logs turn hours of guessing into minutes.

**Try it:** Pick one failed request and try to follow it through the logs.

**Ask your AI tool:**

```text
Add structured logging with a level, timestamp and request ID. Record sign-ins and admin actions, and never log passwords, tokens or personal data.
```

## Errors are tracked

**Before you ship**

**Why it matters:** Most users leave rather than report a bug.

**Try it:** Throw a test error in production and see whether you hear about it.

**Ask your AI tool:**

```text
Add error tracking to the frontend and backend, with release versions and source maps, and strip personal data.
```

## Uptime is monitored

**Before you ship**

**Why it matters:** You should know your app is down before your users tell you.

**Try it:** Pause the app and time how long the warning takes.

**Ask your AI tool:**

```text
Set up an outside uptime monitor on the health endpoint and the main user journey.
```

## Alerts reach a person

**Before you ship**

**Why it matters:** A dashboard nobody opens warns nobody.

**Try it:** Fire a test alert and confirm it arrives.

**Ask your AI tool:**

```text
Add alerts for downtime, error spikes, slowness and failed jobs, send them where I will see them, and keep them few enough to be taken seriously.
```

## Costs are watched

**Before you ship**

**Why it matters:** A loop or an abusive user can produce a surprise bill.

**Try it:** Find the spending limit and budget alerts for each paid service.

**Ask your AI tool:**

```text
List every service that bills by use, set budgets, alerts and hard caps where possible, and limit use per user.
```

## You have proper debugging tools

**As you grow**

**Why it matters:** A debugger and request inspector beat scattering print statements.

**Try it:** Set a breakpoint in a server request and hit it.

**Ask your AI tool:**

```text
Set up local debugging for this project and write down how to use it.
```

## The app is profiled

**As you grow**

**Why it matters:** Measuring shows where the time really goes.

**Try it:** Profile your slowest page or endpoint.

**Ask your AI tool:**

```text
Profile the main user journeys, report the three biggest costs with numbers, and fix them one at a time.
```

## Memory leaks are found

**As you grow**

**Why it matters:** Slowly growing memory ends in crashes.

**Try it:** Run repeated traffic and watch whether memory ever comes back down.

**Ask your AI tool:**

```text
Look for listeners, timers, connections and caches that are never released, and prove each fix with measurements.
```

## Error messages get read

**As you grow**

**Why it matters:** The message and stack trace usually name the problem. Reading them beats asking an AI to try again.

**Try it:** Take your last bug and see whether the first error line pointed to it.

**Ask your AI tool:**

```text
Explain this error in plain words, point to the line that caused it, and say what evidence supports that before changing any code.
```
