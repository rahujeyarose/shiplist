# Run the scan

The [report](REPORT.md) is an AI reading your code. This script runs real tools for four of its touch-points.

| # | Touch-point | How it is tested |
|---|---|---|
| 1 | API keys hidden | [Gitleaks](https://github.com/gitleaks/gitleaks) on your built app |
| 8 | Git history clean | Gitleaks on your whole git history |
| 15 | Dependencies updated | `npm audit`, [pip-audit](https://github.com/pypa/pip-audit) or [OSV-Scanner](https://github.com/google/osv-scanner) |
| 21 | Security headers | One request to your live address |

## Set up

You need Python 3.7 or newer and git. Install the tools your project needs. On macOS with Homebrew:

```bash
brew install gitleaks osv-scanner pip-audit
```

Gitleaks must be 8.19 or newer. `npm audit` comes with Node.js.

Get the script:

```bash
git clone https://github.com/rahujeyarose/shiplist
```

## Run

Replace the project folder, address and build folder with your own:

```bash
python3 shiplist/scan.py my-app --url https://your-app.com --build my-app/dist
```

You get a table like this:

| # | Touch-point | Status | What was found |
|---|---|---|---|
| 1 | API keys hidden | ⚫ Black | Possible secrets: bundle.js:1. Revoke real ones first |
| 8 | Git history clean | 🟢 Green | No known key formats found |
| 15 | Dependencies updated | 🔴 Red | npm: 1 high or critical |
| 21 | Security headers | ⚪ Not tested | Add --url with your live address |

Paste the table under the [report prompt](REPORT.md) so your AI tool uses real results for these four.

## Know the limits

- **Not tested is not a pass.** A missing tool or input is always shown that way.
- **Green means nothing was found,** not that nothing is there. Unusual key formats can slip through.
- Package lists are read from the project's top folder. Run it again inside other folders that have their own.
- In `requirements.txt`, every line needs an exact version.
- Headers are tested for presence, not strength.
- The package tools send your dependency names and versions to their vulnerability services.
- It changes nothing in your project and never prints a secret value.
- Use it only on projects and sites you own or have permission to test.

The script exits with `1` if anything is Red or Black, `2` if nothing could be tested, and `0` otherwise. So `0` can still include Orange or Not tested items.

[Back to shiplist](README.md)
