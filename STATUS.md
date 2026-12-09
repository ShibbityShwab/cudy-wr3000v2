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

* **A108 fire (round382-a108, module `848b305f`) is DECISIVE on the last two failure modes:** the resume-only AUTHORIZED repost
  **works** (`auth_repost=0/1 fail=0 mask=0x7 lane_closed=0`, nothing duplicated - no duplicate `user_add`), and the **firmware stays
  alive with a healthy H2D lane to the end** (`h2d pub=4109 done=4109 coal=0 to=0 closed=0`, `out[0]=0`, `page_lost=0`, d2h `drop=0`,
  **no FATAL VECTOR**). DP/air progress: `data-tx tx posts=13 completed=9 protected=11 dropped(peer)=31 free=12`; A69 MON
  **`prot_to_client=4 prot_client_extiv=4`** - protected CCMP data frames (ExtIV) reach the client on air for the first time; eapol
  msg1+msg3 both completed.
* **Remaining blocker: the per-station firmware record is still zero.** `data-tx fw-submit: S=0x00174bf0 station_rec0=0x00000000
  station_rec1=0x00000000` even though the assoc path delivered the whole known keying family (`mask=0x7`: user_add + 0x07D2 state1 +
  state3). So `FUN_000961b6` still finds no record, no MAC submit happens, the box pings drop at the peer gate (`dropped(peer)=31`) and
  A53 W7 is 0 (A33 INVALID only on the long-run core-gate window; the wrapper overran ~9h50m in its client-retry loop - fix that before
  the next fire).
* **Next (a109-decode in flight, host-only):** find the writer(s) of `smacobj(0x174BF0)+0x150+4*(x-0x30)` (slot-valid dword at `+0x190`
  for slot 0x40) and the H2D message/body/order that creates the 12 station slots - which g0/id (or 0x07D2 state/user type/AID field,
  or DP/MAC path) populates it, what the vendor hostapd+driver sequence does that ours misses, and the minimal A109 host change with a
  cheap decider (`S+0x190` nonzero). Then round383-a109 -> audit -> fire (attended only). Target: station record created -> submit counter
  moving -> FromDS Protected CCMP ICMP on air -> client link RX rise -> ping BOTH ways; then multi-client/robustness, WPA3, OpenWrt.
* Latest: module A108 848b305f/2,193,776/110, deploy de047004, patches 0075-0079; wave round382-a108; records REPORT 500/501, EV-676,
  D169, BENCH-LOG rows 122/123; root 99f995a + this commit / opensource 12c602b + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
