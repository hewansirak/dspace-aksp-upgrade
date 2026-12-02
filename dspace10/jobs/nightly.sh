#!/bin/bash
# Runs every night at 01:00 Addis Ababa time. "nightly.sh now" runs it once.
D=/dspace/bin/dspace
run() {
  echo "== $(date '+%F %T') start"
  $D filter-media -q            # text of new files for full-text search, and thumbnails
  $D index-discovery            # search index
  $D oai import                 # feed for other repositories
  $D cleanup                    # files of deleted records
  echo "== $(date '+%F %T') end"
}
[ "$1" = now ] && { run; exit; }
while true; do
  t=$(date -d 'today 01:00' +%s); n=$(date +%s); [ "$t" -le "$n" ] && t=$(date -d 'tomorrow 01:00' +%s)
  sleep $((t - n)); run
done
