# STATUS (one page, <=80 lines)

**Updated:** 2026-12-12 20:45. **OWNER DIRECTIVE D297: upstream (OpenWrt/kernel) PARKED until our own local firmware is completely working. SCOPE = A (D332: WPA2 4-way completes + EAPOL on air + client CONNECTED + reboot/recovery on stock firmware; data plane + WPA3 are documented firmware-side blockers); BOUNDED FIRMWARE-SIDE LANE AUTHORIZED (D333).**

## Scope A - honest state after the full 2026-12-12 sweep

* **Capability proven:** the proven-env A111 baseline (module `20be382a`/2,202,536/110, deploy `da61e79f`/673,912/110, F1b, `PROOF_ENV ctl=0/ntm=2`) delivers **EAPOL msg1 on air + WPA2 4-way complete + client CONNECTED=1** on PASS-FULL boots (`A52 VALID-AP=1`; A50 beacons 900-1200 / ap_beacons 420-490; data-tx completions 34+). Repeatedly observed (fire74/earlier, M1-A6, EC-B1, A8).
* **Reliability not yet "completely working" (>=9/10).** Two failure classes remain and both are **box-side AP boot emission/TX variance**:
  * **LOW-emission boots** (A50 `ap_beacons` 9-143 vs 420-490 on PASS boots) - the AP's own beacon/data-TX path is degraded at boot; they fail at msg1 completion (`data-tx completed=0`, PARTIAL-TX) or client auth (VALID-AP=0).
  * The **A111+fix80** host-side `cfgpost_wait` fix still works (band_ctx 8/0, zero refusals) but the round468 4-way stays unproven because its test boot was LOW.
* **Host-side levers exhausted for the lottery:** client-side factors WERE found and fixed (workstation **MT7922** needs a **PCI-level reset**; client **802.11 power save must be OFF** and verified); but cold rest, warm/cold cycles, post-boot settling, module variants, and the fix80 host fix do not change the low/high boot lottery. The A50 "low" class also correlates with neighbor-beacon collapse/host load (decoder15 memo `ea11c267`), i.e. part measurement, but the failures are real (client never connects).
* **2-class emission fire COMPLETE (D349):** HIGH boot (PCI-reset client) = PASS-FULL `beacons=991/ap=428`; LOW boot (module-only reload) = PASS-STEP `beacons=165/ap=134`, msg3=0; **EH read-only snapshots byte-identical** in both (band0_trx 0x40, self 0xf00, mask 0xf00, b1_trx 0x33, b1_54/58 0xff, mac8c4=0, mac920=0, savedmask=0); D9 f3 11 vs 4; H2D announce identical => LOW fails at client->AP msg2/msg3; no firmware emission gate visible in the captured rows.

## Owner decision needed (D352)

**Option 1 - continue the authorized firmware lane** on the AP boot-emission/data-TX variance: read-only first (per-boot firmware event/UART log ids, AP-start/emission-path state beyond the current capable registers), then a written patch plan + audit before any firmware patch. This is the only path to a genuinely deterministic box.
**Option 2 - documented boot-quality retry protocol for M1:** fire -> classify -> if LOW, discard the attempt (preserved) and reboot-retry up to N; count only high-activity boots as attempts. This would demonstrate scope A on the bench but the claim is conditional on retry.

## Packages / pins / records / bench

* **Emission wave** `build/linux-kbuild/waves/round469-a111-emission`: wrapper `6a194190`/184,677 (round469 A33 allowlist), rung `8aa475dc`/67,286 (read-only EH ladder+D4/D9), pins/F1b/PROOF_ENV unchanged v14, WAVE-DIFF `81aa0930`, STAGE-MANIFEST `2cbeae9d`, selftests a55 53/0, witness 12/0, duration 6/0, beacon 9/0; orchestration `build/audit/a118fix83/stage-fire-restore-a111-emission.sh` `ac4b4cef`; campaign driver `d5865598`.
* Proven scope-A package `build/audit/a118fix72/` (round467 + A111 pair incl. stage/restore scripts); A111+fix80 package `build/audit/a118fix81/` (round468, module `28edbe0a`/2,203,648/111, deploy `1787bfc7`/674,456/111).
* Live A118: module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121, patch 0088 `0a412953`; KAT 28/28; harness 55/55; canonical tree module `bffe25d5`; fix80 pair in artifacts-fix80 (`b67b6e91`/`88ff3a6a`, 122).
* 0x0B pre-class RX drop: firmware-side (D296/D312/D313/D317), host lane closed. WPA3-SAE: documented negative (D276).
* DP data plane: completions healthy on PASS boots (34+), **ping/ICMP still fails** (ping rc=1; client_to_ap was 3 once) - DP RX/TX asymmetry follow-up.
* Records: REPORT through **702**, DECISIONS through **D352**, BENCH-LOG through **322**, campaign sheet has per-boot rows.
* Bench left clean: `NO_SUPPLICANT`, teardown applied, bench-link PASS, recovery door READY; every fire attempt preserved; live A118 pair restored after every A111/A111+fix80 fire; no flash writes ever performed; UART read-only.

## Next action

1. **Owner decision: Option 1 (firmware lane) or Option 2 (boot-quality retry protocol).**
2. Either way: prepare the read-only firmware-lane emission-variance investigation plan (per-boot firmware event/UART log-id capture around AP start, extended register pack beyond the current capable set) and queue it for audit.
3. DP ICMP follow-up and round468 A/B with boot-class logging remain queued.

## EH2 firmware-lane update (2026-12-12 22:15, after D355)

* **EH2 read-only package audited GO and fired 3 times** (wave round470-a111-eh2, wrapper f13ef27d, rung 497f44d0, campaign v3 24d4e18b; C2/C5-arm/C6 UNAVAILABLE-by-design; selftests 53/0,12/0,6/0,9/0; auditor clean sandbox accepted).
* **Boots:** E1 FAIL/quiet (A50 165/111, A33 FAIL no EAPOL post, band_ctx 0/0) - E2 PASS-FULL (A33 connected=1, A50 998/426, band_ctx 4/0, DP posts=42/49 completed=34/41) - E3 PASS-STEP (msg1=1 msg3=0, A50 184/146, band_ctx 8/0).
* **Analysis:** sub-3 counters state[0x60]/[0x68] scale with activity (6/12 < 25/52 < 53/110) and are NOT class discriminators; C3 SMAC bandctx 0x4118B0 pattern and C4 AC0-list-live track the failure class but reflect AP data-path ACTIVITY (symptom), not a repeatable stuck-state. MAC+0x8C4/+0x920=0 in all classes. C8-OAM frames=0 (host-side delivered-D2H-buffer read hook missing).
* **Decoder15 go/no-go applied: NO-GO for a firmware-patch plan on this evidence.** Next: implement the host-side D2H delivered-buffer/OAM-log payload hook (firmware log ids 0x103 vs 0x11C), re-run EH2 FAIL/PASS capture, re-apply go/no-go; in parallel continue the M1 retry-protocol v3 campaign (counted 0/4 so far).

## Next action

1. Build the host-side D2H delivered-buffer read / OAM-log payload hook (C8-OAM real capture) and re-run the EH2 FAIL/PASS capture; then re-apply decoder15 go/no-go (firmware patch only with written plan + audit + owner approval).
2. Continue M1 retry-protocol v3 counted attempts (client PCI reset + PS off verified per boot) to establish the honest scope-A rate.
3. DP ICMP follow-up and round468 A/B with boot-class logging remain queued.
