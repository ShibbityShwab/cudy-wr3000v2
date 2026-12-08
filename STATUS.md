# STATUS (one page, <=80 lines)

**Updated:** 2026-12-08 10:15 (real host clock). PASS-FULL WPA2 remains achieved/repeatable. The data-plane wall is
now localized to ONE missing source: the AP never emits unicast data frames toward the client.

## Proven

* Clean-room hi5622 driver completes the WPA2 4-way (class-5 EAPOL mirror TX + DP RX eth lane + AP-start window);
  client CONNECTED with CCMP PTK/GTK (A33/A52/A53/A55 PASS-FULL, repeatable). Current fire line: ctl=0 ntm=2
  rvc=1 urie=5 rate_probe=2, DATA_TX_CCMP=0/1, DATA_TX_USER=1, params 110.
* Client->AP data lane works (sta-ops data_eth advances; client IPv4/ARP MSDUs delivered to the AP netdev).
* Mirror capture/post path is healthy: A75 diag `enq_mcast=9 enq_unprot=2 post_ok=11 build_fail=0 post_fail=0`;
  the FIFO is concurrency-safe (A74b) and the CCMP MIC-8 path is verified (A69) when DATA_TX_CCMP=1.
* Class-5 carrier: no Protected-data-unprotected issue at the mirror - multicast/protected frames are posted;
  the A70 STA-user lever (user id in ctl[9..10]) is wired and witnessed (`user=`), pending a unicast source.

## Current wall (REPORT 459/460, EV-636/637, D127/D128)

* A75: `enq_uni=0` - NO unicast protected frame ever reaches hdtx_send/mirror capture, while post path is fine.
  The AP kernel never replied to the client ARP/ICMP (box ARP cache empty after the traffic step), so no
  unicast AP->client frame exists to mirror. The client->AP direction works.
* A75 fire wrapper hung overnight at `wait $BOX` (ssh stuck >8h in S state) after the rung finished; box was
  healthy (uptime continuous). Evidence recovered from box-out.log. Wrapper needs ssh keepalive/timeout hardening.

## Next action (requires operator at bench)

1. Wrapper hardening: ssh ServerAliveInterval/ConnectTimeout, kill stuck ssh, timeout the `wait $BOX`, and a
   rung-level watchdog - so an unattended/hung fire cannot leave the harness stuck.
2. Box-side TX instrumentation after client connect: `ip -s link show wlan0`, `/proc/net/arp`,
   `/proc/net/snmp` Icmp/Arp before/after the client ping, plus the A75 enq counters - determine why the AP kernel
   does not generate ARP/ICMP replies toward the client (netdev local-delivery / AP-mode stack question).
3. Guaranteed unicast generator: e.g. box sends a raw unicast data frame to the client (AF_PACKET/echo server) so
   the mirror gets a unicast Protected frame; then re-test the A70 user lever + FIFO with the wire witness.
4. After the data plane: multi-client/robustness, WPA3 (needs firmware BIP/mgmt-crypto decode), OpenWrt
   target/DTS/image + docs/upstream.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; no leftover host fire processes.
* Box is up (uptime continuous since the A75 boot); its module keepalive budget is exhausted (harmless);
  wlan0 on the host is persistently NetworkManager-unmanaged (conf.d 99-bench-wlan0-unmanaged.conf).
* Last frozen fire: round348-a75 (module 3ab7c2e5/2,156,524/110, deploy 7bfca35b/656,300/110, patch 0062).
* Latest records: REPORT 460, EV-637, DECISIONS D128, BENCH-LOG row 86; root 94943d4 / opensource 6c2b1da.
