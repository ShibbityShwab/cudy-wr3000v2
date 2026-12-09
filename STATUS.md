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

* *** TX DATA PLANE PROVEN (attempt-7 class) / REPEATABILITY BLOCKED BY A FIRMWARE DP WEDGE. *** On healthy boots the
  clean-room driver completes the mission target: A33 PASS-FULL, A96 ping 2/2 both ways, A69 prot_to_client=39 protected
  CCMP ExtIV frames, class-ring deciders active (round385-a111 attempt 7). On wedge boots the firmware DP class-ring
  consumer never processes the first DP-data-class node(s): dfd sticks, host TXQ pump is back-pressured, no protected data
  radiates. The A112 witness-gated probe + A114 4/4 kick detect this fast and cleanly (`state=3 fail=1 nofetch=1`, pool intact,
  no quarantine ratchet); A113-1 keeps ingress clean (depth 32, split counters); A112-fix/A113-1/A114/A114-fix are audited.
* **Owner-approved cfg 0x0516 experiment: EXECUTED AND NEGATIVE (definitive).** A115-fix5 fire (round389-a115, module
  `b023a606`, wedge_recover=1): the cfg 0x0516 frame was committed successfully exactly once (`cfg0516_ret=0
  recov_committed=1 recov_retries=0`, gap-aware pacing worked) but the re-probe after 200 ms failed (`reprobe_ms=610
  recov_fail=1`): restart snapshot before/after identical (`b146c=0/0`, `m0e_0f=1/5->1/5`, `bdb8=0x64/0x64`), rptr frozen
  `0x1->0x1`, dfd `1->1`. So the flush does not cure the wedge (matches the A115 decode caveat: it only frees per-AC nodes/
  zeroes the 2-deep DF counter, does not reset the class-ring ctrl/MAC consumer). Owner-approved scope honored.
* **Pending owner choice for the wedge lane:** (1) continue host-only repeatability fires (safe, recommended); (2) approve a
  new default-off/attended cfg 0x0515 flag!=0 teardown+re-init experiment (only decoded teardown+re-init-in-one-frame
  candidate; not covered by D183; risk to band state); (3) approve the A112-4 read-only firmware-instrumentation proposal
  (next/trackA/A112-4-firmware-proposal.md; binary work + flash/recovery plan; no behaviour change intended); (4) freeze the
  wedge lane as documented and move to multi-client/robustness, WPA3 or OpenWrt. The successful path is unchanged and safe.
* **Bench notes:** host MT7922/mt7921e reset is mandatory before every fire (RUNBOOK); bound every fire with `timeout 600`;
  preserve each attempt in its own `prior-*` subdir (wave dirs are evidence). Latest: module A115-fix5
  `b023a606`/2,228,996/111 params, deploy `23ea9b89`/684,232; waves round385-a111 (success), round386-a112, round387-a113,
  round388-a114, round389-a115; records REPORT 507-517, EV-682-692, D175-186, BENCH-LOG rows 129-139; root 34285e1 + this
  commit / opensource ae9bce2 + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
