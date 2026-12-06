# Speed and scale

For when more people show up. Measure before adding any of these.

[Back to the full list](../README.md#the-list)

## Load is balanced

**As you grow**

**Why it matters:** Spreading traffic over several copies avoids a single point of failure.

**Try it:** Stop one copy and confirm the app stays up.

**Ask your AI tool:**

```text
Tell me whether my host already balances load. If not, set it up with health-based routing.
```

## Caching is used where it helps

**As you grow**

**Why it matters:** Repeating the same expensive work wastes time and money.

**Try it:** Find requests that return the same answer again and again.

**Ask your AI tool:**

```text
Propose caching for the costliest repeated work, with expiry times, and never share one user's private data with another.
```

## Cached data is refreshed correctly

**As you grow**

**Why it matters:** A stale cache shows people old or wrong information.

**Try it:** Change a record and see how long the old value survives.

**Ask your AI tool:**

```text
For each cache, define what clears it, version static file names, and set cache headers deliberately.
```

## A CDN serves static files

**As you grow**

**Why it matters:** Files served from nearby load faster and spare your server.

**Try it:** Look at the response headers on your images and scripts.

**Ask your AI tool:**

```text
Serve static files through a CDN with long cache times for versioned files and none for private content.
```

## Services are stateless

**As you grow**

**Why it matters:** If a server keeps sessions or uploads on its own disk, you cannot add a second one.

**Try it:** Restart the server and see what is lost.

**Ask your AI tool:**

```text
Move sessions, uploads, jobs and counters out of server memory and local disk into shared stores.
```

## There is a scaling plan, up and out

**As you grow**

**Why it matters:** Scaling up means a bigger machine. Scaling out means more of them.

**Try it:** Load test a copy of the app and note what gives way first.

**Ask your AI tool:**

```text
Estimate current capacity, name the first bottleneck and recommend whether to scale vertically or horizontally.
```
