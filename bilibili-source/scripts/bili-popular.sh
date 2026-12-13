#!/usr/bin/env bash
# bili-popular.sh — Fetch the top-N videos from Bilibili's official popular feed
# (x/web-interface/popular), then resolve each to full real stats via bili-fetch.sh.
#
# IMPORTANT scope note: this is B站官方「热门」feed, NOT "播放量昨日增量榜".
# The public API exposes cumulative view counts only — there is no per-day
# view-delta endpoint. Do not describe these numbers as "昨天播放量" or as a
# pure view-count ranking; the feed is an editorial/composite popularity list.
#
# Usage: bili-popular.sh [N]      # N = 1..50, default 10
# Deps: curl, python (reuses bili-json.py and bili-fetch.sh).
# Output: ONE JSON object to stdout: { source, fetched_at, note, items:[...] }
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
n="${1:-10}"
case "$n" in
  ''|*[!0-9]*) echo "usage: bili-popular.sh [N]  (N=1..50)" >&2; exit 2;;
esac
if [ "$n" -lt 1 ] || [ "$n" -gt 50 ]; then
  echo "ERROR: N must be 1..50" >&2; exit 2
fi

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
bili_curl() {
  env -u http_proxy -u https_proxy -u all_proxy -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY \
    curl -fsSL --max-time 20 --retry 3 --retry-delay 1 --retry-all-errors \
      -H "User-Agent: $UA" -H "Referer: https://www.bilibili.com" "$@"
}

ts=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
raw=$(bili_curl "https://api.bilibili.com/x/web-interface/popular?ps=$n&pn=1") \
  || { echo "ERROR: popular feed request failed — proxy or network?" >&2; exit 1; }

code=$(printf '%s' "$raw" | python "$here/bili-json.py" code)
if [ "$code" != "0" ]; then
  msg=$(printf '%s' "$raw" | python "$here/bili-json.py" message)
  echo "ERROR: popular API code=$code msg=$msg" >&2
  exit 1
fi

# Pull the ordered bvid list from the feed (first N in feed order).
bvids=$(printf '%s' "$raw" | python -c "
import sys,json
d=json.load(sys.stdin)
for v in (d.get('data',{}).get('list') or [])[:int(sys.argv[1])]:
    b=v.get('bvid')
    if b: print(b)
" "$n")

# Resolve each bvid to full real stats; keep feed rank order.
items='[]'
rank=0
while IFS= read -r bvid; do
  [ -z "$bvid" ] && continue
  rank=$((rank+1))
  detail=$("$here/bili-fetch.sh" "$bvid" 2>/dev/null) || {
    echo "WARN: bili-fetch failed for $bvid (rank $rank) — skipping" >&2
    continue
  }
  items=$(printf '%s' "$items" | python -c "
import sys,json
items=json.load(sys.stdin)
detail=json.loads(sys.argv[1])
items.append({'rank': int(sys.argv[2]), **detail})
print(json.dumps(items, ensure_ascii=False))
" "$detail" "$rank")
done <<< "$bvids"

aggregated=$(printf '%s' "$items" | python -c "
import sys,json
items=json.load(sys.stdin)
# Re-rank by cumulative view count (descending); keep original feed position.
items.sort(key=lambda x: (x.get('stat',{}).get('view') or 0), reverse=True)
for i,it in enumerate(items,1):
    it['feed_rank'] = it.get('rank')
    it['rank'] = i
out={
  'source': 'https://api.bilibili.com/x/web-interface/popular',
  'fetched_at': sys.argv[1],
  'note': 'B站官方热门feed前N,按累计播放量降序重排; 播放量为累计快照,非昨日增量,非全站纯播放量排行榜.',
  'count': len(items),
  'items': items,
}
print(json.dumps(out, ensure_ascii=False))
" "$ts")

# Persist list membership + per-video snapshots (the latter already written by
# each bili-fetch.sh call above). A DB failure aborts the call.
printf '%s' "$aggregated" | python "$here/bili-db.py" popular

printf '%s\n' "$aggregated"
