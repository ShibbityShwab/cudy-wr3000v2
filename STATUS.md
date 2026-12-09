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

* *** TX DATA PLANE PROVEN (attempt-7 class) / REPEATABILITY BLOCKED BY A BOOT-DEPENDENT FIRMWARE DP STALL. ***
  Deliverable: `opensource/docs/incoming/wifi-emission-control/next/trackA/TX-DATA-PLANE-PROOF.md` (sha 4f534a02) -
  round385-a111 attempt 7: A33 PASS-FULL, A96 ping 2/2 both ways (0% loss), A69 prot_to_client=39 protected CCMP
  ExtIV frames, class-ring deciders active. Honest caveat: n=1 healthy boot of its class; probe-era boots: 1 PASS-but-
  no-air (A112 witness gate passed yet prot_to_client=0/ping 0/2), ~5 wedge boots (dfd stuck, rptr frozen, host-
  unrecoverable), plus client duds (host mt7921e reset procedure).
* **EXPERT DECISION ADOPTED (D187; memo build/audit/expert-decision-2026-12-09.md sha 3388fdd2): the wedge lane is
  FROZEN.** At most two host-only fires were run on the frozen A115-fix5 package (both done: fire 1 = first probe-era
  PASS but no air; fire 2 = wedge boot with cfg 0x0516 committed exactly once and the handler run confirmed
  (`b146c 0->1`) yet the re-probe failed - second handler-run-confirmed negative for cfg 0x0516). Decisions: reject the
  cfg 0x0515 teardown+re-init experiment; defer the A112-4 read-only firmware-instrumentation proposal (re-open only
  if the driver must ship as a reliable AP or a data-plane lane needs the bench); record the limitation honestly;
  **move to the host-only lanes**: (i) WPA3 BIP/encrypted-mgmt firmware decode (in flight: a116-wpa3-bip-decode),
  (ii) OpenWrt target/DTS/image + docs/upstream packaging. When a later data-plane session next needs the bench,
  FIRST land the strict probe-first gate (patch 0087: while PENDING *drop* non-probe DP posts instead of only capping;
  kick the probe at the peer-bound edge instead of 300 ms after the 4/4) + audit, then ONE attended fire.
* **Bench:** host MT7922/mt7921e reset is mandatory before every fire (RUNBOOK); bound every fire with `timeout 600`;
  preserve each attempt in its own `prior-*` subdir. Latest: module A115-fix5 `b023a606`/2,228,996/111, deploy
  `23ea9b89`/684,232; waves round385-a111 (success), round386-a112, round387-a113, round388-a114, round389-a115;
  records REPORT 507-518, EV-682-693, D175-187, BENCH-LOG rows 129-140; root 887c875 + this commit / opensource
  42009d8 + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
