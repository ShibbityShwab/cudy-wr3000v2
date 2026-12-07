# STATUS (one page, <=80 lines)

**Updated:** 2026-12-08 00:05 (real host clock). PASS-FULL is achieved and repeatable (WPA2 4-way + client
CONNECTED with CCMP keys). The remaining wall is AP->client delivery of PROTECTED DATA MPDUs.

## Proven (evidence in REPORT 440/441/443/448/450, EV-617/618/620/625/627)

* The clean-room hi5622 driver completes the WPA2 4-way: hostapd msg1/msg3 through the class-5 direct-path
  mirror (A60), client msg2/msg4 through the DP RX Ethernet lane (A61 + A65 EAPOL-v1 accept), A62 arm helper,
  A63/A64 AP-start bounded RX window; client CONNECTED with CCMP PTK/GTK (A33/A52/A53/A55 PASS-FULL),
  repeatable on multiple cold boots. Winning line: ctl=0 ntm=2 rvc=1 urie=5 rate_probe=2, params 110, DATA_TX_CCMP=1.
* A66 RX data lane works: client->AP non-EAPOL Ethernet MSDUs are delivered to the AP netdev (ARP etc.).
* A68c software CCMP TX on the mirror is verified (independent KAT, params 110).

## Current wall (REPORT 450/451, EV-627/628, D118/D119)

* The mirror POSTS the encrypted protected data (raw witness rows ccmp 2->9 across the static-ARP ping window)
  but the client netdev/station sees NOTHING (rx delta 0; client TX retries +112). Unprotected EAPOL on the same
  class-5 path IS received (that is how the client connects).
* Client-side drop counters cannot decide this: mt7921e does hardware CCMP-128 RX, so MIC/ICV failures are
  rejected below mac80211 and do not increment mac80211 counters (round341 audit NO-GO).
* Air capture is unavailable on this bench: single-radio client + single-radio AP; mon0 up forces wlan0 down.

## Next action

1. Host-only decode (running): options to prove/obtain protected-data delivery - client mt76 hardware counters,
   forcing client software crypto, AP-side TX/ACK completion evidence for class-5 posts, and data-path A69
   (software CCMP on the NORMAL data path, test radiation post-A56). Deliverable build/audit/protected-delivery-next.md
   with a minimal A69 spec.
2. Then one attended fire with the chosen A69 (PASS = client ping replies / A53 W7 both directions).
3. After the data plane: multi-client/robustness, WPA3 (needs a firmware BIP/encrypted-mgmt decode), OpenWrt
   target/DTS/image + docs/upstream.

## Bench rules / state

* wlan0 MUST be NetworkManager-unmanaged persistently: /etc/NetworkManager/conf.d/99-bench-wlan0-unmanaged.conf
  (`[keyfile] unmanaged-devices=interface-name:wlan0`); otherwise NM hijacks the client mid-fire (no-assoc duds).
* Bench link PASS; recovery door READY; UART read-only; A49 restore point round298-a48.
* Last frozen fire: round340-a68c-rawdiag (module A68c a306e6f4/2,140,316/110, deploy e0d19905/652,668/110).
* Latest records: REPORT 451, EV-628, DECISIONS D119, BENCH-LOG row 77; root 877a350 / opensource d1fa25c.
