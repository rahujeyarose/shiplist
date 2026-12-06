#!/usr/bin/env python3
"""shiplist scan: real tests for leaked keys, security headers and vulnerable packages.

    python3 scan.py PATH_TO_PROJECT --url https://your-app.com --build PATH_TO_BUILD_FOLDER

Use it only on projects and sites you own or have permission to test.
It changes nothing in your project and never prints a secret value.
"""
import argparse
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

LEAKS_FOUND = 10  # asked of gitleaks, so that finding a leak differs from the tool failing
MARK = {"green": "🟢 Green", "orange": "🟠 Orange", "red": "🔴 Red", "black": "⚫ Black", "untested": "⚪ Not tested"}
WORST = ["green", "orange", "red", "black"]

Result = collections.namedtuple("Result", "number name status detail")

# package lists that npm audit and pip-audit do not read
OTHER_LISTS = ("go.mod", "Cargo.lock", "Gemfile.lock", "composer.lock", "poetry.lock", "uv.lock", "Pipfile.lock",
               "yarn.lock", "pnpm-lock.yaml", "pom.xml")


def run(command, cwd=None):
    """Run a tool. Returns (exit code, output), or (None, reason) when it could not run."""
    if not shutil.which(command[0]):
        return None, "%s is not installed" % command[0]
    try:
        done = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "%s could not run (%s)" % (command[0], type(e).__name__)
    return done.returncode, done.stdout


# ---- leaked keys

def gitleaks(mode, target, number, name):
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, "report.json")
        code, out = run(["gitleaks", mode, "--redact", "--no-banner", "--exit-code", str(LEAKS_FOUND),
                         "--report-format", "json", "--report-path", report, str(target)])
        if code is None:
            return Result(number, name, "untested", out)
        if code not in (0, LEAKS_FOUND):
            return Result(number, name, "untested", "gitleaks failed. Version 8.19 or newer is needed")
        if code == 0:
            return Result(number, name, "green", "No known key formats found")
        try:
            with open(report, encoding="utf-8") as f:
                found = json.load(f)
        except (OSError, ValueError):
            found = []
    places = sorted({"%s:%s" % (os.path.basename(str(x.get("File", "?"))) if mode == "dir" else x.get("File", "?"),
                               x.get("StartLine", "?")) for x in found})
    more = " and %d more" % (len(places) - 3) if len(places) > 3 else ""
    return Result(number, name, "black",
                  "Possible secrets: %s%s. Revoke real ones first" % (", ".join(places[:3]) or "see gitleaks", more))


def scan_history(project):
    number, name = 8, "Git history clean"
    code, out = run(["git", "-C", str(project), "rev-parse", "--is-shallow-repository"])
    if code != 0:
        return Result(number, name, "untested", out if code is None else "Not a git repository")
    result = gitleaks("git", project, number, name)
    if result.status == "green" and out.strip() == "true":
        return Result(number, name, "orange", "Shallow copy: only part of the history was scanned")
    return result


def scan_build(folder):
    number, name = 1, "API keys hidden"
    if not folder:
        return Result(number, name, "untested", "Add --build with your built app's folder")
    if not os.path.isdir(str(folder)) or not any(files for _, _, files in os.walk(str(folder))):
        return Result(number, name, "untested", "Build folder is missing or empty")
    return gitleaks("dir", folder, number, name)


# ---- vulnerable packages

def npm_audit(project):
    code, out = run(["npm", "audit", "--omit=dev", "--json"], cwd=str(project))
    if code is None:
        return "untested", out
    try:
        v = json.loads(out)["metadata"]["vulnerabilities"]
        serious = v.get("high", 0) + v.get("critical", 0)
        minor = v.get("moderate", 0) + v.get("low", 0)
    except (ValueError, KeyError, TypeError, AttributeError):
        return "untested", "npm audit gave no result"
    if serious:
        return "red", "npm: %d high or critical" % serious
    if minor:
        return "orange", "npm: %d low or moderate" % minor
    return "green", "npm: none known"


