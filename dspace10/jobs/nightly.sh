#!/bin/bash
# Runs every night at 01:00 Addis Ababa time. "nightly.sh now" runs it once.
D=/dspace/bin/dspace
run() {
  echo "== $(date '+%F %T') start"
  $D filter-media -q            # text of new files for full-text search, and thumbnails
  $D index-discovery            # search index
  $D oai import                 # feed for other repositories
  $D cleanup                    # files of deleted records
  $D generate-sitemaps          # sitemap for search engines (shared with the website container)
  echo "== $(date '+%F %T') end"
}
[ "$1" = now ] && { run; exit; }
# Looks at the clock every minute: a plain long sleep stops counting while the PC sleeps. A missed night is made up on waking.
while true; do
  if [ "$(date +%H)" -ge 1 ] && [ "$(cat /tmp/last-night 2> /dev/null)" != "$(date +%F)" ]; then run; date +%F > /tmp/last-night; fi
  sleep 60
done
