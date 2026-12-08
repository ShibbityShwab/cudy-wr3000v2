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

* **The normal DATA TXQ posts and completes box->client data frames but the MAC never transmits them** (A96 attempt2, VALID evidence:
  DTX posts 37->39, completed 31->32, protected 35->37, dropped(peer)=0; monitor flat at the 2 EAPOL frames; client link RX flat 7048/58).
  The data-TX descriptor/class/rate/key/user context is the wall. (When the client is not in the AP station table the same frames are dropped
  earlier at the peer gate: A96 attempt1, dropped(peer) 30->32.) The class-5 mirror carrier radiates only a few 98-B frames intermittently
  (A80/A85/A86) and is a separate path; the client never receives them usefully.
* **Next (A97, decode, no blind fires):** diff the data-TX ring descriptor (hdtx_mpdu_params: class/tid/user/rate/flags; dp TX ring slot fields)
  against the class-5 EAPOL descriptor that DOES radiate and the stock descriptor layout; find the field that makes the MAC drop a data MPDU after
  fetch (rate/format id, TXQ block/auth flag, BA/TID state, class byte); also re-check in_flight completion timing / TXQ block-user binding. Then
  a driver patch + audited fire.
* RX remains fully proven (fw4 wlan0 accept + static ARP + client PS off). PASS-FULL WPA2 stable. Then: ping both ways, multi-client, WPA3,
  OpenWrt/DTS/docs.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
