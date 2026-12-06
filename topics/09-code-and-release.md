# Code and release

Changing the app without breaking it.

[Back to the full list](../LIST.md)

## Dependencies are updated and free of known holes

**Before you ship**

**Why it matters:** Old packages have published weaknesses.

**Try it:** Run `npm audit`, `pip-audit` or your ecosystem's equivalent.

**Ask your AI tool:**

```text
List outdated and vulnerable dependencies by severity. Update in small groups, run the tests after each, and turn on automatic update alerts.
```

## Unused packages are removed

**Before you ship**

**Why it matters:** Every package is code you ship and have to trust. AI tools often add ones that are never used.

**Try it:** Run `depcheck`, `knip` or similar.

**Ask your AI tool:**

```text
Find unused and duplicate dependencies and confirm each package name is the genuine one. Remove what isn't needed and verify the build still works.
```

## You can roll back quickly

**Before you ship**

**Why it matters:** The fastest fix for a bad release is the previous one. Installed mobile apps cannot be rolled back, so see the Mobile apps page.

**Try it:** Practise going back one version, and time it.

**Ask your AI tool:**

```text
Write and test a rollback procedure, including what happens to database changes.
```

## Code is reviewed

**As you grow**

**Why it matters:** A second reader catches what the author, human or AI, missed.

**Try it:** Look at your last few changes: did anyone read them?

**Ask your AI tool:**

```text
Review this change for bugs, security holes and needless complexity. Be specific, cite lines, and don't praise it.
```

## Tests run automatically

**As you grow**

**Why it matters:** Tests stop old bugs returning.

**Try it:** Break something on purpose and see whether a test fails.

**Ask your AI tool:**

```text
Add tests for sign-in, permissions, payments and the main user journey first, then explain how to run them.
```

## CI/CD builds and deploys

**As you grow**

**Why it matters:** A repeatable pipeline removes forgotten steps.

**Try it:** Open a change with a failing test and confirm it cannot be merged.

**Ask your AI tool:**

```text
Set up CI that lints, tests, scans for secrets and builds on every change, and deploys only when all pass.
```

## Docker images are safe and small

**As you grow**

**Why it matters:** Images can carry secrets and run with more power than needed.

**Try it:** Scan the image and look at which user it runs as.

**Ask your AI tool:**

```text
If we use Docker: non-root user, pinned slim base image, multi-stage build, `.dockerignore`, no secrets in layers, and an image scan.
```

## Feature flags control releases

**As you grow**

**Why it matters:** You can switch a feature off without redeploying.

**Try it:** Turn a flagged feature off in production.

**Ask your AI tool:**

```text
Add feature flags for risky changes, with safe defaults and a date to remove each one.
```

## Blue-green deploys avoid downtime

**As you grow**

**Why it matters:** Run the new version beside the old and switch over only when it is healthy.

**Try it:** Deploy a deliberately broken build to staging and confirm traffic never reaches it.

**Ask your AI tool:**

```text
Set up blue-green or the closest option my host offers, with automatic rollback when health tests fail.
```

## There is a disaster recovery plan

**As you grow**

**Why it matters:** Accounts get locked and regions go down.

**Try it:** Walk through rebuilding the app from nothing.

**Ask your AI tool:**

```text
Write a recovery plan: what to restore, in what order, from where, who has access, and how long it should take.
```

## Versions are numbered meaningfully

**As you grow**

**Why it matters:** Semantic versioning tells people whether an update will break them.

**Try it:** Match a live problem to the exact version that is running.

**Ask your AI tool:**

```text
Adopt semantic versioning, tag releases and keep a short changelog.
```

## The API is versioned

**As you grow**

**Why it matters:** Old apps and integrations keep calling the old shape.

**Try it:** Imagine renaming a field: who breaks?

**Ask your AI tool:**

```text
Add a versioning approach to the API and a policy for retiring old versions.
```

## The API is documented

**As you grow**

**Why it matters:** Others, including future you, need to know how to call it.

**Try it:** Have someone make a request using only the docs.

**Ask your AI tool:**

```text
Generate OpenAPI documentation from the code with example requests and errors, and keep private endpoints out of public docs.
```

## Official documentation gets read

**As you grow**

**Why it matters:** AI tools can invent options or use outdated ones.

**Try it:** Look up one setting your AI added in the official docs.

**Ask your AI tool:**

```text
For each library you used here, link the official documentation for the version we have and flag anything deprecated or unverified.
```

## Technical debt is kept in view

**As you grow**

**Why it matters:** Quick fixes pile up until every change is slow.

**Try it:** Ask which part of the code you are afraid to touch.

**Ask your AI tool:**

```text
List the technical debt in this project, ranked by risk and effort, and suggest the first three to pay down.
```
