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

* **A103 fire (round376-a103 attempt 2, valid client) CONFIRMED BOTH A103 FIXES:** the g0/id23 switch now sends and the per-post
  notify cadence runs (`kick{phase=1 switch=1 frames=14 notifies=13 pending=0}`), and cfg-0x322 sets the firmware TID0 validity
  (`data-tx fw-decide: fw-pending=0x00000a44 nonzero, fw-usermac=STA MAC, fw-valid0=1, fw-class=0x201 (low byte 1), uid=1 band=0 vap=0`;
  `band_ctx_322=3`). **Every host/firmware precondition named by the A98/A101/A102 decodes is now satisfied** (vendor-exact plaintext-ETH
  DP MSDU, uid source MAC, TID0 validity, TXQ pending bytes, notify cadence with switch first) - **yet no data radiates**: DTX posts
  41->43 completed 31->32 dropped=0, monitor EAPOL only, client link RX flat 9857/80, box ping 0, A53 W7 0/0. So the remaining gap is
  the firmware HAL builder / submit path (class-1 builder 0xec8a8 -> assembler FUN_000ef2a8 -> FUN_000b89c4 -> MAC class descriptor ring).
* **Next (A103-decode in flight, host-only):** why no MAC class-1 request/submit despite all preconditions - entry checks of the builder
  (AC-flow VAP+0xDFD+0x14*AC<2, band+0xDF0/0xDF1, class/band/vap flags), uid resolution FUN_000d6a1e / binding FUN_000961b6, and the
  post-submit path (desc FUN_000b7334, cipher/rate FUN_000bcc58, ring link+doorbell FUN_000a7044) - whether the MAC class descriptor ring/
  doorbell is configured by our driver or missing, with a ranked verdict + minimal A104 host-side fix + cheap read-only decider. Then A104
  implements, audits, fires. Target: FromDS Protected CCMP data on air, client link RX rising, ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; PASS-FULL stable. Latest: module A103 799885a5/2,166,524/110, deploy 694ed194, patch 0072, report ce98ca18;
  wave round376-a103; records REPORT 490, EV-665, D157, BENCH-LOG row 112; root 2dc78ce + this commit / opensource b5a8f51 + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
