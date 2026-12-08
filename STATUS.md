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

* **Host TX path is now fully vendor-exact and the per-post notify is armed, but A102 fire exposed two independent blockers:**
  (1) the g0/id23 TX-schedule **switch post is refused (-16) on every retry** (`data_tx: TX-schedule switch (g0 id 0x23) refused (-16)`
  ~1/s in dmesg), so the kick work never sends the switch/notify (`kick{phase=0 switch=0 frames=0 notifies=0 pending=8 err=-16}`);
  (2) the new read-only deciders show `fw-pending=0x00000a44` nonzero, `fw-usermac`=STA MAC and `fw-class` low byte 1 (both correct),
  but **`fw-valid0=0`** - the firmware per-TID validity byte at `0x1A8480+0xAE` was never set to 1 by our cfg-0x321 post.
  A96 warm block still shows DTX posts 39->41 / completed 31->33 with dropped=0, but the monitor stays at EAPOL only, client link RX
  flat (9462/77), box ping 0, A53 W7 0/0.
* **Next (A102-decode in flight, host-only):** (a) which H2D gate returns EBUSY for the switch on every retry (announce_inflight stuck,
  DUP gate marking a refused switch as sent, A101 budget/gate interaction) and the minimal fix (e.g. send the switch once from the
  AP-association/AP-start path in process context, clear DUP on failure, fix the inflight release); (b) decode the cfg-0x321 handler branch
  conditions that write the TID validity byte to 1 (required body[12] slot / body[14..17] u32 / body[18..19] u16 rate-format values,
  action/state requirements) and the exact body to send for TID0. Then A103 implements both fixes, independent audit, audited fire.
  Target: FromDS Protected CCMP data on air, client link RX rising, ping BOTH ways; then multi-client/WPA3/OpenWrt.
* RX fully proven; PASS-FULL stable. Latest: module A102 0a198cc2/2,164,212/110, deploy 184f278f, patch 0071, report cec7276c;
  wave round375-a102; records REPORT 488, EV-663, D155, BENCH-LOG row 110; root 72a1715 + this commit / opensource a77442e + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
