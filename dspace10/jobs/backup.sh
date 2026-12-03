#!/bin/bash
# Runs every night at 03:00 Addis Ababa time. "backup.sh now" runs it once.
# A backup only counts when the database dump can be read back and every file has a checksum.
run() {
  d=/backup/$(date +%F_%H%M); mkdir -p "$d.part" || return 1
  pg_dump -Fc -d dspace -f "$d.part/database.dump" &&
  pg_restore -l "$d.part/database.dump" > /dev/null &&
  tar -cf "$d.part/files.tar" -C /assetstore . &&
  (cd "$d.part" && sha256sum database.dump files.tar > SHA256SUMS && sha256sum -c --quiet SHA256SUMS) &&
  mv "$d.part" "$d" && echo "$(date '+%F %T') backup OK: $d ($(du -sh "$d" | cut -f1))" || { echo "$(date '+%F %T') BACKUP FAILED: $d.part"; return 1; }
  ls -d /backup/20??-??-??_???? | sort | head -n -7 | while read -r old; do rm -rf "${old:?}"; done
}
[ "$1" = now ] && { run; exit; }
# Looks at the clock every minute: a plain long sleep stops counting while the PC sleeps. A missed night is made up on waking.
while true; do
  if [ "$(date +%H)" -ge 3 ] && ! ls -d /backup/"$(date +%F)"_???? > /dev/null 2>&1; then run || sleep 3600; fi
  sleep 60
done
