# STATUS (one page, <=80 lines)

**Updated:** 2026-12-13 21:45.

**OWNER DIRECTIVE D297: upstream (OpenWrt/kernel) PARKED until our own local firmware is completely working. SCOPE = A (D332): WPA2 4-way + EAPOL on air + client CONNECTED + reboot/recovery on stock firmware; bidirectional data and WPA3 are documented firmware-side blockers; BOUNDED FIRMWARE-SIDE LANE AUTHORIZED (D333).**

## Scope A - state after the D372 lever retry campaign

* **Capability proven on a high-activity boot class:** EAPOL msg1 on air + WPA2 4-way complete + client CONNECTED (A33 PASS-FULL) on the live deployment - clean-room Linux 6.18.60 + hi5622 driver A118-fix71b (module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121).
* **Reliability still open:** M1 retry-v3 tally **7 PASS-FULL / 21 counted attempts** (7 PASS, 14 counted FAIL, 3 LOW/DUD discarded; latest R22, REPORT 737). Failure classes: LOW-emission AP boots (fail at msg1 completion or client auth) and high-activity boots where the 4-way stalls after msg1 (msg3=0).
* **Firmware-patch lane: NO-GO on current evidence** (D368): round476 wheel rows (cadence alive, poster byte 0 in both classes) and round477 D1-D8 rows (queues drained, credits idle) show no FAIL-only firmware stuck gate; the firmware OAM dev-log channel is boot-only (D360). Reopen only with new read-only evidence pinning a specific firmware gate.
* **Host-lever lane: CLOSED NEGATIVE for the data plane (D373, REPORT 742).** The D372 retry campaign (F2 5 boots, F3 3 boots) produced **zero PASS-FULL boots for F2** and the campaign's only PASS-FULL boot under **F3 (mirror=1 + rate_word=1)** after an owner cold rest (A50 ap_beacons=488, A33 connected=1). On that valid connected sample the data plane is still dead both ways: A96 box->client ping 0/2, A67 client->AP ping 0/3, A53 W7 0/0, DP data-tx posts=8 completed=2 with 6 quarantined, client RX only 8 EAPOL/MSDU frames while the AP station counters show client->AP rx=390 pkts/47,198 B vs AP->client tx=83 pkts/140 retries/10 failed => the failing leg is the AP->client protected-data TX path (the D331 TX-completion/consumer stall). The A52/A53 decider stayed INVALID on every fire (in-run RX witness missing), so the data judgment rests on A96/A67/A84/A55/A50. The levers do not regress scope A (the PASS-FULL boot happened with them applied).
* **Cold rest is the working bench-period remedy:** four consecutive LOW boots (AP beacons 11-26) did not clear with warm reboots; the owner's power-cycle restored activity (next boot 107, then 488).
* **Data plane (documented firmware-side blocker, beyond scope A):** AP->client protected-data TX completions stall; client->AP frames do reach the AP station counter. WPA3-SAE remains a documented negative (D276).
* **Bench state (2026-12-13 21:45):** bench link PASS, recovery door READY; box up on our image at 192.168.1.1 (6.18.60) running the F3 lever module (mirror=1 rate_word=1) with the lever deploy cf3e5f61/740,064/125 in `/lib/modules` (the next audited fire re-scps and reboots); host canonical stockparity tree/artifacts restored to A118 `bffe25d5`/`9fe0d0bd` (121 params, sha-verified, backups cleared); every attempt preserved under `build/audit/a118fix98/fire-attempt-*`; per-boot campaign CSV at `build/audit/a118fix98/lever-retry-campaign.csv`; UART capture stopped; no host leftovers.
* **Records:** REPORT through **742**, DECISIONS through **D373**, BENCH-LOG through **361**, EVIDENCE-INDEX through **EV-796**.

## Next action

1. **Owner decision (D373):** (a) continue the approved M1 retry-v3 scope-A reliability record; (b) a new bounded 4-way robustness host patch (D370 option 2); (c) accept the scope-A limitation and document the data plane/WPA3 as firmware-side blockers (D370 option 3).
2. **No firmware patch/flash; no further lever fires in this lane;** recovery door armed before any fire; every attempt preserved.
3. DP ICMP follow-up stays queued behind that decision.
