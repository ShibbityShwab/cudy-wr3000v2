# WHERE WE ARE (one screen)

**Updated:** 2026-12-13 23:40 +0700. Full-function lane (owner directive D374).

* **The goal:** a fully functioning latest-OpenWrt firmware with our own clean-room drivers - boots on the WR3000 v2, Ethernet/switch, Wi-Fi AP, WPA2 client, bidirectional data, sysupgrade/recovery.
* **Already true:** the box boots OpenWrt on our Linux 6.18.60 + `hi5622_wifi` driver; the AP serves WPA2 and a real client connects on PASS-FULL boots (7/21 under retry v3).
* **Data-plane finding (D374):** on a PASS-FULL boot the protected unicast posts were queued on firmware user 0 while the AP MLME had bound user 1 (`uni_user=0`, `u0t0=6`, `aid=1`, `peer_bound=1`) - a host queue-key failure, not the SMAC wall. The D374b fix is built (module `7e26906a`/125) and staged; it is unexercised because the bench stayed in the LOW-emission class for six consecutive boots (9/6/9/7/7/9, no client auth). No more LOW fires this session.
* **Latest OpenWrt base + Wi-Fi integration (host-side, D376/D377):** the image builds from openwrt main `afb0e47` (Linux 6.18.67) with `kmod-hi5622-wifi 6.18.67-r1` and the packaged AP policy (loader + modprobe line + hostapd fixture + rc.d hook); container 7,076,160 B sha `fc4369ba...`; rootfs verified, not flashed or booted. Bench policy `autoload=0`.
* **Also open:** the netifd/wpad `/etc/config/wireless` path; boot-class reliability; the recovery-gated boot test of the latest image; sysupgrade/recovery proof.
* **Bench:** link PASS, recovery READY; box up on our image at 192.168.1.1 in the LOW-emission class; host A118 pair restored; every attempt preserved.
* **Next:** boot-test the `fc4369ba...` image (owner-attended, recovery armed), then the D374b data-plane attempt on the booted image; then sysupgrade/reliability.
