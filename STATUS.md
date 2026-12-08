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

* **The DP TXQ lane accepts and completes vendor-exact plaintext-Ethernet MSDUs but never transmits them** (A98, round371-a98: DTX posts
  42->44, completed 32->34 after two box pings, TXE ctl eth_len|0x00200000 bit-identical to the vendor; monitor flat at the 2 EAPOL
  frames, client link RX flat, box ping 0 replies). The host side is now vendor-exact per the A97 descriptor decode - the missing element is
  the firmware-side AP data-path context (the station/user/TXQ/rate/key objects the firmware needs to schedule a TXQ fetch).
* **Next (host-only decode, no blind fires):** compare the vendor H2D AP-assoc station setup (the g0/id7 user_add family, the TXQ block
  publish, the rate/BA objects, the 0x0078 key-context writes user+0x310 cipher/+0x311 keyindex) against ours to find the object the TXQ
  scheduler needs; then a targeted H2D/driver change + audited fire. RX remains fully proven; PASS-FULL stable; the class-5 carrier
  (intermittent protected-data radiation, never received) is not the path.
* Then: ping both ways, multi-client, WPA3, OpenWrt/DTS/docs.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
