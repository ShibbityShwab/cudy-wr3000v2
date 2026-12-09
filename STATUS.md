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

* *** TX DATA PLANE ACHIEVED (first occurrence) - repeatability blocked by an intermittent firmware DP wedge. ***
  A111 fire attempt 7 (round385-a111, module 20be382a) completed the mission target: A33 4-way, A96 PING 2/2 replies
  (0% loss), A69 `prot_to_client=39 prot_client_extiv=39` protected CCMP frames, class-ring deciders active.
* **Wedge blocker (A112 decode):** the firmware DP class-ring consumer sometimes never processes the first DP-data-class
  node(s) on a boot; the 2-deep per-AC DF counter (`dfd`, gate CA 0xEF2A8) sticks at 2 and the host TXQ pump is
  back-pressured. No host notify/register kick recovers it; only band teardown resets dfd (FUN_00092d28) but does not
  reset the class-ring ctrl/MAC consumer and is unproven as a cure (A115 decode).
* **Host-side gates now correct:** A112 witness-gated DP probe (fail-closed, one-post rule, in-flight cap) classifies
  wedge boots fast and clean (`state=3 fail=1 nofetch=1`, pool intact, no 16-slot ratchet); A114 second probe kick fires
  from the host-visible 4/4 completion even when hostapd never delivers AUTHORIZED (confirmed in A114 fire: attempt1 dud
  and attempt3 valid 4-way both kicked; attempt3 was a wedge boot so it failed closed); A113-1 ingress depth 32 + split
  counters show a clean ingress (rxq_full=0, rx_auth_ing=1, auth_rsp_tx=1 when the client connects).
* **Owner decision needed (A112-4 proposal, next/trackA/A112-4-firmware-proposal.md):** approve building/bench-testing the
  read-only instrumented F1b firmware (fw-RAM counters for push/refuse/ring-write/doorbell/TX-done/reap + last-8 node
  CAs/nibbles) to pin-point the wedge, or keep host-only repeatability attempts, or approve the optional default-off
  one-shot cfg 0x0516 experiment on wedge boots. No firmware change is applied without that approval.
* **Bench note:** the wrapper has been overrunning on client duds (auth-timeout retry loop); bound each fire with
  `timeout 600` from now on and preserve each attempt in `prior-dud/attemptN/`. Mandatory host mt7921e reset before
  every fire (RUNBOOK).
* Latest: module A114-fix 0d140407/2,216,076/110, deploy c06236f1, patches 0075-0085; waves round385-a111 (success),
  round386-a112, round387-a113, round388-a114; records REPORT 507-514, EV-682-689, D175-182, BENCH-LOG rows 129-136;
  root cba29a7 + this commit / opensource ff75d5a + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
