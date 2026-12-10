# STATUS (one page, <=80 lines)

**Updated:** 2026-12-13 (real host clock). **TX data plane PROVEN** (deliverable locked); **WPA3-SAE lane CLOSED as documented negative (D276; final report published); ORIGINAL 0x0B delivery defect FULLY CHARACTERISED and FIRMWARE-SIDE CLOSED (D284: R1/R2/R3 all ruled out).**

## Proven (locked deliverables)

* **TX DATA-PLANE PROOF (locked):** round385-a111 attempt7, module 20be382a - A33 PASS-FULL, A96 ping 2/2,
  A69 prot_to_client=39. Deliverable: `next/trackA/TX-DATA-PLANE-PROOF.md` sha 4f534a02 (repeatability caveat:
  class-5 direct carrier is boot-intermittent; wedge lane frozen per D187).
* **RX fully proven** (A85/A86/A88/A92; static ARP + fw4 input accept + client PS off).
* **WPA3-SAE bring-up (host-SME ap_mlme=2):** client SAE auth+assoc on healthy boots; hostapd msg1 posts
  (A33 eapol_posts=4 eapol_tx=4 msg1=4); fix37c publish-first ordering verified; **carrier HAS radiated once**
  (round437-a118fix39d: A69 eapol_to_client=2 min=max=155 FromDS + hostapd RSN Message 1/4 PMKID x3) but the client
  had no station context that boot.
* **Firmware decode (WPA3 lane):** g0-id6 handler CA 0x601FC-0x608B8; route selector ctl[4] at 0x602B4
  (ctl[4]!=1 -> CA 0x60860 fallback -> class-5 queue manager CA 0xBFE54 -> enqueue [band+0xD78] -> drain 0xB889E ->
  publish 0xB8820 -> submit 0xB8528; ctl[4]==1 -> class dispatch, class 0/5 -> 0x60332 descriptor lane).
  Round437 radiation came from the fallback/class-selector path (parity=0 => ctl[4]=0). Memos
  build/audit/a118fix51-decode.md (df8b0a6b), a118fix56-decode.md (4945c090), a118fix58-decode.md (3d85b810).

## WPA3 lane - host levers EXHAUSTED (all wire-verified, all negative)

* **V2** ctl[7]=0x50 on the L3' re-post: applied (cls5h st=4 rpctl=01/00/50) - class-5 chain flat.
* **V1** deferred cadence (CLS5_RP_DELAY_MS, guarded work item): verified dfr=4/4/0 no inline re-posts, all stamped -
  chain flat.
* **V5** ctl[4]=0x00 (fallback route) on the L3' re-post: verified rpctl=00/00/50 on the wire - chain flat AND
  cls5qd shows the per-class queue [band+0xD78..D84]/credit/window/desc identical pre/post, 0x01F3 ev flat
  => **CA 0x60860 fallback NOT taken**: the host-side emission lane through the g0-id6 mirror/post family is exhausted.
* **Option A carrier lane (fix61, guarded, exactly one bounded frame/msg1):** lane RAN on 4/4 boots (sticky hls=1,
  incl 2 msg1-complete boots and 1 auth-delivering boot ap_posts=6) and **0x888e on air: 4/4 silent**.
  Round437's radiation remains the only observed one (original carrier path, rare boot class).

## Current package

* Driver **A118-fix61**: module `5c6aae73`/2,347,804/119 params; deploy `1377d1bb`/734,652/119; patch 0088
  `e18e8fa0` (231,025 B, 5428 lines, 106 hunks, 20 files); report `3f27cd2d` (redacted); pins `1af232f1`.
  FULL KAT 28/28 exit 0 (TrackA-5 87/87, A68 116/116, A60 13/13, A56 24/24), harness 55/55.
* Wave **round459-a118fix61**: wrapper `bb229eb6`/182,432; rung `5fc2fb40`/49,795; launcher `444a8751`/4,748;
  selftest `3fde14b4` 53/53; manifest `7c70c6a0` (audited GO). Prior waves round457-a118fix59, round458-a118fix60.
* Records: REPORT through 615, DECISIONS through D275, BENCH-LOG through 234, root d181f0e / opensource a7152da3.

