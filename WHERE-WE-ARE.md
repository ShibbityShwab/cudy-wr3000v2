# WHERE WE ARE (one screen)

**Updated:** 2026-12-13 23:30 +0700. Full-function lane (owner directive D374).

* **The goal:** a fully functioning latest-OpenWrt firmware with our own clean-room drivers - boots on the WR3000 v2, Ethernet/switch, Wi-Fi AP, WPA2 client, bidirectional data, sysupgrade/recovery.
* **Already true:** the box boots OpenWrt on our Linux 6.18.60 + `hi5622_wifi` driver; the AP serves WPA2 and a real client connects on PASS-FULL boots (7/21 under retry v3).
* **Data-plane finding (D374):** on a PASS-FULL boot the protected unicast posts were queued on firmware user 0 while the AP MLME had bound user 1 (`uni_user=0`, `u0t0=6`, `aid=1`, `peer_bound=1`) - a host queue-key failure, not the SMAC wall. The D374b fix is built (module `7e26906a`/125) and staged; it is unexercised because the bench has been in the LOW-emission class (six boots: 9/6/9/7/7 beacons, no client auth), a bench-period limitation.
* **Latest OpenWrt base (host-side, D376):** the image now builds from openwrt main `afb0e47` (Linux 6.18.67) with our driver package `kmod-hi5622-wifi 6.18.67-r1`; container 7,076,160 B sha `04aa96af...`; not flashed or booted.
* **Also open:** standard OpenWrt Wi-Fi config (`/etc/config/wireless`, netifd/wpad) instead of hand-run hostapd; boot-class reliability; the boot test of the latest image; sysupgrade/recovery proof.
* **Bench:** link PASS, recovery READY; box up on our image at 192.168.1.1 in the LOW-emission class; host A118 pair restored; every attempt preserved.
* **Next:** cold rest / next bench period -> D374b attempt 6 and judge `uni_user`/`prot_to_client`/ping; then standard Wi-Fi integration + boot the latest image.
