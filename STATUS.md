# STATUS (one page, <=80 lines)

**Updated:** 2026-12-08 14:25 (real host clock). PASS-FULL WPA2 stable. Data plane: RX fully proven end-to-end;
TX class-5 protected-data carrier identified as a hard limitation; the next construction step is the per-user data TXQ.

## Proven

* Clean-room hi5622 driver completes the WPA2 4-way; client CONNECTED with CCMP PTK/GTK (PASS-FULL repeatable).
* **RX FULLY PROVEN (A85/A86/A88/A92):** with static ARP on both ends + `nft insert rule inet fw4 input iifname "wlan0" accept`
  (the box fw4 input policy drops non-zone interfaces) + client `iw set power_save off`, the box kernel RECEIVES the client
  ICMP echo requests and ANSWERS them (A87/A92 SNMP: InMsgs/InEchos rising, OutEchoReps>=3).
* **TX on the class-5 direct carrier is a hard limitation:** protected AP->client data frames radiate only intermittently
  (A80/A85/A86: 5-6 x 98-B; A88: 0; A91: exactly 1; A92: 1) and never reached the client usefully - the 84/132-B ping
  replies do not radiate even when small (`ping -s 8`), so it is not a length effect. user=0x0FFF passes frames reliably but
  with the Protected bit cleared (A77ccmp1); user=1 (valid key context) stalls after 0-6 frames. The carrier is an mgmt-class
  path, not the stock data carrier.
* Bench tools: bench-unicast-send-arm (guaranteed unicast, LEN arg), bench-set-arp-arm (static ARP), fw4 nft accept, client PS off.

## Current wall / next

* **A105 fire (round378-a105 attempt 1) is VALID with A33 PASS-FULL** (client connected, eapol msg1/msg3, client_eapol_rx=1) and
  confirmed the A103/A104 host chain is still complete (kick switch + per-post notify, cfg 0x322 validity, uid MAC), but two coupled
  host-side blockers appeared:
  (1) the deferred after-AUTHORIZED station re-post retried **40 times and every class-5 post (user_add g0/id7 + two 0x07D2) still
  failed -110** waiting for its announce consumption (auth_repost=40/0 fail=1 last_err=-110; dmesg FAILED (-110) after retries);
  (2) the **DP slot pool wedged: quarantined=16/16**, dropped(full) climbing, so the box pings were dropped at the slot allocator and
  no data posts were even attempted (DTX posts flat 19). Monitor stayed EAPOL-only; client link RX flat; ping 0; A53 W7 0/0.
* **Next (A106-decode in flight, host-only):** (a) decode the class-5 HCC announce-consumption wait so the station-keying family posts
  reliably at AUTHORIZED time (wait for announce drain + backoff/jitter, or re-time/re-carrier the posts); (b) fix the DP slot pool
  quarantine/recover logic so recovered/timeout slots return to the free pool (16/16 quarantined blocks all data posts); (c) name whether
  the two are coupled (e.g. the re-post retry loop / hap.lock holding stalling the DP completion work). Then A106 implements, independent
  audit, audited fire. Target: station record created (fw-submit S+0x190 nonzero), submit counter moving per data post, FromDS Protected
  CCMP data on air, client link RX rising, ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; stable. Latest: module A105 5810594a/2,176,372/110, deploy 80958240, patch 0074, report 912ce7b7; wave round378-a105;
  records REPORT 493, EV-668, D160, BENCH-LOG row 115; root 813d280 + this commit / opensource 795eb1d + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
