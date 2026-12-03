# BENCH-LOG - one line per fire/session (append; newest at the bottom)

Purpose: the decision record for the bench. The full evidence stays in the gitignored wave dirs
(`build/linux-kbuild/waves/round<N>-<name>/`); this file is the human index: what ran, what it
showed, what was decided. Update it in the same turn as any fire.

| # | date/session | fires | headline | evidence dir | decision |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-11-28..30 (earlier era) | many (rounds <258) | instruments, identity/admission lanes, PD4/PD5 era; see the record | waves/round<258>-* | historical |
| 2 | 2026-12-02 21:xx (Session: Phase-2 five fires) | 5 (round258 invalid; 259 entry; 261-263) | stock identity rung exonerated; auth reaches CPU0 forward block on entry boots; gate bypass + mgmt-filter removal no effect | waves/round25[89]-*, round26[123]-* | Track A/B closed as valid negatives |
| 3 | 2026-12-02 23:xx (Phase-2 night fires) | rounds 264-268 | poststate round; round268 entry boot confounded (dead g1 channel) | waves/round26[4-8]-* | post-append question opened (R1/R2/R3) |
| 4 | 2026-12-03 08:xx (Phase-3/4 six no-entry fires) | rounds 269-274 | six consecutive no-entry boots; class-C boot 274; entry never observed | waves/round27[0-4]-*, round269-* | entry-witness lottery acknowledged; Phase-4 read pending |
| 5 | next (planned) | Fire A (+ P2 host-admission if authorized) | not yet run | - | open: see DECISIONS.md |

Rules: every fire attended, recovery door armed, UART read-only; a run interpreting box-side silence
must record whether on-air capture or client-TX proof exists ("VALID" vs "box-side only").
