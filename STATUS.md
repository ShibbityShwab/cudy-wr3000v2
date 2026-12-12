# STATUS (one page, <=80 lines)

**Updated:** 2026-12-12 20:05. **OWNER DIRECTIVE D297: upstream (OpenWrt/kernel) PARKED until our own local firmware is completely working. OWNER DECISIONS: SCOPE = A (D332: WPA2 4-way completes + EAPOL on air + client CONNECTED + reboot/recovery on stock firmware; data plane + WPA3 are documented firmware-side blockers) and the BOUNDED FIRMWARE-SIDE LANE is AUTHORIZED (D333).**

## Scope A - where we are (honest)

* **The box can and does deliver scope-A success:** on PASS-FULL boots the proven-env A111 baseline (module `20be382a`/2,202,536/110, deploy `da61e79f`/673,912/110, F1b, `PROOF_ENV ctl=0/ntm=2`) shows EAPOL msg1 on air, **WPA2 4-way complete, client CONNECTED=1**, A52 VALID-AP=1, A50 beacons high (900-1200, ap_beacons 420-490), data-tx completions 34+.
* **Reliability is NOT yet scope-A "completely working" (>=9/10).** The boot lottery is now largely characterised:
  * **Client-side factors (fixed by protocol v2b):** the workstation **MT7922** adapter degrades under repeated module-level reloads -> **PCI-level reset** (remove/rescan/modprobe, new ifindex) restores it; and its **802.11 power save must be OFF** (it was ON; it can revert on reload/interface-up) -> set and verify `Power save: off` every boot (REPORT 695/699, D348/D350).
  * **Residual box-side emission-variance class remains:** with client factors corrected (PCI reset + PS off + fresh boot), a low-emission boot still occurred (A9: ap_beacons=21, msg1 posted but client received nothing), while others pass (A8 PASS). The decoder15 emission-health memo (ea11c267) shows AP arm/template/interval state identical in HIGH/LOW boots and the A50 count difference is partly measurement pollution (neighbor-rate collapse/host load) + box/firmware activity.
  * **Honest v2b rate so far: 1/2** (A8 PASS, A9 FAIL); overall today with all protocol versions: 4 PASS-FULL boots observed (fire74/earlier, M1-A6, EC-B1, A8) vs many duds before the client corrections.

## Latest instrumentation / packages

* **Emission-health wave** `build/linux-kbuild/waves/round469-a111-emission` (wrapper `6a194190`/184,677 with round469 allowlist; rung `8aa475dc`/67,286 read-only EH ladder+D4/D9; pins/F1b/PROOF_ENV unchanged v14; WAVE-DIFF `81aa0930`; STAGE-MANIFEST `2cbeae9d`; selftests a55 53/0, witness 12/0, duration 6/0, beacon 9/0) + audited orchestration `build/audit/a118fix83/stage-fire-restore-a111-emission.sh` `ac4b4cef` (stage A111 pair, verify pins, timeout 600, preserve attempt, restore live A118 pair on every exit) + campaign driver `d5865598`.
* **2-class emission fire COMPLETE (D349):** HIGH boot (PCI reset) = PASS-FULL, beacons=991/ap=428; LOW boot (module-only reload) = PASS-STEP, beacons=165/ap=134, msg3=0; **EH snapshots byte-identical** (band0_trx 0x40, self 0xf00, mask 0xf00, b1_trx 0x33, mac8c4=0, mac920=0, savedmask 0), D9 f3 11 vs 4, H2D announce identical => LOW fails at client->AP msg2/msg3 (client TX state); no firmware emission gate implicated by captured rows.

## Other proven / decided

* **0x0B pre-class RX drop:** firmware-side (D296/D312/D313/D317); host lane closed; top suspects SMAC producer mask bit2 / per-VAP chain state; H2D table cannot reach pre-class RX.
* **DP data plane:** A111+fix80 `cfgpost_wait` eliminated band_ctx refusals (A49 8/0 vs 6/2) and produced nonzero DP completions, but round468's 4-way is unproven; **ICMP still fails on PASS-FULL boots** (ping rc=1; client_to_ap was 3 on one PASS boot) - DP RX/TX asymmetry follow-up.
* **WPA3-SAE lane CLOSED** as documented negative (D276) - needs the 0x0B firmware path if ever reopened.

## Package pins / records / bench

* Live A118 driver: module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121, patch 0088 `0a412953`; KAT 28/28, harness 55/55; canonical tree module `bffe25d5`; fix80 pair staged in artifacts-fix80 (`b67b6e91`/`88ff3a6a`, 122).
* A111 baseline pair staged at build/audit/a118fix72/artifacts (`20be382a`/`da61e79f`, 110); A111+fix80 pair in stockparity/artifacts-a111fix80 (`28edbe0a`/`1787bfc7`, 111).
* Records: REPORT through **700**, DECISIONS through **D350**, BENCH-LOG through **320**, campaign sheet has per-boot rows.
* Bench: `NO_SUPPLICANT`, bench-link PASS, recovery door READY; UART read-only; every fire attempt preserved; live A118 pair restored after every A111/A111+fix80 fire; no flash writes ever performed.

## Next action

1. **Cold REST cycle on the box** (power off several minutes), then re-run the v2b protocol; if the low-emission class disappears after rest, record bench-hygiene rest rule; if it persists, capture LOW/HIGH **EH D3-D9 rows** with the clean client protocol (round469 wave) and compare box-side state.
2. Then either (a) reach the scope-A rate with the corrected protocol and run the formal 10-boot campaign, or (b) take the honest rate + firmware-lane need to the owner if the box-side emission variance persists.
3. DP ICMP follow-up and round468-A/B with boot-class logging remain queued.
