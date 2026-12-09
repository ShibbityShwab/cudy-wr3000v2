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

* *** MILESTONE 2026-12-09: TX DATA PLANE DELIVERED *** The clean-room hi5622 driver now completes the full data path.
  A111 fire (round385-a111, module `20be382a`, attempt 7): A33 4-way `msg1+msg3+connected=1`; **A96 PING RES:
  `2 packets transmitted, 2 packets received, 0% packet loss` from 192.168.99.2 (RTT 191-290 ms)** - the box ICMP
  requests go through the stock firmware DP/MAC path and the client answers; A69 MON `prot_to_client=39
  prot_client_extiv=39` (39 protected CCMP ExtIV frames to the client, keyid 2) with `fromds_client_prot=39` back;
  A96 DTX `posts=39 completed=33 protected=37 free=10 u1t0 w=33 r=33`; A111 deciders show the class ring active
  (`dSched=709 err=ok`; producer advanced, status followed; fw-node `n33=0x70 nib=7`; ring tokens present).
  Combined with PASS-FULL WPA2 (A33/A52/A53/A55) and the RX data plane (A85/A86/A88/A92), the original mission
  target - the missing firmware TX path for the clean-room driver - **is delivered**.
* **Bench item added to RUNBOOK:** when the client shows `SME: Authentication timed out` on clean box boots, reset the
  host MT7922/mt7921e adapter (`modprobe -r mt7921e; modprobe mt7921e`, then `nmcli ... managed no` + bench-link PASS).
  Six duds preceded the working run; the reset is what changed.
* **Next:** (1) confirm repeatability with a second valid fire (same host-adapter-reset procedure); (2) multi-client /
  robustness (two stations, reconnect, rate/keepalive checks); (3) WPA3 only after a firmware BIP/encrypted-mgmt
  decode; (4) OpenWrt target/DTS/image + docs/upstream. Records: REPORT 507, EV-682, D175, BENCH-LOG row 129;
  root 2e7179e + this commit / opensource eee6c5d + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
