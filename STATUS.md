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

* **The host side is now complete and clean:** A97 vendor decode -> A98 vendor-exact plaintext-Ethernet DP MSDU; A99 cfg-0x0320 per-(band,vap)
  TX-user-MAC H2D post (confirmed, `band_ctx_320>=1`); A100 F2 per-post notify cadence; A101 budget-exclusion + stock-exact id22 wire.
  A101 fire: `kick{switch=1 frames=9 notifies=8 pending=0}` = the notify handshake is clean, and DTX posts/completed advance (39->41, 31->33) -
  but no data frame radiates (monitor unchanged at the 2 pre-existing 98-B mirror probes; client RX flat; ping 0; A53 W7 0/0).
* **Next (A102, decode-first):** a101-decode (host-only) traces the firmware HAL request build (class-1 builder CA 0xec8a8 -> assembler
  FUN_000ef2a8) to find where `u16[req+0x22] & 0x3f80` (per-user count, the scheduler silent-skip condition from the A100 decode) comes from -
  the per-TID pending-bytes/TXQ state our `dp_txrx_txq_publish` writes, the user object fields, or the 0x320/current-user-MAC path - compares it
  with our TXQ publish params (user, tid, count, sn, bytes) and the user_add/0x320 fields, names the exact mismatch; then impl2 implements A102
  and we fire. Target: FromDS Protected CCMP data on air, client link RX rising, ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; PASS-FULL stable. Latest: module A101 b4626d73/2,163,332/110, deploy c3892f87, patch 0070, report 0863094f;
  wave round374-a101; records REPORT 486, EV-661, D153, BENCH-LOG row 108; root c748a4d + this commit / opensource 8efa94a + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
