#!/usr/bin/env python3
"""Read-only update check against the latest GitHub release.

This module NEVER downloads or installs anything. It only asks GitHub
for the latest published release (one small JSON GET), compares its
version with the running version, and reports the release page URL so
the user can decide. Any network or parsing failure is reported
honestly as ``status: "unknown"`` -- it never raises into the UI and
never pretends the software is up to date when it could not check.
"""
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

REPO = "LunarstrikeQC/pokemon-showdown-forge"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases"
# Single source of truth: src/version.py (package.json kept in sync by test).
try:
    from version import VERSION as _FALLBACK_VERSION, user_agent
except ImportError:
    import sys as _sys; _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from version import VERSION as _FALLBACK_VERSION, user_agent
UA = user_agent("update-check, read-only")


def current_version():
    """Running version from package.json when present, else the fallback."""
    for candidate in (Path(__file__).resolve().parent.parent / "package.json",
                      Path(__file__).resolve().parent / "package.json"):
        try:
            version = json.loads(candidate.read_text(encoding="utf-8")).get("version")
            if version:
                return str(version)
        except Exception:
            continue
    return _FALLBACK_VERSION


def parse_version(text):
    """'v1.2.3' / '1.2' / '1.2.3-beta.1' -> comparable tuple, or None.

    A pre-release suffix sorts BEFORE the plain release (1.0.0-beta < 1.0.0),
    matching semver. Non-numeric garbage returns None instead of guessing.
    """
    if not text:
        return None
    m = re.match(r"^\s*v?(\d+(?:\.\d+)*)(?:-([0-9A-Za-z.-]+))?\s*$", str(text))
    if not m:
        return None
    numbers = tuple(int(p) for p in m.group(1).split("."))
    numbers = numbers + (0,) * max(0, 3 - len(numbers))
    pre = m.group(2)
    # (numbers, 1) for a release > (numbers, 0, parts) for a pre-release.
    if pre is None:
        return (numbers, 1, ())
    parts = tuple((0, int(p), "") if p.isdigit() else (1, 0, p)
                  for p in pre.split("."))
    return (numbers, 0, parts)


def compare_versions(current, latest):
    """-1 current<latest, 0 equal, 1 current>latest, None if unparsable."""
    a, b = parse_version(current), parse_version(latest)
    if a is None or b is None:
        return None
    return (a > b) - (a < b)


def _default_fetch(url, timeout):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read()


def check_for_update(current=None, fetch=None, timeout=8):
    """Return a plain dict; never raises, never downloads an update.

    status: "update_available" | "up_to_date" | "ahead" | "unknown".
    "unknown" always carries a short honest ``reason`` (offline, HTTP
    error, unexpected payload...) and still gives the releases page.
    """
    current = str(current or current_version())
    result = {"current_version": current, "latest_version": None,
              "status": "unknown", "update_available": False,
              "release_url": RELEASES_PAGE, "release_name": None,
              "published_at": None, "reason": None,
              "auto_download": False}
    fetch = fetch or _default_fetch
    try:
        status, body = fetch(LATEST_RELEASE_API, timeout)
    except urllib.error.HTTPError as e:
        result["reason"] = f"GitHub answered HTTP {e.code}"
        return result
    except Exception as e:  # offline, DNS, timeout, TLS...
        result["reason"] = f"network check failed ({type(e).__name__})"
        return result
    if status != 200:
        result["reason"] = f"GitHub answered HTTP {status}"
        return result
    try:
        payload = json.loads(body)
        tag = payload["tag_name"]
    except Exception:
        result["reason"] = "unexpected answer from GitHub"
        return result
    latest = str(tag).lstrip("vV")
    cmp = compare_versions(current, latest)
    if cmp is None:
        result["reason"] = f"unparsable release tag: {tag!r}"
        return result
    result.update({
        "latest_version": latest,
        "release_url": payload.get("html_url") or RELEASES_PAGE,
        "release_name": payload.get("name"),
        "published_at": payload.get("published_at"),
    })
    if cmp < 0:
        result.update(status="update_available", update_available=True)
    elif cmp > 0:
        result.update(status="ahead")
    else:
        result.update(status="up_to_date")
    return result


def describe(result):
    """One honest human sentence (English; UI translates via its keys)."""
    cur, latest = result.get("current_version"), result.get("latest_version")
    status = result.get("status")
    if status == "update_available":
        return (f"Update available: {latest} (you run {cur}). "
                f"Nothing was downloaded. Release page: {result['release_url']}")
    if status == "up_to_date":
        return f"You run the latest release ({cur})."
    if status == "ahead":
        return (f"You run {cur}, newer than the latest published "
                f"release ({latest}).")
    return (f"Could not check for updates ({result.get('reason') or 'unknown'}). "
            f"You run {cur}; releases: {result['release_url']}")


if __name__ == "__main__":
    print(json.dumps(check_for_update(), ensure_ascii=False, indent=2))
