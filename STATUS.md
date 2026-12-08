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

* **The data plane is one step from air:** A97 decode fixed the host TX shape (plaintext Ethernet MSDU); A99 added the cfg-0x0320
  per-(band,vap) TX-user-MAC H2D post (CONFIRMED posted: `band_ctx_320>=1`, 0 refused) so the assembler has a uid source; A100 removed
  A40's rptr early stop so the per-post g0/id22 notify cadence runs. A100 fire: `kick{switch=1 frames=5 notifies=4 pending=4
  retries=0 err=-16}` = the notify posts return EBUSY and 4 stay pending; DTX posts 41->43, completed 31->32, but no new frame on air,
  client link RX flat, ping 0 replies. So the firmware scheduler FUN_0008f120 still never builds/queues a TX request.
* **Next (A101, decode-first):** a100-decode (host-only, in flight) is decoding why the g0/id22 notify returns -EBUSY (H2D ring vs
  HCC handler-slot gate vs firmware state) and what FUN_0008f120 actually needs - id22 body/variant/ordering, whether stock ever sends
  id22 from the host (A6: no vendor-.ko call sites, userspace/WAL origin), and what normally drives the scheduler in stock (TXQ
  publish/completion path or a firmware timer/arm). Then impl2 implements the minimal host-side fix, independent audit, audited fire.
  Target: our-BSSID FromDS Protected CCMP data on air, client link RX rising, ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; PASS-FULL stable. Latest: module A100 060ac516/2,163,244/110, deploy b9e66e41, patch 0069, report dd9aabce;
  waves round372-a99/round373-a100; records REPORT 484, EV-659, D151, BENCH-LOG row 106; root c33675f / opensource 60ae374.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
