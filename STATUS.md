# STATUS (one page, <=80 lines)

**Updated:** 2026-12-08 12:05 (real host clock), end of the 20-round goal budget. PASS-FULL WPA2 remains achieved/
repeatable. Data plane: both protected directions reach the medium/driver; the last gaps are the kernel RX handoff and
the class-5 TX cadence. The immediate blocker is bench duds (5 of the last 6 fires did not connect).

## Proven

* Clean-room hi5622 driver completes the WPA2 4-way (class-5 EAPOL mirror TX + DP RX eth lane + AP-start window);
  client CONNECTED with CCMP PTK/GTK (A33/A52/A53/A55 PASS-FULL, repeatable on multiple boots). Fire line: ctl=0 ntm=2
  rvc=1 urie=5 rate_probe=2, DATA_TX_CCMP=1, DATA_TX_USER=1, params 110.
* **Protected AP->client data RADIATES** (A80/A82: monitor prot_to_client=5-6, prot_client_extiv=5-6, min=max=98): the
  class-5 mirror works with the STA user id + SW CCMP MIC-8 + the A74b FIFO, but repeated sends radiate only the first
  frame (class-5 slot/completion stall; hcc golden=1, no EBUSY in the last run).
* **Client->AP protected data reaches the driver eth lane** (A82 rx-eth-wit ring: three 0x08000062 IPv4 98-B MSDUs =
  the client ping echoes; i=0x800=27). The kernel still shows Icmp InMsgs/InEchos=0, so the last RX gap is the
  netif_rx/stack handoff or the AP netdev identity/address - not the RF/AX/decrypt path.
* Bench tools: bench-unicast-send-arm (guaranteed AP->client raw unicast; LEN arg) and bench-set-arp-arm (static ARP
  for the box) work; the host system wpa_supplicant must be stopped before a fire (A81 attempt5 connected first-try
  after 4 duds when it was running).

## Current blocker (REPORT 472/473, EV-647/648, D139/D140)

* Bench dud streak: 5 of the last 6 fires did not connect (A83 attempts 1-3: no auth/assoc; boot/deploy race with 66
  beacons; clean-boot retry silent). Client radio was reset (mt7921e reload -> phy#2/ifindex 99) and scans the AP;
  the host system wpa_supplicant is stopped; bench link PASS; recovery READY. This must be cleared before further
  data-plane reads (candidate: host reboot + AP beacon verification before the client start, then the A28 auth-response
  lane if the duds persist).
* The staged/audited `round356-a83` package (SNMP Ip/Icmp/Udp deltas around the client ping, rx-eth-wit deltas, box
  dev/address identity, per-send hcc_status) has NOT produced data yet - it needs a valid connected run.

## Carry-forward (next goal budget)

1. Bench dud triage (5/6): host reboot candidate; verify own HT20 beacons and AP-UP before the client start; check the
   client auth-response timing (A28 lane) if duds persist; keep the system supplicant stopped.
2. Run the staged/audited `round356-a83`; read A83 SNMP0->1 Ip/Icmp/Udp deltas + A83 RXW0/1 + A83 DEV + A83 HCCS.
3. Close RX: netif_rx return-code + delivering-dev-name witness (A82b row extension); fix the handoff/netdev identity.
   Close TX: class-5 post cadence/kick fix from the per-send hcc snapshots.
4. Then multi-client/robustness, WPA3 (needs the firmware BIP/mgmt-crypto decode), OpenWrt target/DTS/image +
   docs/upstream.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; no leftover host fire processes; host wpa_supplicant stopped.
* Box up on the A82b module (16ed38d3/2,157,940/110, deploy 96a8000d/657,052/110, patch 0064, KATs 18/18, harness 55/55).
* Latest records: REPORT 473, EV-648, D140, BENCH-LOG row 95; root 52d2d25 / opensource 777ade2.
