**Updated:** 2026-12-04 11:40 +07 (REAL host clock; the N1 witness-pack fire was stopped by the independent verifier for a wrong read-only address; fixed patch rebuild in flight; owner at the bench waiting)

# STATUS - current state (one page; history is in docs/archive/STATUS-history-2026-12-03.md)

Read in this order: this page -> [WHERE-WE-ARE.md](WHERE-WE-ARE.md) (corrected plain-language truth)
-> [AUDIT-2026-12-03.md](AUDIT-2026-12-03.md) (independent audit + finishing plan)
-> [DECISIONS.md](DECISIONS.md) (the open calls) -> [BENCH-LOG.md](BENCH-LOG.md) (fire index)
-> [next/FIRE-QUEUE.md](opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md) (operational).

## One paragraph

Clean-room Linux 6.18 kernel + hi5622 Wi-Fi driver boots on the WR3000 v2; the AP radiates. Four fires
on 2026-12-03 evening: the client auth now routinely reaches the CPU0 firmware auth block (entry
witness 3/4, independent of set_mac_twice and boot class - the P2 attribution was falsified by the
control), but the host driver receives ZERO mgmt frames: the loss is the **firmware D2H deposit stall**: the deposit task's progress (record+0x10) is never
advanced because its ETE event-0x2E trigger (0xC625A) never fires (status CA 0x4003A874 bits 24-28 are
zero in our boot); accepted auth posts park in record+0x60 and never become D2H nodes. Host leverage is
none (A22). Next: N1 zero-write witness pack (building) + optional W1 glue-parity falsification in one
fire; the only real fix is the staged firmware patch F1 (NOT authorized). No fire until N1 is ready.

## Build / artifact

Current module 6dfda93d... (1,890,620 B, 93 params), deploy b1f4790d... (550,692 B); patches 0002-0010
(0002-0010 tracked under next/trackA/patches/); KAT 116/87/85; two identical clean builds. **Never
fired**: the last fired module is 0a8fc835 (round274). Driver tree: /home/shibbityshwab/stockparity/tree
(untracked; rebuild recipe pending - audit risk).

## Bench state

Box on its round274 boot; recovery door READY; no UART capture; no fire in Phase 6/7. Latest fires:
rounds 269-274 (six consecutive no-entry boots); the entry-witness lottery is unresolved. Any fire is
human-attended, recovery door armed, UART read-only.

## Next action (Phase 8)

1. The independent verifier returned **NO-GO** on N1 as built (ete_dump DR send-word row read BAR0 0x3FCC00
   instead of 0x3F2C00); the armed fire was killed before deploy/run. The implementer is fixing the one
   address (+rd_dep alignment hardening/label/typos), rebuilding twice, regenerating patch 0011.
2. The fast verifier re-audits the fixed patch -> the fire re-arms -> one cold boot reads ete_dump + rd_dep
   + poststate around the client window (expected: A22 window wall). Owner is at the bench and has been
   asked to HOLD the power-cycle until then.
3. If the wall confirms, the only route to actual delivery is the staged firmware patch F1 (NOT authorized).

## Traps (do not re-litigate)

* The mode-word entry/no-entry correlation is dead (both entry boots read WORK-type2).
* Do not write band0+0x50 (old Option B withdrawn).
* The cave is NOT implementation-ready (S9/E5 destroys r3; needs BL trampoline; >=2 boots).
* role_temp_write is NOT a role write (it carries the band byte u8[0x4082CBF1] into admission band
  bits) - do not arm it; P2 is SET_MAC_TWICE=1 alone. The admission pool is 16 slots, not 128.
* On-air capture never happened; client-side SME logs show auth attempts, radio capture impossible on
  the single-radio host.
* "Host side exhausted" is false: Q4/Q6/L2, host-D2H drain, the never-armed admission mechanisms and an
  unreconciled earlier-era ACK-gate write remain.
* Timestamps before 17:50 were drifted; do not trust text dates over git.

## Record pointers

WHERE-WE-ARE.md (one-page truth, sections 4-5 + 11 corrections) | AUDIT-2026-12-03.md (three audits,
finishing plan, AI-usage tips, doc architecture) | DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md |
lane REPORT section 283 (audit corrections) | EVIDENCE-INDEX EV-465/466 | mem-entries ledger (append-only,
real clock from 17:50 on).
