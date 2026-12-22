#!/system/bin/sh
# Only change an existing explicit 0 or 1 on the current Android user.
set -eu
uid=$(am get-current-user)
case "$uid" in ''|*[!0-9]*) echo 'Cannot identify Android user'; exit 1 ;; esac
read_flag() { settings --user "$uid" get system show_touches; }
old=$(read_flag)
case "$old" in
    0) next=1 ;;
    1) next=0 ;;
    *) echo 'No explicit 0 or 1. Set Show taps in Developer options first.'; exit 1 ;;
esac
printf 'Show taps: old=%s requested=%s\n' "$old" "$next"
[ "$(am get-current-user)" = "$uid" ] && [ "$(read_flag)" = "$old" ] || {
    echo 'User or setting changed. Cancelled.'
    exit 1
}
settings --user "$uid" put system show_touches "$next" || {
    echo 'Write failed. Check Show taps in Developer options.'
    exit 1
}
[ "$(read_flag)" = "$next" ] || {
    echo 'Readback mismatch. Check the old value above and restore it manually.'
    exit 1
}
echo 'Verified. To restore, set Show taps to the old value in Developer options.'
