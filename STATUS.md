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

* **A106a is CONFIRMED in a valid fire** (round379-a106b re-frozen module e25ac639, attempt 2): `frame_post posted=275 refused=0
  timeout=0 coalesced=0 bad=8` - the commit-coalescing TOCTOU is closed and the H2D lane no longer closes spuriously. A106b (ap_mlme
  wait/backoff/posted_mask) is in the same module and the wrapper is audited, but on this boot the after-AUTHORIZED re-post **never
  fired** (`auth_repost=0/0 fail=0 aid=0 mask=0x0 lane_closed=0`), and the A96 warm block shows the box pings dropped at the **peer
  gate** (`DTX0 posts=6 completed=2 dropped(peer)=30 -> 32`, quarantined=4 free=16), monitor EAPOL only, client link RX flat, ping 0.
  A33 result was not captured in the tail (run ended early in the results phase).
* **Next (A106c + hook verification):** (1) implement A106c (DP slot quarantine reclaim `hdtx_reclaim_bucket`, HDTX_QUARANTINE_MAX=8
  + dropped_quarantined, status free = pool - in_flight - quarantined + reclaimed/qcount + real user w/r, wire-ready fail-fast, kick
  starved counter); (2) add a read-only `change_station` witness/counter (sta_flags_set/mask, ap_mlme on, station found) and verify or
  repair the AUTHORIZED republish delivery - if hostapd does not deliver STA_FLAG_AUTHORIZED here, trigger the republish from the
  add_station/authorized latch hostapd actually calls; (3) re-fire with a valid client and read `frame_post coalesced=0`, `auth_repost`,
  and `fw-submit station_rec0 (S+0x190)` together. Target: station record created -> submit counter moving per data post -> FromDS
  Protected CCMP data on air -> client link RX rising -> ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; PASS-FULL repeatable. Latest: module A106a+A106b e25ac639/2,179,772/110, deploy aea70381, patches 0075(amended)+0076,
  wave round379-a106b; records REPORT 495, EV-670, D163, BENCH-LOG row 117; root e3d3cc1 + this commit / opensource 9a533d7 + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