def pip_audit(project):
    # --no-deps and --disable-pip: read the pinned list only, never install or build anything from it
    code, out = run(["pip-audit", "-r", "requirements.txt", "--no-deps", "--disable-pip", "--format", "json"],
                    cwd=str(project))
    if code is None:
        return "untested", out
    try:
        bad = sorted(d["name"] for d in json.loads(out)["dependencies"] if d.get("vulns"))
    except (ValueError, KeyError, TypeError, AttributeError):
        return "untested", "pip-audit gave no result. Every line in requirements.txt needs an exact version"
    if bad:
        return "red", "Python: known holes in %s (severity not reported)" % ", ".join(bad[:4])
    return "green", "Python: none known"


def osv_scan(project):
    code, out = run(["osv-scanner", "scan", "source", "-r", str(project)])
    if code == 0:
        return "green", "osv-scanner: none known"
    if code == 1:
        return "red", "osv-scanner found known holes. Run it directly to see them"
    return "untested", out if code is None else "osv-scanner found nothing it could read"


def scan_dependencies(project):
    number, name = 15, "Dependencies updated"
    has = lambda f: os.path.isfile(os.path.join(str(project), f))
    parts = []
    if has("package-lock.json") or has("npm-shrinkwrap.json"):
        parts.append(npm_audit(project))
    if has("requirements.txt"):
        parts.append(pip_audit(project))
    if not parts or any(has(f) for f in OTHER_LISTS):
        parts.append(osv_scan(project))
    tested = [status for status, _ in parts if status != "untested"]
    status = max(tested, key=WORST.index) if tested else "untested"
    if status == "green" and len(tested) < len(parts):
        status = "orange"  # part of the project was not looked at
    return Result(number, name, status, ". ".join(detail for _, detail in parts))


# ---- security headers

def grade_headers(url, headers):
    number, name = 21, "Security headers"
    got = {k.lower(): v for k, v in headers.items()}
    if not url.lower().startswith("https://"):
        return Result(number, name, "red", "The site is not served over HTTPS")
    smaller = [h for h in ("strict-transport-security", "x-content-type-options", "referrer-policy") if h not in got]
    if "content-security-policy" not in got:
        if "content-security-policy-report-only" not in got:
            return Result(number, name, "red", "Missing: " + ", ".join(["content-security-policy"] + smaller))
        smaller.insert(0, "an enforced content-security-policy (it only reports)")
    if smaller:
        return Result(number, name, "orange", "Missing: " + ", ".join(smaller))
    return Result(number, name, "green", "Main headers present. Their strength was not graded")


def scan_headers(url):
    number, name = 21, "Security headers"
    if not url:
        return Result(number, name, "untested", "Add --url with your live address")
    if not url.lower().startswith(("https://", "http://")):
        return Result(number, name, "untested", "The address must start with https://")
    request = urllib.request.Request(url, headers={"User-Agent": "shiplist-scan"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return grade_headers(response.geturl(), response.headers)
    except (urllib.error.URLError, OSError, ValueError) as e:
        reason = getattr(e, "code", None) or getattr(e, "reason", None) or type(e).__name__
        return Result(number, name, "untested", "Could not load the page (%s)" % reason)


def main(argv=None):
    parser = argparse.ArgumentParser(description="shiplist scan. Only test what you own or may test.")
    parser.add_argument("project", nargs="?", default=".", help="project folder (default: this one)")
    parser.add_argument("--url", help="live address, for the security headers")
    parser.add_argument("--build", help="folder holding the built app that visitors download")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.project):
        parser.error("no such folder: " + args.project)

    results = [scan_build(args.build), scan_history(args.project),
               scan_dependencies(args.project), scan_headers(args.url)]

    print("## shiplist scan\n")
    print("| # | Touch-point | Status | What was found |\n|---|---|---|---|")
    for r in results:
        print("| %d | %s | %s | %s |" % (r.number, r.name, MARK[r.status], r.detail.replace("|", "/")))
    print("\nNot tested is not a pass. A Green means these tools found nothing, not that nothing is there.")

    if any(r.status in ("red", "black") for r in results):
        return 1
    return 2 if all(r.status == "untested" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
