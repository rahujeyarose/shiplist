# Security

## Report a problem privately

If you find a security problem in shiplist, please report it privately so it can be fixed before it is public:

**[Report a vulnerability](https://github.com/rahujeyarose/shiplist/security/advisories/new)**

Please include what you found, the steps to see it, and the version or commit. Do not open a public issue for it. This is a one-person project, so replies can take a few days.

## What counts

- `shiplist.py` doing something it says it will not do: sending a request other than GET, HEAD or OPTIONS to the site it tests, sending data anywhere not listed in [SCAN.md](SCAN.md), printing a secret value, or changing a project.
- A generated workflow or crontab line that could run a command the person did not intend.
- The browser extension in `extension/` doing something its [guide](EXTENSION.md) says it will not: reading a tab you did not open it on, changing the page, sending or storing anything, or drawing what a page says as markup.
- The site at [shiplist.si](https://shiplist.si) serving something unsafe.

A wrong or missing result in a scorecard is a normal bug, so open a regular issue for it.

## Supported versions

Only the latest version on the `main` branch.

## Testing shiplist itself

Run it on your own machine against your own projects and local test sites. Do not run it against sites you do not own or have permission to test.