## Next action (D276: deliverables finalised; owner gates remain)

1. **WPA3-SAE lane CLOSED (D276):** final report **\`opensource/docs/incoming/wifi-emission-control/WPA3-SAE-LANE-FINAL.md\`**
   (sha 486029e0) - positives, the full negative chain (V1/V2/V5 + option-A carrier lane 5/5 silent, all wire-verified,
   cls5qd proof the CA 0x60860 fallback is not taken) and the firmware decode. No host-side lever remains.
2. **TX data plane PROVEN and locked:** \`next/trackA/TX-DATA-PLANE-PROOF.md\` present (5339 B, sha 4f534a02...,
   round385-a111 attempt7: A33 PASS-FULL, A96 ping 2/2, A69 prot_to_client=39; boot-intermittency caveat).
3. **ORIGINAL 0x0B DELIVERY DEFECT - FIRMWARE-SIDE CLOSED (D284):** firmware->host unicast mgmt auth (subtype 0x0B) delivery is
   boot-class dependent. Characterisation: healthy msg1 boots deliver auth=2-5 (seen=17 ok=17 drop=0, filt=0x3c15 fv=1);
   no-auth boots deliver the same 17 mgmt frames with a VALID filter but ZERO auth-subtype frames (auth=0,
   auth_to_client=0 vs auth_from_client=15), while the firmware deposit path is live (dmesg dr0 in/deposited/notify=227/227/227,
   enable=1) and A27 routing words read w115=0x00/w40=0. R1 filter re-arm (D282), R2 per-VAP config (D282) and R3 H2D liveness
   kick (D284, r3=1/1/0/1 executed once) ALL FAIL to restore delivery => no host-side lever remains; the defect is firmware-side
   frame-class routing/delivery for subtype 0x0B. Remaining option: a firmware patch (explicit owner approval required, out of scope
   by default). Evidence: waves round462-a118fix64 (R1) and round463-a118fix65 (R3); REPORT 624-626.
4. **Current package:** A118-fix65 - module 7ed2c3ee/2,353,760/121 params, deploy 38bf888a/736,960/121, patch 0088 0dee3795,
   report 142f3011 (redacted; fix66b-corrected), pins 012b70b1 (redacted); full KAT 28/28 (A68 120/120), harness 55/55.
   **HOST-SIDE FILTER/BITMAP LANE CLOSED (fix66 decode, memo ff925cdb):** the mgmt RX filter is a plain subtype bitmask
   (bitmap = global_stypes | interface_stypes, hi5622_mgmt.c:618; firmware tests (filter>>subtype)&1 at CA 0x918EC);
   filt=0x3c15 includes bit 11 = subtype 0x0B (0x3c15 & 1<<11 = 0x800), coverage NOT boot-state-dependent => an R4
   filter-forwarding variant would be a no-op OR of an already-set bit and was correctly not implemented. Precisely:
   R1 NOT APPLICABLE (rearm=0/0/0/0 early-out), R2 NOT IMPLEMENTED, R3 executed exactly once (r3=1/1/0/1) and insufficient
   => the no-auth evidence is downstream of the filter: firmware-side 0x0B frame-class routing/host-list handling.
5. **Records current:** REPORT through 626, EVIDENCE-INDEX through EV-791, DECISIONS through D284,
   BENCH-LOG through 245; root 6280d41 / opensource 433dcf89.
3. **Owner-only gates (OpenWrt PR-1, D188/D191):** (a) real legal name/e-mail for kernel DCO Signed-off-by + MAINTAINERS;
   (b) approve the v2 30-patch posted form; (c) one attended Path-B bootstrap install on inactive pair B (recovery armed)
   + platform_do_upgrade rollback test. Rebuilt L0 image 6,267,199 B sha 27d2b9fe (NOT FLASHABLE, never booted).

## Bench state

* Bench link PASS; recovery door READY; UART capture stopped; host wpa_supplicant stopped; box healthy.
* Every fire: host mt7921e reset + NM unmanaged + box reboot + uptime/module check + recovery-card armed;
  bound with `timeout 600`; preserve every attempt under `prior-*`; independent audit before every fire.
