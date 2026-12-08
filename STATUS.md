# STATUS (one page, <=80 lines)

**Updated:** 2026-12-08 11:55 (real host clock). PASS-FULL WPA2 remains achieved/repeatable. Data plane: protected
unidirectional paths are proven; the remaining gaps are the netif_rx/stack handoff for RX and the class-5 TX stall.

## Proven

* Clean-room hi5622 driver completes the WPA2 4-way (class-5 EAPOL mirror TX + DP RX eth lane + AP-start window);
  client CONNECTED with CCMP PTK/GTK (A33/A52/A53/A55 PASS-FULL, repeatable). Fire line: ctl=0 ntm=2 rvc=1 urie=5
  rate_probe=2, DATA_TX_CCMP=1, DATA_TX_USER=1, params 110.
* **Protected AP->client data RADIATES** (A80/A82: monitor prot_to_client=5-6, prot_client_extiv=5-6, min=max=98).
  Mirror path: user id + SW CCMP MIC-8 + FIFO (A78/A74b) and posts accepted; class-5 TX radiates ~one frame then stalls.
* **Client->AP protected data reaches the driver eth lane** (A82 rx-eth-wit ring: three 0x08000062 IPv4 98-B MSDUs).
* Client->AP ACK/RX of the client protected unicast frames reaches the driver; the kernel Icmp path still shows
  InMsgs/InEchos=0 - netif_rx/stack handoff or AP netdev identity is the remaining RX question (A83 planned witness).
* Static-ARP tools (bench-set-arp-arm) and the guaranteed-unicast generator (bench-unicast-send-arm) work on the box;
  host system wpa_supplicant must be stopped before a fire (A81 attempt5 connected first-try after 4 duds).

## Current gaps (REPORT 471/472, EV-646/647, D138/D139)

* RX: client ICMP echo MSDUs are delivered to the driver but the kernel does not see ICMP input -> netif_rx return-code
  witness + dev-name/ifindex (A83) to decide stack handoff vs AP netdev identity/address.
* TX: class-5 protected frames radiate only the first of repeated sends -> per-send hcc/completion state and a post
  cadence/kick fix (A83 HCCS snapshots).
* A83 attempts 1-2 dudded (no auth/assoc; and a boot/deploy race after a reboot-trigger failure) - retry on a clean boot
  with an explicit box-reachability wait before starting the wrapper.

## Next action (final round)

1. Clean-boot A83 retry: confirm `/proc/uptime` fresh + box reachable before launching; host system supplicant stopped.
2. Read A83 SNMP0->SNMP1 Ip/Icmp/Udp deltas + A83 RXW0/RXW1 + A83 DEV + A83 HCCS; then close RX via netif_rx/dev
   fix and TX via class-5 cadence.
3. After the data plane: multi-client/robustness, WPA3 (needs firmware BIP/mgmt-crypto decode), OpenWrt target/DTS/
   image + docs/upstream.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; no leftover host fire processes; host wpa_supplicant stopped.
* Box up on the A82b module (16ed38d3/2,157,940/110, deploy 96a8000d/657,052/110, patch 0064).
* Latest records: REPORT 472, EV-647, D139, BENCH-LOG row 94; root 0ce66b9 / opensource 945969c.
