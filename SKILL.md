---
name: shiplist
description: "Use when someone asks for a shiplist scorecard or score, or whether their app is ready to launch: scores 25 touch-points, gives a fix prompt for each Red or Black, and compares with an earlier scorecard."
---

# shiplist

The files named here sit in the same folder as this one. The project to review is the one the user is working in, never this folder.

1. **Ask once, briefly:** should real tests run too, and is there an earlier scorecard to compare with?
2. **Real tests, only if they say yes.** Run `scan.py` from this folder: `python3 scan.py PROJECT`, adding `--build`, `--url` and `--api` for what they give you. Use only addresses they say they own or may test. Before using `--url`, tell them their host may block their connection for a while. If a tool is missing, say so; do not install it without asking.
3. **Scorecard.** Read `REPORT.md` from this folder and follow the prompt under "The prompt" exactly. Put the scan table, if any, after it as that prompt describes.
4. **Compare, if there is an earlier scorecard.** Write the new scorecard to a temporary file outside the project and run `python3 compare.py EARLIER NEW`. Show the result.
5. **Offer to save the scorecard** for next time, as `shiplist-scorecard-DATE.md` outside the project or in an ignored folder. It lists the app's weak spots, so it must never be committed or published.

Change nothing in the project until the user asks for a fix.
