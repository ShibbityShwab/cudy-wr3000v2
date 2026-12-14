# STATUS (one page, <=80 lines)

**Updated:** 2026-12-14 10:10 +0700.

**OWNER DIRECTIVE D374 (2026-12-13): finish the project = a fully functioning latest-OpenWrt firmware with our own clean-room drivers. D297's upstream park is superseded and D332 scope A is widened: bidirectional data plane, standard OpenWrt Wi-Fi integration, the latest OpenWrt base and end-to-end boot/sysupgrade/recovery are in scope. WPA3 stays a target, not the gate. No firmware patch and no flash without their own decision; recovery door armed before every fire; every attempt preserved.**

## What is proven today

* **Latest-OpenWrt boot PASSED (2026-12-14):** the fixed pair-A image (`2f4fd25a`, MAX_ORDER=11, cmdline rootfsa) booted on the device: `uname -r` 6.18.67, `r0-afb0e472`, overlay mounted, br-lan (eth0/1/2) + WAN eth3 generated, SSH over the bench link. The Wi-Fi AP came up after the A118 boot ladder: wiphy `phy2`, `wlan0` AP, hostapd **AP-ENABLED** (SSID `cudy-ap-test`). The loader/options bugs are fixed in the image source (`hi5622-load` now insmods with the corrected options and runs the ladder; the rebuilt image is pending). **Air blocker:** the host client scan sees 14 other BSS but not our AP - the AP's beacon/mgmt TX is in the LOW-emission class; no WPA2/data sample yet. A **self-contained fixed-loader pair-B image** is built and rootfs-verified (`dbc8212d...`): the loader now runs the ladder and starts hostapd; install from pair A via the fail-closed A/B path (pair A kept) pending the owner go.
* **WPA2 AP + client.** EAPOL msg1 on air + WPA2 4-way + client CONNECTED is proven on PASS-FULL boots (A33). M1 retry-v3 count: **7 PASS-FULL / 21 counted attempts** (REPORT 737/742); LOW-emission boots still fail at msg1/msg3 and a cold rest is the working recovery.
* **Data plane RX is proven.** A88: the box receives the client's protected ICMP echoes and answers them (Icmp InMsgs/InEchos 0->6, OutEchoReps 0->3).
* **Data plane TX is intermittent, not impossible.** The class-5 mirror carrier with host CCMP has delivered decryptable protected unicast to the client (A77ccmp1 first light; A80 six 98-B protected FromDS frames on air, ExtIV set) and stalls after a few frames on other boots (A82 one frame then flat; A88 none that run). The DP MSDU-ring path still quarantines (D331/D373).
* **Crypto is fixed.** CCMP MIC-8 AAD/PN construction is mac80211-correct and verified (A69/A68b); the client decrypts our protected mirror frames.
* **Latest OpenWrt base + device Wi-Fi integration:** the image builds from main `afb0e47` (Linux 6.18.67) with `kmod-hi5622-wifi 6.18.67-r1` and a packaged device Wi-Fi policy (`/etc/config/hi5622`, `/etc/modprobe.d/hi5622.conf`, `/usr/sbin/hi5622-load`, `/etc/init.d/hi5622`, `/etc/hi5622/hostapd-wpa2.conf`, `/etc/rc.d/S96hi5622`); container 7,076,160 B sha `fc4369ba...`, byte-reproducible and sysupgrade-checked, **but its first boot FAILED** (D381: Linux 6.18.67 hangs at early memory init). Root causes identified (D382): (a) `ARCH_FORCE_MAX_ORDER` was 10 instead of the validated 11 (the latest generic config dropped the symbol; I added the Kconfig default 10), (b) the image's baked `ubi.mtd=rootfsb` + `CMDLINE_FORCE=y` is incompatible with the standard A/B install to pair A. Two fixed images (MAX_ORDER=11, same Wi-Fi policy) built: pair-A `2f4fd25a...` (cmdline rootfsa, standard A/B path) and pair-B `bdf88806...` (cmdline rootfsb, stock-telnet path); saved under `build/audit/a118fix99/images/`.

## The open work

