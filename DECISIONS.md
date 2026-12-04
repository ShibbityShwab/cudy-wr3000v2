# DECISIONS - the open calls (owner: you). Keep this file short; one line per decision.

**Updated:** 2026-12-03 17:50

| # | decision | options | recommendation | status |
| --- | --- | --- | --- | --- |
| D1 | Next bench session? (NOTE 2026-12-03: the session ran - Fire A, P2 x2 and a control; entry witness measured; next fire only after the Phase-8 arm patch) | (a) yes, Fire A read-only + P2 host-side admission (SET_MAC_TWICE=1 only; ROLE_TEMP_WRITE=NO - probe audit); (b) Fire A only; (c) no session yet | **(a)** - Fire A is zero-write with the corrected reads; P2 is the strongest untested host lever (reduced scope) and could finish with no firmware patch | open |
| D2 | Authorize firmware-patch experiments? | cave (Option C); none | **none yet** - the cave design is not implementation-ready (audit) and Fire B (host-side admission) has a better cost/benefit first | open |
| D3 | On-air capture | buy/borrow a monitor USB adapter (~$15-25) or mark runs "box-side only" | **mark "box-side only" now**; adapter only if the effort continues | open |
| D4 | Doc reset | rotate STATUS history, cap STATUS/WHERE-WE-ARE/FIRE-QUEUE, archive stale entry docs (see audit report) | **yes** - the record is past what a human can read; the audit has the exact plan | open |
| D5 | Direction if the next session is inconclusive | continue firmware line; pivot to product alternative (vendor firmware AP) | **decide after Fire B** - do not keep grinding host-only decode indefinitely | open |

| D6 | **OWNER CHOSE (a) 2026-12-04: bounded F1 redesign** (bounded F1b design in flight; one more attended fire after independent verify). N1 confirmed A22; F1 attempt 1 = INVALID (F1 corrupts firmware msg state: H2D lane closed, page_lost 10803; PD4 control PASS)** - how to finish? | (a) authorize the staged F1 diagnostic firmware fire (build ready: `build/fw-staged/FIRMWARE.F1.bin`, sha bee59288..., NOT deployed); (b) accept the bounded negative and stop the firmware line; (c) first try the W1 engine-parity fire (host-side writes, default-off param, build in progress) | **AUTHORIZED BY OWNER 2026-12-04 12:2x: (a) F1 diagnostic fire approved.** (a) if the client association is the goal - F1 is the only route that can deliver the auth; (b) if a bounded negative is acceptable. (c) only as a diagnostic detour | open |
| D7 | Authorize W1/W2 engine-parity writes (default-off param, ete_arm_parity 1/2)? | yes / no | optional, expected FAIL but decisive; only if (c) above is chosen | open |
## Standing rules already agreed (do not re-litigate)
- Every fire is human-attended with the recovery door armed; UART read-only; no blind flash writes.
- Firmware patches and RAM writes need explicit per-experiment approval (see D1/D2).
- The one-page truth is `WHERE-WE-ARE.md`; it carries an "audit corrections" section and must be
  updated whenever a phase closes.
| D8 | **A28 last-wall fire executes the D6(a) bounded path** (owner present at the bench; the approval for the bounded F1b line covers it). One attended **entry-witness** F1b fire with `mgmt_ctl_parity=1` + `KEEPALIVE_MS=1000`/`KEEPALIVE_SHAPE=0` (A27 P2), after the a28-verify GO. PASS = client moves past authentication or an `0x01f3` completion pairs the AP-MLME AUTH posts; FAIL = unchanged; INVALID = gate/sha/no-entry | APPROVED (D6(a) continuation) | A28 fire (next entry-witness boot) |
| D9 | **After the A28 PASS (auth wall closed; AP associates the STA): continue to the assoc-response wall** (owner present at the bench; the bounded F1b line covers it). A29 decodes why the client does not accept the assoc response; then one minimal host-side fix + one attended entry-witness F1b fire (same A28 line). PASS = client logs the assoc response / CTRL-EVENT-CONNECTED / WPA 4-way begins; FAIL = unchanged; INVALID = A28 gates/sha/no entry witness | APPROVED (D6(a) continuation; A28 PASS) | A29 decode then one fire |
