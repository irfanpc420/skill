#!/system/bin/sh
# Talks only to the supplied virtual counter after a lab kernel exposes it.
set -eu
node=/sys/bus/platform/devices/irfan_pulse
if [ ! -r "$node/count" ] || [ ! -w "$node/pulse" ]; then
    echo 'Virtual driver absent or unavailable. No change.'
    exit 1
fi
before=$(cat "$node/count")
case "$before" in ''|*[!0-9]*) echo 'Invalid counter'; exit 1 ;; esac
printf '1\n' > "$node/pulse"
after=$(cat "$node/count")
printf 'Virtual pulse count: %s -> %s\n' "$before" "$after"
[ "$after" = "$((before + 1))" ] || { echo 'Unexpected count. Check concurrent writers.'; exit 1; }