1. **Data-plane TX:** the D372/D373 campaign ran `DATA_TX_MIRROR=1` = EAPOL-only mirroring, so it never exercised the A80/A88 carrier. Next experiment (D374): `DATA_TX_MIRROR=0` (mirror all) + `DATA_TX_CCMP=1` (host CCMP) on a PASS-FULL boot under retry protocol v3; success = ping both ways (A96/A67) with monitor-protected FromDS evidence.
2. **Standard OpenWrt Wi-Fi:** the packaged policy is DONE (loader + modprobe line + hostapd fixture + rc.d hook); the remaining standard-config item is `/etc/config/wireless` with netifd/wpad (the current path starts hostapd from the fixture). Verified in the image rootfs; not booted.
3. **Latest base:** DONE host-side on 2026-12-13 - the image now builds from `openwrt/openwrt` main `afb0e47` (Linux **6.18.67**) with our driver (kmod `6.18.67-r1`); sysupgrade container 7,076,160 B sha `fc4369ba...` (integration build; supersedes `04aa96af...`). It has not been flashed or booted. The refresh deltas and pins are in `opensource/docs/incoming/wifi-full-function/LATEST-BASE-2026-12-13.md`.
4. **Reliability:** boot-class variance (7/21) and sysupgrade/recovery are the bars still to finish.

## Bench state (2026-12-13 23:40)

* Bench link PASS; recovery door READY (UDP 69, recovery.bin md5 bc40580943e8a9865bb8288d3294f687); UART read-only capture stopped; no host leftovers.
* **Box is UP on the fixed 6.18.67 image (pair A).** The owner's power-cycle fell back to pair B (6.18.60); the fail-closed A/B sysupgrade then installed the fixed pair-A image (`2f4fd25a`), which booted end-to-end. Pair B (6.18.60) remains intact as the fallback. The AP is up; the next tests are the WPA2 client 4-way and the bidirectional data plane. The firmware (F1b + wifi_block) was pushed to `/lib/firmware/hi_wifi/`; the module is loaded with the corrected 125-param line.
* D374b package is built, audited host-side and staged: module `7e26906a`/2,359,652/125, deploy `330b3c29`/740,092/125; wave `round479-d374b`; orchestration `build/audit/a118fix99/stage-fire-restore-d374b.sh`; frozen round478 untouched; host A118 pair restored after every fire.
* Every attempt preserved under `build/audit/a118fix99/fire-attempt-*`; D374/D374b record in `build/audit/a118fix99/REPORT.md`.

## Next action

1. **Resume the D374b data-plane test when the bench yields a PASS-FULL boot** (a host reboot / longer cold rest, then a fresh bench period; attempt 7 was the seventh LOW). Do not count LOW boots as a fix negative.
2. On a PASS-FULL boot judge: `uni_user=4 uni_nouser=0`, class-5 protected FromDS on air (`prot_to_client>0`), A96 box->client and A67 client->AP ping. If data flows, harden pacing and move Wi-Fi into standard OpenWrt config.
3. **RECOVERY FIRST (owner, physical):** power-cycle the box and report the UART; if the failed pair a repeats, RESET+TFTP `recovery.bin`. Then install the fixed image `bdf88806...` via the pair-B stock-telnet path (the standard A/B path needs a pair-A-cmdline image or a cmdline fix). The post-flash 6.18.67 lane stays prepared but is unusable until an image boots.
4. **Next gate: boot-test the latest integrated image** (recovery-gated, owner-attended): push the local-only firmware, flash the `fc4369ba...` container, verify OpenWrt userspace/Ethernet/AP via `hi5622-load`, then the data-plane attempt. Procedure: `opensource/docs/incoming/wifi-full-function/BOOT-TEST-RUNBOOK-2026-12-13.md`.
5. **Plans ready:** `RELIABILITY-PLAN-2026-12-13.md` (R1 boots, R2 sysupgrade round-trip, R3 recovery drill, R4 data-plane) and `STANDARD-WIFI-MODE.md` (netifd/wpad design; the direct-hostapd path stays default until the standard path passes a PASS-FULL boot).
6. Records: ledger/decisions/evidence updated per fire; commit both repos.
