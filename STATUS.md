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

* **TX data plane proven (attempt-7 class; deliverable: `next/trackA/TX-DATA-PLANE-PROOF.md`, sha 4f534a02);
  wedge lane FROZEN per expert decision D187** - probe-era repeatability remains boot-dependent (1 probe-PASS-but-no-air,
  ~5 wedge boots, duds); cfg 0x0516 experiment negative twice (second time with handler-run proof b146c 0->1); cfg 0x0515
  rejected; A112-4 firmware instrumentation deferred; strict probe-first gate (patch 0088) queued for the next data-plane
  session.
* **WPA3-SAE + PMF lane (D189/D190): bring-up package READY to fire.** Firmware decode (a116a/a116b): IGTK keyid 4/5
  suites 6 (BIP-CMAC-128, hostapd PMF default) / 13 supported via mgmt mask 0x3840; GCMP-128/256 data ciphers supported;
  BIP-GMAC 11/12 NOT (WPA3-192 out); SAE is host-side; firmware does no 802.11w software -> host runs 802.11w. A118
  patch 0087 (module `6de1b06c`/2,230,844/111, deploy `a20df192`/685,080, report sha 4a4e9406, patch sha 67c1f379)
  forwards non-OPEN/SHARED auth to cfg80211/hostapd for SAE and sets the Protected bit on robust mgmt for MFP STAs
  (fail-closed); IGTK suite 6 -> 0x0078/0x0079 verified; KAT 28/28, harness 55/55; configs in build/hostapd-fixtures/.
  NEXT: freeze round390-a118 (unchanged audited A33 fire line + A118 module + WPA3 hostapd conf + SAE supplicant profile),
  audit, ONE attended fire; acceptance A33 SAE 4-way PASS/CTRL-EVENT-CONNECTED, A69 protected mgmt (P bit, +16 B MMIE),
  add_key idx=4 cipher=0xfac06 + set_default_mgmt_key idx=4 cipher=0x6 (defmgmt_ok=1), client ping/RX (healthy boot).
  Known gaps: HW MMIE append unproven on-air; RX MMIE enforcement absent (bring-up only); RSNXE absent -> sae_pwe=0;
  A115 wedge can still fail ping.
* **OpenWrt PR-1 package REFRESHED (D188/D191; A119):** the target scaffold already existed (hisilicon/luofu 77 files,
  715-line DTS, image recipe, 66-patch stack incl. the v2 30-patch form). PR-1 is ready to post modulo owner-only gates:
  (a) real legal name/e-mail for the kernel DCO Signed-off-by + MAINTAINERS entry, (b) owner approval of the v2 30-patch
  form as the posted form; plus one attended bench gate: boot a target-built image on inactive pair B (recovery armed,
  Path-B bootstrap) and run platform_do_upgrade with rollback test. The rebuilt L0 image is 6,267,199 B sha 27d2b9fe
  (deterministic, CONFIG_WERROR=y, never booted/NOT FLASHABLE; delta vs old L0 b991f4c4 = the five PR-gate CMDLINE
  changes + removed bench base-files).
* **Bench:** host MT7922/mt7921e reset mandatory before every fire; bound every fire with `timeout 600`; preserve each
  attempt in its own `prior-*` subdir. Latest: tree HEAD module A118 `6de1b06c`/111 params (base A115-fix5 preserved at
  /tmp/a118/baseline-art/); waves round385-a111 (success), round386-a112, round387-a113, round388-a114, round389-a115;
  records REPORT 507-522, EV-682-697, D175-191, BENCH-LOG rows 129-140; root 41a26cc + this commit / opensource
  dc75952 + this commit.

## Bench state

* Bench link PASS; recovery TFTP armed; UART capture stopped; host system wpa_supplicant stopped; box healthy.
* Current module A84: 15e297df/2,162,160/110, deploy 5cf9c552/657,632/110, patch 0065, KATs 19/19, harness 55/55.
* Latest records: REPORT 476, EV-651, D143, BENCH-LOG row 98; root e4d5d0a / opensource 036cc35.
* Latest waves: round364-a91 (ladder), round365-a92 (small-payload ping).
