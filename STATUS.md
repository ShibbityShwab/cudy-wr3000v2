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

* **A106c-ii package is frozen and independently audited FINAL GO** (module `d9ae3bef`/2,184,976/110, deploy `0a2b1600`,
  patch 0077 amended 4 files `6e553e90`: cap relax `HDTX_QUARANTINE_MAX=HDTX_POOL_DEPTH` + no `d->failed` on overflow,
  `hook{change/auth/on/found/repost/staflip}` witness in the ap-mlme wire row, second republish trigger at the `sta_ops`
  authorized 0->1 edge; B1 validated `hdtx_idx_count` retained; wave `round380-a106c` re-frozen + smoke PROV-PASS for this module).
* **But the three fires attempted on it were non-valid client runs**: attempt1 A33 PASS-STEP (msg1=1 msg3=0), attempt2 A33 INVALID
  (msg1=2 msg3=0, A96 EMPTY), attempt3 A33 PARTIAL-UNCONFIRMED (msg1=4 msg3=0, client_eapol_rx=0, A96 EMPTY) - each fresh boot,
  bench link PASS, recovery door READY, host `wpa_supplicant` stopped. The box posted+completed EAPOL msg1 but the client never sent
  msg3, i.e. a **client-side 4-way stall**, not a driver regression (the A106b fire and the first A106c fire had valid msg1+msg3 runs).
  No A106c-ii deciders could be read.
* **Next bench window:** reset the host client cleanly (kill any wpa_supplicant, confirm the pre-start client config/log freshness), then
  fire `round380-a106c` until A33 PASS-FULL and read the A106c-ii deciders: `data_tx failed=0 dropped_quarantined=0 quarantined<=pool
  reclaimed/qcount`; ap-mlme wire `hook{change>0 auth>0 on>0 found>0}` -> `repost/staflip>0` -> `auth_repost ok>=1 mask=0x7`; then
  `fw-submit station_rec0 (S+0x190) != 0`; then FromDS Protected CCMP on air, client link RX rise, ping BOTH ways (A53 W7). If the
  4-way stalls persist across fresh-boot pairs, investigate the client msg3 path (host wpa_supplicant config/PMF, A33 window/keepalive
  timing) before more fires. Then multi-client/robustness, WPA3 (after firmware BIP/encrypted-mgmt decode), OpenWrt/DTS/image/docs.
* RX fully proven; PASS-FULL repeatable. Latest: patch 0075 (A106a) + 0076 (A106b) + 0077 (A106c+A106c-ii); records REPORT 496/497,
  EV-671/672, D164/165, BENCH-LOG rows 118/119; root 989ccba + this commit / opensource 828338b + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
