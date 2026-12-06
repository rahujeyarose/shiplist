# Data

Keeping data safe, correct and fast.

[Back to the full list](../README.md#the-list)

## The database is locked down

**Before you ship**

**Why it matters:** An open database or an over-powered account is the shortest path to a breach.

**Try it:** Try to reach the database from outside. If you use Supabase or Firebase, try reading data with only the public key.

**Ask your AI tool:**

```text
Review database access: no public network access, a least-privilege account for the app, row-level security or access rules on every table, and encryption at rest.
```

## Main queries are indexed

**Before you ship**

**Why it matters:** A query that is instant with ten rows can stall with a million.

**Try it:** Run `EXPLAIN` on your busiest queries and look for full table scans.

**Ask your AI tool:**

```text
List the most frequent and slowest queries, add the indexes they need, and show the query plan before and after.
```

## Schema changes use migrations

**Before you ship**

**Why it matters:** Hand edits cannot be repeated, reviewed or undone.

**Try it:** Build an empty database from the repository alone.

**Ask your AI tool:**

```text
Put the schema under versioned migrations and make changes that stay compatible with the running version of the app.
```

## Backups exist and restore

**Before you ship**

**Why it matters:** A backup you have never restored is only a hope.

**Try it:** Restore the latest backup into a separate database and open the app against it.

**Ask your AI tool:**

```text
Set up automatic backups kept away from the main database, and write step-by-step restore instructions. Tell me how much data we could lose in the worst case.
```

## Race conditions are handled

**Before you ship**

**Why it matters:** Two requests at once can double-spend credit or oversell stock.

**Try it:** Fire the same purchase or claim many times in parallel in a test environment.

**Ask your AI tool:**

```text
Find read-then-write sequences that can overlap. Protect them with transactions, locks or unique constraints and add a concurrency test.
```

## Repeated requests are safe

**Before you ship**

**Why it matters:** Networks retry and people double-click. This is about idempotency: doing something twice has the effect of doing it once.

**Try it:** Send the same payment or webhook event twice.

**Ask your AI tool:**

```text
Make payments, webhooks and other important writes idempotent using idempotency keys or unique constraints.
```

## Soft deletes protect against mistakes

**As you grow**

**Why it matters:** Marking a row as deleted lets you undo accidents.

**Try it:** Delete a test record and try to restore it.

**Ask your AI tool:**

```text
Add soft deletes where recovery matters, hide deleted rows in every query, and define when they are permanently erased so privacy requests are still honoured.
```

## Read replicas carry heavy reading

**As you grow**

**Why it matters:** When reads swamp the main database, copies can share the load.

**Try it:** Measure the ratio of reads to writes and the database's load first.

**Ask your AI tool:**

```text
Tell me whether we need a read replica yet. If so, route safe reads to it and handle replication lag.
```
