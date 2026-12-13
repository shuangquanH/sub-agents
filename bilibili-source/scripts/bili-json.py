#!/usr/bin/env python3
"""bili-json.py — minimal JSON helper for the bilibili-source shell scripts.

Replaces the jq dependency using the Python interpreter the project already
requires. Reads one JSON object from stdin and prints the requested result to
stdout; assertions exit 0 (pass) / 1 (fail) so shell `&& ... || ...` works.

Subcommands:
  code                  print .code (or "null")
  message               print .message (or "?")
  bvid                  print .bvid (or empty)
  cid <index>           print .pages[<index>].cid (or empty)
  fetch <iso-ts>        reshape raw view/detail JSON into compact fetch output
  assert <check> [arg]  shape assertion (see CHECKS below)
  subtitle-len          print anonymous subtitle count; exit 1 if shape invalid
  fav-tsv               print "<code>\t<list-count>" for fav list-all
"""
import datetime
import json
import sys


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def read_json():
    try:
        return json.load(sys.stdin)
    except Exception as exc:  # noqa: BLE001 - degrade to a clear shell-visible error
        fail(f"bili-json.py: invalid JSON on stdin: {exc}")


def dig(obj, dotted):
    """Walk a dotted path; return None on any missing/non-dict step."""
    current = obj
    for key in dotted.split("."):
        if not key:
            continue
        if not isinstance(current, dict):
            return None
        current = current.get(key)
        if current is None:
            return None
    return current


def cmd_code():
    print(json.dumps(read_json().get("code")))


def cmd_message():
    message = read_json().get("message")
    print(message if message else "?")


def cmd_bvid():
    value = read_json().get("bvid")
    if value is not None:
        print(value)


def cmd_cid(index):
    pages = read_json().get("pages") or []
    try:
        i = int(index)
    except (TypeError, ValueError):
        return
    if 0 <= i < len(pages) and isinstance(pages[i], dict):
        value = pages[i].get("cid")
        if value is not None:
            print(value)


def cmd_fetch(timestamp):
    response = read_json()
    data = response.get("data") or {}
    view = data.get("View") or {}
    card = (data.get("Card") or {}).get("card") or {}
    stat = view.get("stat") or {}
    owner = view.get("owner") or {}

    tags = [
        tag.get("tag_name")
        for tag in (data.get("Tags") or [])
        if isinstance(tag, dict)
    ]
    pages = [
        {
            "cid": page.get("cid"),
            "page": page.get("page"),
            "part": page.get("part"),
            "duration": page.get("duration"),
        }
        for page in (view.get("pages") or [])
        if isinstance(page, dict)
    ]

    try:
        pubdate = datetime.datetime.fromtimestamp(
            view["pubdate"], datetime.timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (KeyError, TypeError, ValueError, OSError, OverflowError):
        pubdate = None

    out = {
        "bvid": view.get("bvid"),
        "aid": view.get("aid"),
        "fetched_at": timestamp,
        "url": f"https://www.bilibili.com/video/{view.get('bvid')}",
        "title": view.get("title"),
        "up": {
            "name": owner.get("name"),
            "mid": owner.get("mid"),
            "fans": card.get("fans"),
        },
        "pubdate": pubdate,
        "tname": view.get("tname"),
        "tags": tags,
        "videos": view.get("videos"),
        "duration_s": view.get("duration"),
        "stat": {
            key: stat.get(key)
            for key in ("view", "like", "coin", "favorite", "share", "reply", "danmaku")
        },
        "pages": pages,
    }
    print(json.dumps(out, ensure_ascii=False))


def cmd_assert(args):
    """Assert a documented shape. Checks:
    bvid, num <path>, array <path>, pages-eq-videos, pages-gt <n>, bvid-eq <value>
    """
    if not args:
        fail("bili-json.py: assert needs a check name")
    data = read_json()
    name = args[0]
    passed = False

    if name == "bvid":
        passed = isinstance(data.get("bvid"), str) and data["bvid"].startswith("BV")
    elif name == "num":
        if len(args) < 2:
            fail("bili-json.py: assert num needs a path")
        value = dig(data, args[1])
        passed = isinstance(value, (int, float)) and not isinstance(value, bool)
    elif name == "array":
        if len(args) < 2:
            fail("bili-json.py: assert array needs a path")
        passed = isinstance(dig(data, args[1]), list)
    elif name == "pages-eq-videos":
        pages = data.get("pages")
        videos = data.get("videos")
        passed = isinstance(pages, list) and isinstance(videos, int) and len(pages) == videos
    elif name == "pages-gt":
        if len(args) < 2:
            fail("bili-json.py: assert pages-gt needs n")
        pages = data.get("pages")
        try:
            passed = isinstance(pages, list) and len(pages) > int(args[1])
        except ValueError:
            passed = False
    elif name == "bvid-eq":
        if len(args) < 2:
            fail("bili-json.py: assert bvid-eq needs a value")
        passed = data.get("bvid") == args[1]
    else:
        fail(f"bili-json.py: unknown assert check: {name}")

    sys.exit(0 if passed else 1)


def cmd_subtitle_len():
    data = read_json()
    subtitles = dig(data, "data.subtitle.subtitles")
    if data.get("code") != 0 or not isinstance(subtitles, list):
        sys.exit(1)
    print(len(subtitles))


def cmd_fav_tsv():
    data = read_json()
    code = data.get("code")
    listing = dig(data, "data.list")
    count = len(listing) if isinstance(listing, list) else 0
    print(f"{code if code is not None else 'ERR'}\t{count}")


def main():
    # Windows text stdout turns "\n" into "\r\n"; a trailing \r survives shell
    # command substitution and breaks string comparisons in the shell scripts.
    sys.stdout.reconfigure(newline="\n")
    if len(sys.argv) < 2:
        fail("bili-json.py: missing subcommand")
    command, rest = sys.argv[1], sys.argv[2:]
    handlers = {
        "code": lambda: cmd_code(),
        "message": lambda: cmd_message(),
        "bvid": lambda: cmd_bvid(),
        "cid": lambda: cmd_cid(rest[0] if rest else "0"),
        "fetch": lambda: cmd_fetch(rest[0] if rest else ""),
        "assert": lambda: cmd_assert(rest),
        "subtitle-len": lambda: cmd_subtitle_len(),
        "fav-tsv": lambda: cmd_fav_tsv(),
    }
    handler = handlers.get(command)
    if handler is None:
        fail(f"bili-json.py: unknown subcommand: {command}")
    handler()


if __name__ == "__main__":
    main()
