# Final pass

Last things to look at before you tell the world.

[Back to the full list](../LIST.md)

## It works on phones

**Before you ship**

**Why it matters:** Many visitors will arrive on a small screen.

**Try it:** Use the whole main journey on a real phone.

**Ask your AI tool:**

```text
Fix layouts that overflow, targets too small to tap and inputs hidden by the keyboard, at widths from 320px up.
```

The [UI check](../UI.md) tests much of this for you.

## People with disabilities can use it

**Before you ship**

**Why it matters:** This is called accessibility. If someone can't see well or can't use a mouse, they should still be able to use your app.

**Try it:** Use the main journey with only the keyboard, then with a screen reader, and run an automated audit such as Lighthouse or axe.

**Ask your AI tool:**

```text
Audit accessibility against WCAG 2.2 AA: keyboard use and visible focus, labels on every control, text contrast, alt text, and zoom to 200%. List what an automated tool cannot judge.
```

The [UI check](../UI.md) tests much of this for you.

## Character encoding is correct

**Before you ship**

**Why it matters:** Names with accents, other scripts and emoji should survive.

**Try it:** Save `Zoë 東京 🚀` and read it back everywhere, including emails and exports.

**Ask your AI tool:**

```text
Make sure files, pages, headers, the database and exports all use UTF-8.
```

## A full security audit is done

**Before you ship**

**Why it matters:** Looking at everything together finds gaps between the parts.

**Try it:** Work through the Secrets, Sign-in, Input and Web security topics from start to finish.

**Ask your AI tool:**

```text
Audit this project for security. For each finding give the severity, the file and line, how it could be abused and the fix. Say what you could not verify.
```

## The app has been penetration tested

**As you grow**

**Why it matters:** A skilled person attacking it finds what a list cannot.

**Try it:** Only test systems you own or have written permission to test.

**Ask your AI tool:**

```text
Help me prepare for a penetration test: scope, test accounts, data to protect and what to give the testers.
```
