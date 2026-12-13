# STATUS (one page, <=80 lines)

**Updated:** 2026-12-13 20:05.

**OWNER DIRECTIVE D297: upstream (OpenWrt/kernel) PARKED until our own local firmware is completely working. SCOPE = A (D332): WPA2 4-way + EAPOL on air + client CONNECTED + reboot/recovery on stock firmware; bidirectional data and WPA3 are documented firmware-side blockers; BOUNDED FIRMWARE-SIDE LANE AUTHORIZED (D333).**

## Scope A - honest state after the 2026-12-13 lever session and the D371 pickup correction

* **Capability proven on high-activity boot class:** EAPOL msg1 on air + WPA2 4-way complete + client CONNECTED (A33 PASS-FULL) on the live deployment - clean-room Linux 6.18.60 + hi5622 driver A118-fix71b (module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121).
* **Reliability still open:** M1 retry-v3 tally **7 PASS-FULL / 21 counted attempts** (7 PASS, 14 counted FAIL, 3 LOW/DUD discarded; latest R22, REPORT 737). Failure classes: LOW-emission AP boots (fail at msg1 completion or client auth) and high-activity boots where the 4-way stalls after msg1 (msg3=0).
* **Firmware-patch lane: NO-GO on current evidence** (D368): round476 wheel rows (cadence alive, poster byte 0 in both classes) and round477 D1-D8 rows (queues drained, credits idle) show no FAIL-only firmware stuck gate; the firmware OAM dev-log channel is boot-only (D360). Reopen only with new read-only evidence pinning a specific firmware gate.
* **Host-lever sequence (D369, owner-approved): corrected verdict (REPORT 741 / D371).** F0/F2/F3 ran 7 real fires; levers applied on the intended samples (`data_tx_mirror=1` on F2-3/F3-2, `ap_mlme_rate_word=1` on F3-2). **Zero PASS-FULL boots occurred**, so the data-plane success criterion (A96 ping 2/2, A53 W7 both legs on a connected client) was never exercised - the data-plane half of D370's negative is inconclusive, not negative. What the sequence does show: on 4 PASS-STEP boots (2 at mirror=0, 2 at mirror=1) the client received msg1 but the 4-way stalled at msg3=0/connected=0, so neither lever moved that wall. The package's own A52 context RESULT read INVALID on all 7 fires (RX witness missing) and the A53 data decider never emitted; REPORT 739/740 cited only A52 VALID-AP=1 for "valid".
* **Data plane (documented firmware-side blocker, beyond scope A):** DP TX posts complete only when the device rptr advances; ping fails on connected boots (DP RX/TX asymmetry). No valid data-plane sample exists for the levers.
* **WPA3-SAE:** documented negative (D276), out of scope.
* **Bench state (verified/repaired 2026-12-13 19:45-19:55):** bench link PASS after `tools/bench-link.sh --apply` (the adapter had been left NetworkManager-managed and stripped of both bench addresses); recovery door armed and READY; box up on our image at 192.168.1.1 (6.18.60, hi5622_wifi loaded with the F3-2 lever values, `/lib/modules/6.18.60/hi5622_wifi.ko` = lever deploy cf3e5f61/740,064/125 - the next audited fire re-scps and reboots; host canonical stockparity tree/artifacts = A118 `bffe25d5`/`9fe0d0bd`, 121 params, sha-verified, backups cleared); no host leftovers; every lever attempt preserved under `build/audit/a118fix98/fire-attempt-*`.
* **Records:** REPORT through **741**, DECISIONS through **D371**, BENCH-LOG through **360** (no fire in the pickup); M1 campaign sheet has per-boot rows.

## Next action

1. **Owner decision on the amended lever options (D371):** **A (recommended)** finish the already-approved lever test on the frozen audited round478 package under retry protocol v3 - fire F2 (mirror=1) and F3 (mirror=1+rate_word=1) until >=1 PASS-FULL boot (bounded cap; LOW/DUD discarded per D353), then judge A96 ping / A53 W7 / DP posts; **B** rebuild the same levers on the A111 proven baseline (D370 option 1) only under the same PASS-FULL rule; **C** new bounded 4-way-robustness host patch (D370 option 2); **D** accept the scope-A limitation and finish the M1 reliability record (D370 option 3).
2. **No further lever fires until that decision**; no firmware patch/flash; recovery armed before any fire.
3. DP ICMP follow-up and round468 A/B with boot-class logging remain queued behind the decision.
