# Sign-in and access

Who people are, and what they are allowed to do.

[Back to the full list](../README.md#the-list)

## Authentication and authorisation are enforced

**Before you ship**

**Why it matters:** Signing in proves who someone is. It does not decide what they may do, and the server has to do both.

**Try it:** Call your API with no session, then with an expired one. Every private route should refuse.

**Ask your AI tool:**

```text
List every route and server function with who should be able to call it. Show which ones don't enforce that on the server, and fix them using a well-established auth library or provider.
```

## Roles are enforced on the server

**Before you ship**

**Why it matters:** Hiding an admin button does not stop anyone calling the request behind it.

**Try it:** Sign in as an ordinary user and send an admin request directly.

**Ask your AI tool:**

```text
Define the roles and permissions in one place, enforce them on the server for every action, deny by default, and add a test for each role.
```

## Admin routes are protected

**Before you ship**

**Why it matters:** Guessable paths such as `/admin` are probed constantly.

**Try it:** Visit every admin page and API signed out, then as an ordinary user.

**Ask your AI tool:**

```text
Find all admin pages and endpoints, including debug and maintenance ones. Require an admin role on the server for each, add rate limiting, and record who did what.
```

## Users can only reach their own data

**Before you ship**

**Why it matters:** If changing an ID in a request shows someone else's record, anyone can read your users' data. This is called IDOR. Random IDs such as UUIDs make guessing harder but do not replace a permission test.

**Try it:** On your own app, sign in as test user A, copy the address of one of A's records, then open it as test user B. You should be refused.

**Ask your AI tool:**

```text
Find every route that reads or changes a record by ID. Confirm the server verifies that the signed-in user owns it or has a role that allows it. Take the user ID from the session, never from the request. Fix the gaps and add a test for each.
```

## Passwords are hashed and salted

**Before you ship**

**Why it matters:** If your database leaks, plain or weakly hashed passwords are readable.

**Try it:** Look at a test account in the database. You should see a long hash, never the password.

**Ask your AI tool:**

```text
Confirm passwords are hashed with Argon2id or bcrypt, each with its own salt, and are never logged or returned by any API. If a provider can handle passwords for us, recommend it.
```

## Password reset links expire in 30 minutes

**Before you ship**

**Why it matters:** An old reset email should not stay a way into the account.

**Try it:** Request a reset, wait past 30 minutes and use the link. Also use a fresh link twice.

**Ask your AI tool:**

```text
Make reset tokens random, stored hashed, single use and valid for 30 minutes. Give the same reply whether or not the email exists, rate limit requests, and end other sessions after a reset.
```

## Sessions are managed safely

**Before you ship**

**Why it matters:** A stolen or never-ending session is as good as a password.

**Try it:** Sign out, then replay an earlier request. It should fail.

**Ask your AI tool:**

```text
Review session handling: cookies marked HttpOnly, Secure and SameSite, a sensible expiry, a new session ID at sign-in, and real revocation on sign-out and password change.
```

## Magic links are single use

**As you grow**

**Why it matters:** A sign-in link is a temporary password sitting in an inbox.

**Try it:** Use one link twice, and use one after it should have expired.

**Ask your AI tool:**

```text
Make magic links random, single use, short lived and rate limited, and stop email scanners that prefetch links from consuming them.
```

## Single sign-on works for teams

**As you grow**

**Why it matters:** Company customers expect to add and remove staff in one place.

**Try it:** Disable a test user at the identity provider and confirm they lose access.

**Ask your AI tool:**

```text
Add SSO with OIDC or SAML through a maintained library or provider. Validate tokens fully and remove access when an account is disabled.
```
