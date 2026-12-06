# Input and attacks

Treat everything that arrives from outside as hostile.

[Back to the full list](../LIST.md)

## Input is validated and sanitised

**Before you ship**

**Why it matters:** Unexpected values break features and open the door to attacks.

**Try it:** Submit empty, very long, wrong-type and symbol-filled values to your own forms.

**Ask your AI tool:**

```text
Add schema validation to every form, query parameter, header and upload. Reject what doesn't match, limit lengths and file sizes, and show a clear message.
```

## Data is validated on the server

**Before you ship**

**Why it matters:** Browser validation is a convenience. Anyone can skip it and call your server directly.

**Try it:** Send an invalid request with a command-line tool instead of the form.

**Ask your AI tool:**

```text
For every write, repeat the validation on the server and only accept the fields a user is allowed to set, so nobody can set their own role or price.
```

## SQL injection is closed

**Before you ship**

**Why it matters:** Input pasted into a query can read or destroy your whole database.

**Try it:** Search the code for queries built by joining strings.

**Ask your AI tool:**

```text
Find every database query. Replace string building with parameterised queries or the ORM's safe methods, including raw queries, sorting and filtering.
```

## Cross-site scripting is blocked

**Before you ship**

**Why it matters:** A script saved in a comment or name can act as whoever views it.

**Try it:** Save `<img src=x onerror=alert(1)>` in your own app's text fields and view the pages that show it.

**Ask your AI tool:**

```text
Find every place user content is rendered as HTML, including Markdown and `dangerouslySetInnerHTML` or its equivalent. Escape or sanitise it with a maintained library.
```

## Cross-site request forgery is blocked

**Before you ship**

**Why it matters:** If you sign people in with cookies, another website can try to send requests as them.

**Try it:** See whether a state-changing request succeeds without a CSRF token or from another origin.

**Ask your AI tool:**

```text
Protect every state-changing request that relies on cookies using SameSite cookies and CSRF tokens or an origin test. Make sure no GET request changes data.
```

## Command injection is closed

**Before you ship**

**Why it matters:** User input inside a shell command can run anything on your server.

**Try it:** Search for `exec`, `system`, `eval` and similar calls.

**Ask your AI tool:**

```text
Remove shell calls that include user input. Where a program must run, pass arguments as a list without a shell and allow only known values.
```

## Server-side request forgery is blocked

**Before you ship**

**Why it matters:** If your server fetches a URL a user gives it, they can aim it at your internal systems.

**Try it:** List each feature that fetches a URL: previews, imports, webhooks.

**Ask your AI tool:**

```text
For every server-side fetch of a user-supplied URL, allow only expected hosts or block private and metadata addresses, including after redirects.
```

## Redirects cannot be hijacked

**Before you ship**

**Why it matters:** A link on your domain that forwards anywhere is useful to phishers.

**Try it:** Change the `next` or `redirect` value on your sign-in page to another website.

**Ask your AI tool:**

```text
Allow redirects only to relative paths or a fixed list of destinations.
```

## File uploads are safe

**Before you ship**

**Why it matters:** An upload can carry a harmful file, fill your storage or overwrite another person's file.

**Try it:** On your own app, upload a very large file, a renamed program and a file called `../test`.

**Ask your AI tool:**

```text
Review every upload: limit size and number, verify the real file type on the server, generate the stored name yourself, keep files out of any folder that runs code, and make private files require permission.
```

## Webhooks are verified

**Before you ship**

**Why it matters:** A webhook is a message another service sends you, such as a payment notice. Without verification, anyone can send a fake one.

**Try it:** Send your webhook address a made-up event with no signature. It should be refused.

**Ask your AI tool:**

```text
Find every webhook endpoint. Verify the sender's signature on the raw request body, reject old or repeated events, and confirm important facts such as payment status with the provider.
```
