"""The game's current live patch, from the Steam announcements of Dead by Daylight (public feed, no key needed).

Otzdarva's ratings and builds are for the patch his site was last updated for, which can lag the game by a few days: this step tells you
which patch the game is on, so the pages can show both.
"""
import json
import re
import time
import urllib.request

from .. import paths
from . import verify

FEED = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=381210&count=60&maxlength=0"
VERSION = re.compile(r"^\s*(\d+\.\d+\.\d+[a-z]?)(?![A-Za-z0-9])")


def pick(items):
    """(version, title, date) of the newest live patch announcement: a title that starts with a version number and is not a PTB."""
    best = None
    for n in items:
        m = VERSION.match(n["title"])
        if m and "PTB" not in n["title"].upper() and (best is None or n["date"] > best[2]):
            best = (m.group(1), n["title"].strip(), n["date"])
    if not best:
        raise RuntimeError("no live patch found in the Steam announcements")
    return best


HEADING = r"\[p\]\s*\[b\]([^\[\]]{2,60})\[/b\]\s*\[/p\]|\[h[1-4]\](.*?)\[/h[1-4]\]"
ITEM = r"\[\*\]\s*\[p\](.*?)\[/p\]"


def changes_of(contents):
    """[[what, [change, ...]]] of a patch note: its headings and the list items under each (the comments around them are left out)."""
    plain = lambda s: " ".join(re.sub(r"\[/?(?:\*|[a-z0-9]+)(?:=[^\]]*)?\]", "", s).split())
    out = []
    for m in re.finditer(ITEM + "|" + HEADING, contents, re.S):
        if m.group(1) is not None:
            if not out:
                out.append(["Changes", []])
            out[-1][1].append(plain(m.group(1)))
        else:
            out.append([plain(m.group(2) or m.group(3)), []])
    return [s for s in out if s[1]]


def hotfix(items):
    """The newest update without a version number released after the live patch ("Live Balance Update | December 10, 2026": changed on
    the game's servers, no download), as {"title", "date", "changes"}; None if there is none."""
    since = pick(items)[2]
    found = [n for n in items if n.get("feedname") == "steam_community_announcements" and n["date"] > since
             and not VERSION.match(n["title"]) and "PTB" not in n["title"].upper()
             and ("patchnotes" in (n.get("tags") or []) or "balance update" in n["title"].lower())]
    if not found:
        return None
    n = max(found, key=lambda x: x["date"])
    return {"title": n["title"].strip(), "date": n["date"], "changes": changes_of(n.get("contents", ""))}


def feed():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf8", "replace"))["appnews"]["newsitems"]


def latest():
    return pick(feed())


def main(log=print):
    items = feed()
    version, title, date = pick(items)
    new, later, fix = verify.announced(items, version), verify.upcoming(items, version), hotfix(items)
    paths.ensure()
    paths.PATCH.write_text(json.dumps({"live": version, "title": title, "date": date, "fetched": int(time.time()), "new": new, "upcoming": later, "hotfix": fix}), encoding="utf8")
    log(f"Game patch: {version} ({title}, {time.strftime('%Y-%m-%d', time.localtime(date))})")
    if fix:
        log(f"Since then: {fix['title']} ({', '.join(what for what, _ in fix['changes']) or 'see the patch notes'})")
    if new:
        log("Announced in the patch notes: " + ", ".join(f"{k.lower()} {n}" for k, n in new))
    if later:
        log("Left out, only on the PTB for now: " + ", ".join(f"{k.lower()} {n}" for k, n in later))
    return version


def load():
    try:
        return json.loads(paths.PATCH.read_text(encoding="utf8"))
    except Exception:
        return None
