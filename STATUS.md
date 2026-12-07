# STATUS (one page, <=80 lines)

**Updated:** 2026-12-07 21:10 (real host clock). ★★ MILESTONE: PASS-FULL ACHIEVED - the WPA2
client completes the 4-way handshake under the clean-room hi5622 driver on Linux 6.18.60.

## Where we are

The clean-room driver now: authenticates + associates the WPA2 client, delivers real hostapd
EAPOL msg1 over the class-5 direct path, receives the client msg2/msg4 through the DP RX
Ethernet lane, mirrors msg3, and completes the 4-way with CCMP PTK/GTK installed and the client
CONNECTED. The campaign primary objective is met (round332-a65 attempt 2).

## Last result (A65 PASS-FULL, round332-a65 attempt 2)

* A33 `eapol_posts=3 tx=3 msg1=1 msg3=2 client_eapol_rx=1 connected=1` -> PASS-FULL.
* A52 PASS-FULL (client CTRL-EVENT-CONNECTED; beacon HT20 PASS, VALID-AP=1); A53 PASS-FULL;
  A55 PASS-FULL; A54 client_rx=1.
* Client: `WPA: Key negotiation completed ... [PTK=CCMP GTK=CCMP]`, `CTRL-EVENT-CONNECTED -
  Connection to 02:00:68:69:35:01 completed`.
* dmesg: `sta-ops rx eth: EAPOL-Key delivered pre-auth eapol_type=3 key_info=0x030a len=113`
  at 57.98 s (the A65 EAPOL-version-1 classifier fix). Mirror: state=mirrored mirrored=3 last_len=187.
* A51 RESULT INVALID only via the h2d_status in-run printed-witness gap (not A51_GATE_OK).

## The winning chain (all default-off except the fire line)

1. A56 `0x014D` rate-context-init lever (behind `rate_vector_cfg=1`): 8 allowlisted firmware-RAM
   writes -> live rate context -> data-class descriptor rate=0x0EFF/fmt=0x0004.
2. A60 EAPOL mirror (gated `data_tx_notify_mode==2 && mgmt_ctl_parity==0`): real hostapd msg1/msg3
   posted through the radiating class-5 direct path.
3. A61 Ethernet-MSD delivery: the firmware-stripped 802.3 EAPOL MSDUs are delivered to hostapd
   (eth lane) instead of the 802.11 parser; A65 accepts EAPOL version 1 or 2.
4. A62/A63/A64 bounded early RX arm+drain window scheduled at AP start (ap_mlme AP-UP) so the
   client msg2/msg4 are drained while the station exists.

## Next action (post-link work)

1. REPEATABILITY / robustness: repeat PASS-FULL runs (multi-attempt), then multi-client and
   live-traffic checks (ping/DHCP/throughput over the connected link).
2. Decide the default-on policy for the winning levers (ctx-init RAM writes, ctl=0/ntm=2 line,
   mirror) and their safety envelope; keep default-off until that decision.
3. OpenWrt integration: target/DTS/image recipe and driver patch series (the upstream track is
   still far off - no target/DTS/image exists yet).
4. Documentation: update REPORT/STATUS/README, evidence index, and the public write-up.

## Pins (current best line)

* module `724640ff...` 2,111,436 B (109 params); deploy `3db50c75...` 646,996 B (109 params);
  patch 0051 `c1e52192...`; fire line: ctl=0 ntm=2 rvc=1 urie=5 rate_probe=2.
* Last frozen fire package: round332-a65 (wrapper `cc0b50c9...`, rung `4cd1c663...`, manifest
  `1d07fcce...`).
* Bench: link PASS, recovery door READY; UART read-only; A49 restore point round298-a48.
