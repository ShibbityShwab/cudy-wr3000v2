# STATUS (one page, <=80 lines)

**Updated:** 2026-12-11. **OWNER DIRECTIVE D297: upstream (OpenWrt/kernel) PARKED until our own local firmware is completely working.** **OWNER DECISIONS 2026-12-11: SCOPE = A (D332) and the BOUNDED FIRMWARE-SIDE PATH IS AUTHORIZED (D333).** Primary plan: `opensource/docs/incoming/wifi-emission-control/LOCAL-FIRMWARE-COMPLETENESS.md`; campaign sheet `LOCAL-FIRMWARE-CAMPAIGN-2026-12-11.md`; decision brief `LOCAL-FIRMWARE-DECISION-BRIEF.md`.

## Scope A - the definition of "completely working" (owner-approved)

* **WPA2 4-way completes + EAPOL on air + client CONNECTED + reboot/recovery reliability on stock firmware.**
* **Bidirectional data (ping) and WPA3 are OUT of the stock-firmware gate** - they are documented firmware-side blockers and are targets of the authorized firmware lane:
  * DP TX rptr/consumer stall: driver completes only when the device per-user TX-cell rptr advances; on a GOOD boot sessions showed posts=16 completed=0 full=27 (REPORT 672/673).
  * 0x0B pre-class RX drop: host lane CLOSED (D276/D296); decoder consensus says pre-class/log-free in firmware (D312/D313/D317).

## Proven state (the baseline for scope A)

* **Proven-env A111 baseline** (module `20be382a`/2,202,536/110, deploy `da61e79f`/673,912/110, patch 0082 `a3c58ddf`, F1b; orchestration `build/audit/a118fix72/stage-fire-restore-a111.sh` `75241bf3`, PROOF_ENV MGMT_CTL_PARITY=0 / DATA_TX_NOTIFY_MODE=2): a **GOOD boot** shows **EAPOL msg1 ON AIR** (MONPCAP 131-B FromDS hdr24 `aaaa03000000888e`), **WPA2 4-way COMPLETE**, **client connected=1**, A52 VALID-AP=1, A28 witness src=direct.
* Boot-class distribution (proven-env, measured): **GOOD 2 / no-air 2 / assoc-no-4way 2 / client-dud 1** (client-dud = original 0x0B pre-class class, client "SME: Authentication timed out").
* Live A118 driver (restored after every A111 fire): module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121, patch 0088 `0a412953`; KAT 28/28, harness 55/55.

## Authorized firmware lane (D333) - bounded

* Patches on the already-staged **F1b** image (stock + 89-byte diff) targeting (1) DP TX rptr/consumer stall, (2) pre-class 0x0B admission drop.
* Every changed image needs: written patch plan -> independent audit -> recovery-gated fire (inactive pair B, no blind writes, human at bench); decoder15 follow-up memo on the DP TX fetch consumer is in flight (`build/audit/a118fix79-dp-txfetch-decode.md`).

## Instrument / next host-side step

* Wave v13 (`round467-a111-rebaseline`, rung `debed4ca`): adds **DP-COMPL in-window sampler + classification** (NO_SUBMIT / SUBMITTED_NO_COMPLETION / COMPLETION_OK / DROPS_FULL) at the A96/ping phase; staged sandbox `d73eaaa8`.
* Next: **audit v13 -> GOOD-boot classification fire** (repeat until GOOD) to confirm the DP stall in-window; then **A118-baseline boot-0 qualification** (A118-fix71b + PROOF_ENV + fix75/fix76 instrument) and the **M1 rate campaign** under scope A.

## Records / bench

* REPORT through **674**, DECISIONS through **D333**, BENCH-LOG through **294**, EVIDENCE-INDEX via `tools/gen-ledger-index.py`; root `6aff66e` / opensource `863b3d8d` (pushed, check-repo PASS).
* Bench: `NO_SUPPLICANT`, bench-link PASS, recovery door READY; UART read-only; no flash writes performed; every fire attempt preserved and the live A118 state restored.
