#!/usr/bin/env python3
"""Is the site up? Loads a page and looks for words that only the real page has.

    python3 uptime.py ADDRESS "words that must be on the page"

Prints "up" and exits 0, or says why it is down and exits 1. A bad answer is tried
again a few times first, so one hiccup does not raise an alarm.
"""
import argparse
import socket
import sys
import time
import urllib.error
import urllib.request


def look(address, words, timeout):
    """None if the page is fine, otherwise a short reason."""
    request = urllib.request.Request(address, headers={"User-Agent": "shiplist-uptime"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as page:
            body = page.read(500_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return "answered with status %d" % e.code
    except (socket.timeout, TimeoutError):
        return "did not answer within %g seconds" % timeout
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            return "did not answer within %g seconds" % timeout
        return "could not connect (%s)" % type(e.reason).__name__
    except OSError as e:
        return "could not connect (%s)" % type(e).__name__
    return None if words in body else "answered, but without the expected words"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Is the site up?")
    parser.add_argument("address")
    parser.add_argument("words")
    parser.add_argument("--tries", type=int, default=3)
    parser.add_argument("--wait", type=float, default=20, help="seconds between tries")
    parser.add_argument("--timeout", type=float, default=15)
    args = parser.parse_args(argv)
    if not args.address.startswith(("http://", "https://")):
        print("The address must start with http:// or https://")
        return 2
    reason = None
    for attempt in range(args.tries):
        reason = look(args.address, args.words, args.timeout)
        if reason is None:
            print("up")
            return 0
        if attempt < args.tries - 1:
            time.sleep(args.wait)
    print("%s %s, after %d tries" % (args.address, reason, args.tries))
    return 1


if __name__ == "__main__":
    sys.exit(main())
