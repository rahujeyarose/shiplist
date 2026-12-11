# Run the scan

The [scorecard](REPORT.md) is an AI reading your code. This script runs real tests for six of its touch-points.

| # | Touch-point | How it is tested |
|---|---|---|
| 1 | API keys hidden | [Gitleaks](https://github.com/gitleaks/gitleaks) on your built app |
| 8 | Git history clean | Gitleaks on your whole git history |
| 9 | No exposed files | Asks your live site for `.env`, `.git`, backup and database files |
| 15 | Dependencies updated | `npm audit`, [pip-audit](https://github.com/pypa/pip-audit) or [OSV-Scanner](https://github.com/google/osv-scanner) |
| 18 | CORS strict | Calls your API as a website it has never heard of |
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

Replace the project folder, addresses and build folder with your own:

```bash
python3 shiplist/scan.py my-app --url https://your-app.com --build my-app/dist --api https://your-app.com/api/me
```

For `--api`, pick an address that returns a signed-in user's data. Repeat `--api` to test more than one.

You get a table like this:

| # | Touch-point | Status | What was found |
|---|---|---|---|
| 1 | API keys hidden | ⚫ Black | Possible secrets: bundle.js:1. Revoke real ones first |
| 8 | Git history clean | 🟢 Green | No known key formats found |
| 9 | No exposed files | ⚫ Black | Anyone can download: /.env. Remove them and change any keys inside |
| 15 | Dependencies updated | 🔴 Red | npm: 1 high or critical |
| 18 | CORS strict | 🟠 Orange | /api/me: any website may read it. Fine only for public data with no sign-in |
| 21 | Security headers | ⚪ Not tested | Add --url with your live address |

Paste the table under the [scorecard prompt](REPORT.md) so your AI tool uses real results for these six.

Under the table, each Red or Black result gets a prompt you can paste into your AI tool to fix it. To see what changed between two runs, save both outputs and [compare them](REPORT.md#compare-two-scorecards).

## Know the limits

- **Not tested is not a pass.** A missing tool or input is always shown that way.
- **Green means nothing was found,** not that nothing is there. Unusual key formats can slip through.
- Package lists are read from the project's top folder. Run it again inside other folders that have their own.
- In `requirements.txt`, every line needs an exact version.
- Headers are tested for presence, not strength.
- Only a fixed set of common file names is asked for. A private file with another name will not be found.
- Without `--api`, CORS is reported only if your home page shows a serious hole.
- **Your host may block you for a while.** Asking for files like `.env` looks like an attack, so some hosts then show your connection a bot challenge. The scan marks what it could not test as Not tested. Browsers on your connection may see a check page until it lifts.
- The package tools send your dependency names and versions to their vulnerability services.
- It changes nothing in your project and never prints a secret value.
- Use it only on projects and sites you own or have permission to test.

The script exits with `1` if anything is Red or Black, `2` if nothing could be tested, and `0` otherwise. So `0` can still include Orange or Not tested items.

The scan does not look at the screen. For that, run the [UI, UX and accessibility check](UI.md).

[Back to shiplist](README.md)
