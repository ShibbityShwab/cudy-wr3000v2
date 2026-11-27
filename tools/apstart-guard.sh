#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# apstart-guard.sh - ensure exactly ONE hostapd instance on the box and a clean
# AP interface state, then start it with the run log captured. Run ON THE BOX.
#
#   sh /root/apstart-guard.sh start [conf]
#   sh /root/apstart-guard.sh stop
#   sh /root/apstart-guard.sh status
#
# Why: repeated hostapd starts (manual or by an old -B) stack daemons that fight
# over wlan0 and wedge the driver's AP state ("Unable to setup interface").
# This guard kills every hostapd, recreates the AP interface once, starts ONE
# hostapd with -f /var/log/hostapd-ap.log, and verifies it reached AP-ENABLED.

CONF=${2:-/etc/hi5622/hostapd-open-ax.conf}
PIDF=/var/run/hi5622-hostapd.pid
LOG=/var/log/hostapd-ap.log

/etc/init.d/wpad stop 2>/dev/null
    wifi down 2>/dev/null
    sleep 1
    stop_all() {
    for p in $(pidof hostapd 2>/dev/null); do kill "$p" 2>/dev/null; done
    sleep 2
    for p in $(pidof hostapd 2>/dev/null); do kill -9 "$p" 2>/dev/null; done
    sleep 1
    n=$(pidof hostapd 2>/dev/null | wc -w)
    echo "hostapd instances after stop: $n"
    [ "$n" = "0" ]
}

case "$1" in
start)
    stop_all || { echo "FAIL: hostapd will not die"; exit 1; }
    ip link set wlan0 down 2>/dev/null
    iw dev wlan0 del 2>/dev/null
    sleep 1
    iw reg set US 2>/dev/null
    iw phy phy0 interface add wlan0 type __ap || { echo "FAIL: interface add"; exit 1; }
    sleep 1
    ip link set wlan0 up
    sleep 1
    # the C2 context create MUST follow the interface add and precede the AP start
    D=/sys/bus/pci/devices/0000:00:00.0
    if [ -w "$D/h2d_ctx_create" ]; then
        echo 1 > "$D/h2d_ctx_create" 2>/dev/null || echo "note: h2d_ctx_create write refused"
        echo 1 > "$D/h2d_txq_sync72" 2>/dev/null || echo "note: h2d_txq_sync72 write refused"
        sleep 2
    fi
    : > "$LOG"
    /usr/sbin/hostapd -B -t -f "$LOG" -P "$PIDF" "$CONF"
    sleep 5
    n=$(pidof hostapd 2>/dev/null | wc -w)
    APUP=0
    iw dev wlan0 info 2>/dev/null | grep -q "type AP" && APUP=1
    grep -q "AP-ENABLED" "$LOG" 2>/dev/null && APUP=1
    if [ "$n" = "1" ] && [ "$APUP" = "1" ]; then
        echo "PASS: one hostapd, the AP is up (interface + scan verifiable)"
        exit 0
    fi
    echo "FAIL: instances=$n; log tail:"
    tail -6 "$LOG" 2>/dev/null
    echo "(a wedged driver AP state needs a fresh boot - do NOT retry the start loop)"
    exit 1
    ;;
stop)
    stop_all
    ;;
status)
    echo "instances: $(pidof hostapd 2>/dev/null | wc -w)"
    ip addr show wlan0 2>/dev/null | head -3
    grep -E "AP-ENABLED|AP-DISABLED|authenticated|associated|STA" "$LOG" 2>/dev/null | tail -6
    ;;
*)
    echo "usage: $0 start|stop|status [conf]"
    exit 2
    ;;
esac
