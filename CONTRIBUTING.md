# Contributing

Open an issue or a pull request to fix a mistake, sharpen a prompt or add an item.

Each item has the same shape: a title, a stage, **Why it matters**, **Try it** and **Ask your AI tool**.

- Write for someone who doesn't know the jargon, and explain any term you use.
- Keep it to a few lines.
- Keep it independent of any one product or company.
- If you add or rename an item, update its link in [LIST.md](LIST.md).
- `shiplist.py` stays one file that uses only the Python standard library and runs on Python 3.9.
- After changing `shiplist.py`, write the failing test first, then run `python3 -m unittest discover -s tests`. The full run takes about six minutes.
- Never include real keys, personal data or instructions for attacking other people's systems.

## The browser extension

The page probes in `extension/probes.js` are generated from `shiplist.py`, so there is one copy to change. If you change a probe or a row table in `shiplist.py`, write the extension's copy again:

```bash
python3 shiplist.py extension --out extension
```

A test fails if you forget. If you change how a row is decided, change the same decision in `extension/page.js`; another test runs the same probe data through both and fails if the rows differ.
