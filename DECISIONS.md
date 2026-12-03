# DECISIONS - the open calls (owner: you). Keep this file short; one line per decision.

**Updated:** 2026-12-03 17:50

| # | decision | options | recommendation | status |
| --- | --- | --- | --- | --- |
| D1 | Next bench session? (NOTE 2026-12-03: the session ran - Fire A, P2 x2 and a control; entry witness measured; next fire only after the Phase-8 arm patch) | (a) yes, Fire A read-only + P2 host-side admission (SET_MAC_TWICE=1 only; ROLE_TEMP_WRITE=NO - probe audit); (b) Fire A only; (c) no session yet | **(a)** - Fire A is zero-write with the corrected reads; P2 is the strongest untested host lever (reduced scope) and could finish with no firmware patch | open |
| D2 | Authorize firmware-patch experiments? | cave (Option C); none | **none yet** - the cave design is not implementation-ready (audit) and Fire B (host-side admission) has a better cost/benefit first | open |
| D3 | On-air capture | buy/borrow a monitor USB adapter (~$15-25) or mark runs "box-side only" | **mark "box-side only" now**; adapter only if the effort continues | open |
| D4 | Doc reset | rotate STATUS history, cap STATUS/WHERE-WE-ARE/FIRE-QUEUE, archive stale entry docs (see audit report) | **yes** - the record is past what a human can read; the audit has the exact plan | open |
| D5 | Direction if the next session is inconclusive | continue firmware line; pivot to product alternative (vendor firmware AP) | **decide after Fire B** - do not keep grinding host-only decode indefinitely | open |

## Standing rules already agreed (do not re-litigate)
- Every fire is human-attended with the recovery door armed; UART read-only; no blind flash writes.
- Firmware patches and RAM writes need explicit per-experiment approval (see D1/D2).
- The one-page truth is `WHERE-WE-ARE.md`; it carries an "audit corrections" section and must be
  updated whenever a phase closes.
