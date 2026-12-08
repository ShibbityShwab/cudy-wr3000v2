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

* **A99 confirmed the cfg-0x0320 user-MAC fix landed** (`ap-mlme user_cfg w: band_ctx=6/0 band_ctx_320=2`, 0 refused) - but the
  data TXQ still never reaches the air (DTX posts 37->39, completed 31->32; monitor only EAPOL; client link RX flat; ping 0). Per the
  A98 decode the missing piece is the **TX-schedule notify**: the g0/id22 notify handler (CA 0x8F668) is the only caller of scheduler
  FUN_0008f120, and our A40 mode-1 cadence stops early (`r>0 -> kick_phase=3`), so this boot sent switch=1, notify=0.
* **Next (A100 = F2, being implemented):** remove A40's `r>0` early stop so one g0/id22 notify follows every user-keyed DP-ring post
  (bounded 8/association, 32 attempts, HDTX_KICK_DRAIN_MS drain; keep the direct-vs-vendor notify choice); no other change; params 110.
  Then wave round373-a100 -> audit -> fire. Expected: kick notifies rise per post, scheduler builds the TX request, monitor shows
  our-BSSID FromDS data (Protected+CCMP), client link RX rises, ping both ways. RX fully proven; PASS-FULL stable.
* Then: multi-client, WPA3, OpenWrt/DTS/docs.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
