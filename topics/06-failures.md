# Failures

Things will break. Decide what happens when they do.

[Back to the full list](../README.md#the-list)

## No error goes unhandled

**Before you ship**

**Why it matters:** One unhandled error can blank the screen or crash the server.

**Try it:** Switch off the network or the database in a test environment and use the app.

**Ask your AI tool:**

```text
Find unhandled errors and swallowed `catch` blocks. Add a global handler, log the detail, and never show stack traces to users.
```

## Failure states have their own screens

**Before you ship**

**Why it matters:** People need to know what happened and what to do next.

**Try it:** Visit a missing page, submit while offline and load an empty account.

**Ask your AI tool:**

```text
Add clear loading, empty, error and not-found states, with a way to retry and without losing what the user typed.
```

## Async code is awaited correctly

**Before you ship**

**Why it matters:** A missing `await` loses errors and runs steps out of order.

**Try it:** Enable lint rules for floating promises or your language's equivalent.

**Ask your AI tool:**

```text
Find missing awaits, unhandled promise rejections, async work inside loops that should be batched, and results that can arrive out of order.
```

## HTTP status codes are accurate

**Before you ship**

**Why it matters:** A failure reported as success hides problems from users and monitoring.

**Try it:** Trigger a validation error and a permission error and read the status codes.

**Ask your AI tool:**

```text
Return correct status codes for success, bad input, not signed in, forbidden, not found, rate limited and server error, with a consistent error body.
```

## Every outside call has a timeout

**Before you ship**

**Why it matters:** One slow service can tie up your whole app.

**Try it:** Point a dependency at something that never replies.

**Ask your AI tool:**

```text
Add explicit timeouts to every HTTP, database and third-party call, and handle each timeout.
```

## A health endpoint reports status

**Before you ship**

**Why it matters:** Your host and monitoring need a way to ask whether the app is working.

**Try it:** Stop the database and see what the endpoint says.

**Ask your AI tool:**

```text
Add a lightweight health endpoint for liveness and one for readiness that tests key dependencies without leaking details.
```

## Retries back off exponentially

**As you grow**

**Why it matters:** Instant retries turn a small outage into a flood.

**Try it:** Make a dependency fail and watch how often it is called.

**Ask your AI tool:**

```text
Retry only safe or idempotent operations, with exponential backoff, random jitter and a maximum number of attempts.
```

## Circuit breakers stop cascading failures

**As you grow**

**Why it matters:** If a service is down, stop calling it for a while and fail fast.

**Try it:** Keep a dependency down and watch response times elsewhere.

**Ask your AI tool:**

```text
Add a circuit breaker around critical outside services, with a sensible fallback.
```

## Shutdown is graceful

**As you grow**

**Why it matters:** Deploys should not cut off requests halfway.

**Try it:** Redeploy while a slow request is running.

**Ask your AI tool:**

```text
On the stop signal, stop taking new work, finish what is running, close connections and exit within the host's time limit.
```
