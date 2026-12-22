#!/system/bin/sh
# A single user-triggered snapshot. No files written.
read_number() {
    if [ ! -r "$1" ]; then printf '%s\n' unknown; return; fi
    value=$(cat "$1" 2>/dev/null) || { printf '%s\n' unknown; return; }
    case "$value" in
        ''|*[!0-9]*) printf '%s\n' unknown ;;
        *) printf '%s\n' "$value" ;;
    esac
}
printf 'kernel=%s\n' "$(uname -r)"
printf 'arch=%s\n' "$(uname -m)"
printf 'battery_percent=%s\n' "$(read_number /sys/class/power_supply/battery/capacity)"
printf 'battery_temp_tenths_c_if_standard=%s\n' "$(read_number /sys/class/power_supply/battery/temp)"
printf 'virtual_pulses=%s\n' "$(read_number /sys/bus/platform/devices/irfan_pulse/count)"
if [ -r /proc/meminfo ]; then
    awk '/^(MemAvailable|SwapTotal|SwapFree):/ {print $1, $2, $3}' /proc/meminfo
fi
for policy in /sys/devices/system/cpu/cpufreq/policy*; do
    [ -d "$policy" ] || continue
    printf '%s_current_khz=%s\n' "${policy##*/}" "$(read_number "$policy/scaling_cur_freq")"
done
exit 0
