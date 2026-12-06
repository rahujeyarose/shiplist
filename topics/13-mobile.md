# Mobile apps

Only what is different for apps installed from a store. Use it together with the rest of the list. Store rules change often, so read the current [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) and [Google Play policies](https://play.google.com/about/developer-content-policy/).

[Back to the full list](../LIST.md)

## Tokens are in secure device storage

**Before you ship**

**Why it matters:** Plain app storage can be read from a lost, backed-up or tampered phone.

**Try it:** Inspect your app's storage on a test device or simulator after signing in.

**Ask your AI tool:**

```text
Find where tokens and personal data are stored on the device. Move secrets to Keychain on iOS and Keystore-backed storage on Android, keep them out of logs and backups, and clear them on sign-out.
```

## Only needed permissions are requested

**Before you ship**

**Why it matters:** Asking for the camera or location without a clear reason loses trust and can fail store review.

**Try it:** Install fresh, refuse every permission and see whether the app still behaves.

**Ask your AI tool:**

```text
List every permission the app declares and where it is used. Remove unused ones, write a clear reason for each, ask at the moment of need and handle refusal.
```

## Deep links are treated as untrusted

**Before you ship**

**Why it matters:** Anyone can send your user a link that opens your app with values they chose.

**Try it:** Open your app with a made-up link that points to another user's record or an action.

**Ask your AI tool:**

```text
Review every deep link and universal link. Validate its values, require sign-in and permission as usual, and never perform a payment or deletion from a link without confirmation.
```

## Releases can be limited and switched off

**Before you ship**

**Why it matters:** You cannot roll back an app that is already on someone's phone.

**Try it:** Switch a feature off from the server and confirm an installed build obeys.

**Ask your AI tool:**

```text
Set up staged rollout for releases and a remote switch for risky features, and write down how to pause a rollout.
```

## Old app versions keep working

**Before you ship**

**Why it matters:** People update late or never, and their app keeps calling your server.

**Try it:** Run the previous release against your current server.

**Ask your AI tool:**

```text
Keep API changes compatible with released app versions, record which versions are in use and add a way to require an update when one is unsafe.
```

## Weak signal and offline are handled

**Before you ship**

**Why it matters:** Phones lose connection halfway through things.

**Try it:** Turn on airplane mode during a save and a purchase, then reconnect.

**Ask your AI tool:**

```text
Make offline and slow states clear, keep what the user typed, and make retried writes and purchases happen only once.
```

## Crashes are reported and real devices tested

**Before you ship**

**Why it matters:** A simulator hides problems that show up on older or smaller phones.

**Try it:** Cause a test crash in a release build and see whether you hear about it.

**Ask your AI tool:**

```text
Add crash reporting with readable symbols to release builds, strip personal data, and list the devices and OS versions we should test.
```

## Signing keys are safe and backed up

**Before you ship**

**Why it matters:** Lose them or leak them and you may be unable to update your app, or someone else may sign as you.

**Try it:** Say where each key is, who can use it and how you would recover it.

**Ask your AI tool:**

```text
Check that signing keys, keystores and store credentials are not in the repository or its history, and document where they are kept and how to recover them.
```

## Store requirements are met

**Before you ship**

**Why it matters:** A missing detail can hold a release for days.

**Try it:** Compare your listing and app with the current store guidelines before submitting.

**Ask your AI tool:**

```text
Prepare our store submission: privacy disclosures that match what the app and its libraries collect, account deletion inside the app (Google Play also asks for a web link), the rules on in-app payments and third-party sign-in that apply to us, and a demo account for reviewers. Mark anything I must confirm in the current guidelines.
```
