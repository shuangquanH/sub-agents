#!/usr/bin/env python3
"""bili-db.py — normalized SQLite store for bilibili-source generated data.

Tables:
  videos            one row per distinct bvid (identity/metadata, upserted)
  pages             per-part cid/page/part/duration (replaced on each fetch)
  stats_snapshots   time-series of engagement metrics per fetch (append-only)
  danmaku           raw danmaku text per cid (append-only)
  popular_lists     one row per popular-feed fetch
  popular_items     ranked items of each popular list
  selftest_runs     one row per selftest invocation

Usage (JSON on stdin unless noted):
  bili-db.py init
  bili-db.py fetch            < fetch.json
  bili-db.py popular          < popular.json
  bili-db.py danmaku <cid> [bvid]   < danmaku-lines.txt
  bili-db.py selftest <exit> <passed> <failed>   < raw-output.txt
  bili-db.py query "<SQL>"    # read-only convenience for humans/agent

Writes commit immediately. Any failure prints to stderr and exits 1 so the
calling script (which treats DB failure as fatal) aborts.
"""
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "bilibili.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos (
    bvid         TEXT PRIMARY KEY,
    aid          INTEGER,
    title        TEXT,
    url          TEXT,
    pubdate      TEXT,
    up_name      TEXT,
    up_mid       INTEGER,
    up_fans      INTEGER,
    tname        TEXT,
    videos       INTEGER,
    duration_s   INTEGER,
    tags         TEXT,
    first_seen   TEXT NOT NULL,
    last_seen    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pages (
    bvid    TEXT NOT NULL,
    cid     INTEGER NOT NULL,
    page    INTEGER NOT NULL,
    part    TEXT,
    duration INTEGER,
    PRIMARY KEY (bvid, page),
    FOREIGN KEY (bvid) REFERENCES videos(bvid)
);
CREATE TABLE IF NOT EXISTS stats_snapshots (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    bvid       TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    view       INTEGER,
    like       INTEGER,
    coin       INTEGER,
    favorite   INTEGER,
    share      INTEGER,
    reply      INTEGER,
    danmaku    INTEGER,
    FOREIGN KEY (bvid) REFERENCES videos(bvid)
);
CREATE INDEX IF NOT EXISTS idx_stats_bvid_time ON stats_snapshots(bvid, fetched_at);
CREATE TABLE IF NOT EXISTS danmaku (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cid        INTEGER NOT NULL,
    bvid       TEXT,
    fetched_at TEXT NOT NULL,
    text       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_danmaku_cid ON danmaku(cid);
CREATE TABLE IF NOT EXISTS popular_lists (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    fetched_at TEXT NOT NULL,
    source     TEXT,
    note       TEXT,
    count      INTEGER
);
CREATE TABLE IF NOT EXISTS popular_items (
    list_id    INTEGER NOT NULL,
    rank       INTEGER NOT NULL,
    feed_rank  INTEGER,
    bvid       TEXT NOT NULL,
    PRIMARY KEY (list_id, rank),
    FOREIGN KEY (list_id) REFERENCES popular_lists(id)
);
CREATE TABLE IF NOT EXISTS selftest_runs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    fetched_at TEXT NOT NULL,
    exit_code  INTEGER,
    passed     INTEGER,
    failed     INTEGER,
    raw_output TEXT
);
"""


def die(message):
    print(f"bili-db.py: {message}", file=sys.stderr)
    sys.exit(1)


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def read_json_stdin():
    try:
        return json.load(sys.stdin)
    except Exception as exc:  # noqa: BLE001
        die(f"invalid JSON on stdin: {exc}")


def cmd_init():
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        print(f"initialized {DB_PATH}")
    finally:
        conn.close()


def store_video(conn, d, fetched_at):
    """Upsert a video + replace its pages + append one stats snapshot."""
    bvid = d.get("bvid")
    if not bvid:
        raise ValueError("fetch record missing bvid")
    up = d.get("up") or {}
    stat = d.get("stat") or {}
    conn.execute(
        """INSERT INTO videos
           (bvid, aid, title, url, pubdate, up_name, up_mid, up_fans,
            tname, videos, duration_s, tags, first_seen, last_seen)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(bvid) DO UPDATE SET
            title=excluded.title, url=excluded.url, pubdate=excluded.pubdate,
            up_name=excluded.up_name, up_mid=excluded.up_mid,
            up_fans=excluded.up_fans, tname=excluded.tname,
            videos=excluded.videos, duration_s=excluded.duration_s,
            tags=excluded.tags, last_seen=excluded.last_seen""",
        (
            bvid, d.get("aid"), d.get("title"), d.get("url"), d.get("pubdate"),
            up.get("name"), up.get("mid"), up.get("fans"), d.get("tname"),
            d.get("videos"), d.get("duration_s"),
            json.dumps(d.get("tags") or [], ensure_ascii=False),
            fetched_at, fetched_at,
        ),
    )
    conn.execute("DELETE FROM pages WHERE bvid=?", (bvid,))
    for page in d.get("pages") or []:
        conn.execute(
            "INSERT INTO pages (bvid, cid, page, part, duration) VALUES (?,?,?,?,?)",
            (bvid, page.get("cid"), page.get("page"), page.get("part"), page.get("duration")),
        )
    conn.execute(
        """INSERT INTO stats_snapshots
           (bvid, fetched_at, view, like, coin, favorite, share, reply, danmaku)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            bvid, fetched_at, stat.get("view"), stat.get("like"), stat.get("coin"),
            stat.get("favorite"), stat.get("share"), stat.get("reply"), stat.get("danmaku"),
        ),
    )


