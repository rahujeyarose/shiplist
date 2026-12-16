# Watch your site

`watch` loads a page on repeat and tells you when it stops answering, and again when it is back. It is part of `shiplist.py`, so there is nothing else to install.

```bash
python3 shiplist.py watch https://your-site.example --words "text only the real page has"
```

Each look tries up to 3 times, 20 seconds apart, and waits 15 seconds for each answer, so one slow moment does not raise an alarm. If the page answers but the words are missing (a parked domain, an error page with a 200), that counts as down too.

It keeps a small file, `.shiplist-watch.json`, so it alerts **once** when the site goes down and **once** when it recovers, not on every look. Add `--webhook ADDRESS` and it also POSTs `{"text": "..."}` there, which Slack, Discord and most chat tools accept. If the webhook cannot be reached, it says so and still reports the outage.

| Option | What it does |
|---|---|
| `--words TEXT` | Words that must be on the page. Leave out to accept any good answer |
| `--every 5m` | How often to look, as `30s`, `5m` or `2h` |
| `--once` | Look once and exit. Exit code 1 means down, which is what a scheduler needs |
| `--times N` | Stop after N looks |
| `--webhook ADDRESS` | Send a message on down and on recovery |
| `--state FILE` | Where it remembers whether the site was down |
| `--no-state` | Remember nothing between runs |
| `--tries N`, `--wait SECONDS`, `--timeout SECONDS` | The retry rules above |

## Keep it running

A program cannot watch while the computer it runs on is off. `schedule` sets that up for you and changes nothing else.

```bash
python3 shiplist.py schedule github https://your-site.example --words "text only the real page has"
python3 shiplist.py schedule cron https://your-site.example --every 10m
```

- **github** writes `.github/workflows/uptime.yml`. GitHub then runs `shiplist.py watch --once` every 5 minutes (the shortest it allows), opens an issue when the site stops answering and closes it when it is back. Commit the workflow together with `shiplist.py`, because the workflow runs that file. It refuses to replace a workflow that already exists unless you add `--force`. GitHub starts scheduled runs on a best-effort basis, so an alert can be some minutes late, and it pauses them after 60 days with no activity in the repository.
- **cron** prints one crontab line and does not touch your crontab. Paste it in with `crontab -e`. It only runs while that computer is on.

Options for `schedule`: `--every` (github needs 5m or more), `--words`, `--webhook` (cron only), `--script PATH` (github: where `shiplist.py` sits in the repository, default `shiplist.py`), `--out FILE` (github: write the workflow somewhere else) and `--force`.

Only watch addresses you own or may test.
