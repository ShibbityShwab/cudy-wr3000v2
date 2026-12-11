# STATUS (one page, <=80 lines)

**Updated:** 2026-12-11 (harness wall clock; host date renders year 2569 BE = 2026 CE). **OWNER DIRECTIVE D297: do NOT submit anything upstream (OpenWrt/kernel) until our own local firmware is COMPLETELY WORKING on the unit; PR-1 is PARKED.** Primary objective: LOCAL-FIRMWARE-COMPLETENESS (plan: `opensource/docs/incoming/wifi-emission-control/LOCAL-FIRMWARE-COMPLETENESS.md`; campaign sheet: `LOCAL-FIRMWARE-CAMPAIGN-2026-12-11.md`).

## Breakthrough (REPORT 658, D316) - the A111 WPA2 baseline now works on air

* **Proven-env A111 fire (MGMT_CTL_PARITY=0 / DATA_TX_NOTIFY_MODE=2)** via the audited orchestration (sha 75241bf3): the preserved A111 baseline (module `20be382a`/2,202,536/110, deploy `da61e79f`/673,912/110, patch 0082 `a3c58ddf`, F1b) put **EAPOL msg1 ON AIR**: MONPCAP 131-B FromDS, hdr24 `aaaa03000000888e`; A50 `mon_ok=1 eapol_mon=2 msg1_131=1`; A55 DIRECT-EAPOL `state=mirrored mirrored=47 prot=45 ccmp=45`; real dmesg `frame post 'data_eapol_direct'` rows.
* **WPA2 4-way COMPLETE, client CONNECTED:** A33 `eapol_posts=3 eapol_tx=3 msg1=1 msg3=2 client_eapol_rx=1 connected=1`.
* **The Dec-11 "no-air" was a HOST-LINE PROVENANCE REGRESSION** (the earlier rebaseline fires ran the non-proven env pair 1/1; attempt7/proven fires ran 0/2; verified independently by decoder15 + a3-regression ~0.95; D310/D316).
* Attempt preserved: `build/audit/a118fix72/fire-attempt-25691211T125459Z`; live A118 state restored after every fire (module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121, no backups, tree marker).

## Remaining gaps to "completely working" (in order)

1. **DATA PLANE still fails** (the prime target): A53 W7 `connected=1 but client_to_ap=0 ap_to_client=0`; A96 PING 2/0; A93 3/0; A69 `prot_to_client=0`. Decoded DP-lane stop: MAC class-ring consumer - AC0 fw-push `prod=db, status=0x8000 drained=0, dfd=2`, two unconsumed nodes (`node n0c=0x02000000, nE8=0`), `MAC band0+0x920 bit0` not investigated yet (A112 P3 family; a112/a110/decoder16 D-rows).
2. **A28 validity witness instrument:** on the proven-env fire A28_TXCOMP=0 (it counts 'mgmt TX completion' lines; the carrier used the DP lane) so the run grades INVALID although air/client evidence is positive. fix75 adds an explicit direct-post witness source (mgmt OR direct, never valid without a witness).
3. **M1 campaign (after 1-2):** 10 attended boots on the proven-env baseline; gate A1-A9 per the plan (WPA2 4-way + bidirectional ping/data + reboot reliability + recovery); WPA3 not in scope unless owner says otherwise.

## Decoder consensus (READ-ONLY sweep complete; D312/D313/D314/D315/D317)

* **0x0B no-auth drop is PRE-CLASS and firmware-side:** no FC-0xB0-keyed consumer (b2 6659bcfe); no H2D key reaches the pre-class route (a1 2b437dae); flag path exonerated (c1 b753f7cc); user/peer DB not an admission filter (b1 53671aa7; real admission = per-VAP MAC block 0x40042000/0x40062000); quarantine cannot explain (a106 0df8835d; smac_gate window row is boot-invariant, do NOT use). **Top suspects:** SMAC producer mask bit2 (CA 0x4B824 writes mask+0xE8=0x7C; discriminant phys `0x403FA0E8` vs 0x3B, saved `0x407FF12C`, ack `0x403FA0E4` 0xFFFFFFFF vs 4 - a4 d0ecd045) and per-VAP chain address state (factory vs netdev MAC; b1 pack A1-A5 incl dmesg `vap_set_mac`).
* **TX/msg1 path decoded:** req+0x22 gate passed; submitted-but-not-fetched signature for DP; class-5 chain maps/deciders in a112 (6a0380ae), a110 (0ac71617), decoder16 (3014343b); W4 "hcc-unavailable" is a host witness fallback (null datum, decoder8 2b553c8f); deposit counters are downstream of the g1/id13 post.

## Package pins / records

* Live A118 driver (restored after every A111 fire): module `bffe25d5`/2,356,664/121, deploy `9fe0d0bd`/738,200/121, patch 0088 `0a412953`; full KAT 28/28, harness 55/55.
* A111 baseline package: wave `build/linux-kbuild/waves/round467-a111-rebaseline` (wrapper `b77bfa0e`, rung `6ee48982`) + orchestration `build/audit/a118fix72/stage-fire-restore-a111.sh` `75241bf3` (PROOF_ENV 0/2, prefire gate exact 0/2).
* Records: REPORT through **659**, DECISIONS through **D317**, BENCH-LOG through **279**, EVIDENCE-INDEX (regenerate via `tools/gen-ledger-index.py`); root `ffcec45` / opensource `6c25be92` (pushed, check-repo PASS).
* Bench: `NO_SUPPLICANT`, bench-link PASS, recovery door READY; UART read-only; no flash writes performed.

## Next action

1. **fix75** (in flight): A28 validity witness fix + DP-lane AC0 decider rows + a written (not enabled) host-side DP recovery proposal; re-freeze wave v5; selftests/sandbox.
2. **a51-verify** diff-only audit of fix75, then **ONE attended classification fire** on the proven-env baseline (operator at bench, recovery armed, fresh cold boot) to classify the AC0 consumer stop with the new decider rows.
3. Then the smallest audited host-side step toward **ping 2/2**, then the **M1 10-boot campaign**. No upstream work; no firmware patch without explicit owner approval.