def cmd_fetch():
    d = read_json_stdin()
    conn = connect()
    try:
        store_video(conn, d, d.get("fetched_at") or now_utc())
        conn.commit()
    except Exception as exc:  # noqa: BLE001
        die(f"fetch write failed: {exc}")
    finally:
        conn.close()


def cmd_popular():
    payload = read_json_stdin()
    fetched_at = payload.get("fetched_at") or now_utc()
    conn = connect()
    try:
        cur = conn.execute(
            "INSERT INTO popular_lists (fetched_at, source, note, count) VALUES (?,?,?,?)",
            (fetched_at, payload.get("source"), payload.get("note"), payload.get("count")),
        )
        list_id = cur.lastrowid
        for item in payload.get("items") or []:
            # Per-video video/stats snapshots are already written by bili-fetch.sh
            # (called once per item inside bili-popular.sh). Record only the list
            # membership here to avoid duplicate stats_snapshots rows.
            conn.execute(
                "INSERT INTO popular_items (list_id, rank, feed_rank, bvid) VALUES (?,?,?,?)",
                (list_id, item.get("rank"), item.get("feed_rank"), item.get("bvid")),
            )
        conn.commit()
    except Exception as exc:  # noqa: BLE001
        die(f"popular write failed: {exc}")
    finally:
        conn.close()


def cmd_danmaku(args):
    if not args:
        die("danmaku needs <cid> [bvid]")
    try:
        cid = int(args[0])
    except ValueError:
        die(f"invalid cid: {args[0]}")
    bvid = args[1] if len(args) > 1 else None
    lines = [line.rstrip("\r") for line in sys.stdin if line.strip()]
    fetched_at = now_utc()
    conn = connect()
    try:
        conn.executemany(
            "INSERT INTO danmaku (cid, bvid, fetched_at, text) VALUES (?,?,?,?)",
            [(cid, bvid, fetched_at, line) for line in lines],
        )
        conn.commit()
    except Exception as exc:  # noqa: BLE001
        die(f"danmaku write failed: {exc}")
    finally:
        conn.close()


def cmd_selftest(args):
    if len(args) < 3:
        die("selftest needs <exit> <passed> <failed>")
    try:
        exit_code, passed, failed = int(args[0]), int(args[1]), int(args[2])
    except ValueError:
        die("selftest args must be integers")
    raw = sys.stdin.read()
    conn = connect()
    try:
        conn.execute(
            """INSERT INTO selftest_runs
               (fetched_at, exit_code, passed, failed, raw_output) VALUES (?,?,?,?,?)""",
            (now_utc(), exit_code, passed, failed, raw),
        )
        conn.commit()
    except Exception as exc:  # noqa: BLE001
        die(f"selftest write failed: {exc}")
    finally:
        conn.close()


def cmd_query(args):
    if not args:
        die("query needs a SQL string")
    sql = " ".join(args)
    if not sql.lstrip().lower().startswith("select"):
        die("query only allows SELECT")
    conn = connect()
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql).fetchall()
        for row in rows:
            print(json.dumps(dict(row), ensure_ascii=False, default=str))
    except Exception as exc:  # noqa: BLE001
        die(f"query failed: {exc}")
    finally:
        conn.close()


def main():
    if len(sys.argv) < 2:
        die("missing subcommand")
    command, rest = sys.argv[1], sys.argv[2:]
    handlers = {
        "init": lambda: cmd_init(),
        "fetch": lambda: cmd_fetch(),
        "popular": lambda: cmd_popular(),
        "danmaku": lambda: cmd_danmaku(rest),
        "selftest": lambda: cmd_selftest(rest),
        "query": lambda: cmd_query(rest),
    }
    handler = handlers.get(command)
    if handler is None:
        die(f"unknown subcommand: {command}")
    handler()


if __name__ == "__main__":
    main()
