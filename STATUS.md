# STATUS (one page, <=80 lines)

**Updated:** 2026-12-13 23:30 +0700.

**OWNER DIRECTIVE D374 (2026-12-13): finish the project = a fully functioning latest-OpenWrt firmware with our own clean-room drivers. D297's upstream park is superseded and D332 scope A is widened: bidirectional data plane, standard OpenWrt Wi-Fi integration, the latest OpenWrt base and end-to-end boot/sysupgrade/recovery are in scope. WPA3 stays a target, not the gate. No firmware patch and no flash without their own decision; recovery door armed before every fire; every attempt preserved.**

## What is proven today

* **OpenWrt with our drivers boots.** The box runs OpenWrt SNAPSHOT r0-27663a0, target `hisilicon/luofu`, profile `cudy,wr3000-v2`, with our clean-room Linux 6.18.60 kernel and `hi5622_wifi` driver; SSH, overlay, Ethernet and the AP come up (installed image from the `wifi-image-integration` release-line lineage).
* **WPA2 AP + client.** EAPOL msg1 on air + WPA2 4-way + client CONNECTED is proven on PASS-FULL boots (A33). M1 retry-v3 count: **7 PASS-FULL / 21 counted attempts** (REPORT 737/742); LOW-emission boots still fail at msg1/msg3 and a cold rest is the working recovery.
* **Data plane RX is proven.** A88: the box receives the client's protected ICMP echoes and answers them (Icmp InMsgs/InEchos 0->6, OutEchoReps 0->3).
* **Data plane TX is intermittent, not impossible.** The class-5 mirror carrier with host CCMP has delivered decryptable protected unicast to the client (A77ccmp1 first light; A80 six 98-B protected FromDS frames on air, ExtIV set) and stalls after a few frames on other boots (A82 one frame then flat; A88 none that run). The DP MSDU-ring path still quarantines (D331/D373).
* **Crypto is fixed.** CCMP MIC-8 AAD/PN construction is mac80211-correct and verified (A69/A68b); the client decrypts our protected mirror frames.
* **Latest OpenWrt base:** the integrated image now builds from main `afb0e47` (Linux 6.18.67) with the driver package `kmod-hi5622-wifi 6.18.67-r1` (host-only; not booted).

## The open work

1. **Data-plane TX:** the D372/D373 campaign ran `DATA_TX_MIRROR=1` = EAPOL-only mirroring, so it never exercised the A80/A88 carrier. Next experiment (D374): `DATA_TX_MIRROR=0` (mirror all) + `DATA_TX_CCMP=1` (host CCMP) on a PASS-FULL boot under retry protocol v3; success = ping both ways (A96/A67) with monitor-protected FromDS evidence.
2. **Standard OpenWrt Wi-Fi:** the image still starts hostapd from `/etc/hi5622/hostapd-wpa2.conf`; `/etc/config/wireless` is absent. netifd/wpad integration and a device Wi-Fi profile are required.
3. **Latest base:** DONE host-side on 2026-12-13 - the image now builds from `openwrt/openwrt` main `afb0e47` (Linux **6.18.67**) with our driver (kmod `6.18.67-r1`); sysupgrade container 7,076,160 B sha `04aa96af...`. It has not been flashed or booted. The refresh deltas and pins are in `opensource/docs/incoming/wifi-full-function/LATEST-BASE-2026-12-13.md`.
4. **Reliability:** boot-class variance (7/21) and sysupgrade/recovery are the bars still to finish.

## Bench state (2026-12-13 22:10)

* Bench link PASS; recovery door READY (UDP 69, recovery.bin md5 bc40580943e8a9865bb8288d3294f687); UART read-only capture stopped; no host leftovers.
* Box is in a persistent LOW-emission boot class: five consecutive D374b attempts (ap_beacons 9/6/9 warm, then 7 on the owner's cold-rest boot, then 7 warm) with no client auth. The D346/D353 cold rest did not restore activity this bench period; the D374b fix is unexercised on a PASS-FULL boot (bench-period limitation, not a fix negative).
* D374b package is built, audited host-side and staged: module `7e26906a`/2,359,652/125, deploy `330b3c29`/740,092/125; wave `round479-d374b`; orchestration `build/audit/a118fix99/stage-fire-restore-d374b.sh`; frozen round478 untouched; host A118 pair restored after every fire.
* Every attempt preserved under `build/audit/a118fix99/fire-attempt-*`; D374/D374b record in `build/audit/a118fix99/REPORT.md`.

## Next action

1. **Resume the D374b data-plane test when the bench yields a PASS-FULL boot** (another cold rest after a settle period, or the next bench period); the fix is built and staged as attempt 6. Do not count LOW boots as a fix negative.
2. On a PASS-FULL boot judge: `uni_user=4 uni_nouser=0`, class-5 protected FromDS on air (`prot_to_client>0`), A96 box->client and A67 client->AP ping. If data flows, harden pacing and move Wi-Fi into standard OpenWrt config.
3. **Next host-side step:** add the standard OpenWrt Wi-Fi integration (module autoload with the proven params, `/etc/config/wireless` device profile, local firmware install hook) and boot-test the latest image when the bench is fresh.
4. Records: ledger/decisions/evidence updated per fire; commit both repos.
