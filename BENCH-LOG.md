# BENCH-LOG - one line per fire/session (append; newest at the bottom)

Purpose: the decision record for the bench. The full evidence stays in the gitignored wave dirs
(`build/linux-kbuild/waves/round<N>-<name>/`); this file is the human index: what ran, what it
showed, what was decided. Update it in the same turn as any fire.

| # | date/session | fires | headline | evidence dir | decision |
| --- | --- | --- | --- | --- | --- |
| 0 | 2026-12-03 16:5x (read-only check, no fire) | 0 | live baseline: filter ENABLED 0x407C40F0=0x01; admission row present+linked (bitmap 1, bucket[0x109]=0x01067260); log store empty post-hoc; lastauth 0; box up 7.5 h | build/audit/probe-audit.md; tools/fireA-poll.py --snapshot | baseline frozen for Fire A |
| 1 | 2026-11-28..30 (earlier era) | many (rounds <258) | instruments, identity/admission lanes, PD4/PD5 era; see the record | waves/round<258>-* | historical |
| 2 | 2026-12-02 21:xx (Phase-2 five fires) | 5 (round258 invalid; 259 entry; 261-263) | stock identity rung exonerated; auth reaches CPU0 forward block on entry boots; gate bypass + mgmt-filter removal no effect | waves/round25[89]-*, round26[123]-* | Track A/B closed as valid negatives |
| 3 | 2026-12-02 23:xx (Phase-2 night fires) | rounds 264-268 | poststate round; round268 entry boot confounded (dead g1 channel) | waves/round26[4-8]-* | post-append question opened (R1/R2/R3) |
| 4 | 2026-12-03 08:xx (Phase-3/4 six no-entry fires) | rounds 269-274 | six consecutive no-entry boots; class-C boot 274; entry never observed | waves/round27[0-4]-* | entry-witness lottery acknowledged; Phase-4 read pending |
| 5 | 2026-12-03 17:33-17:39 (Fire A; class-C boot; set_mac_twice=0) | 1 | AP_START=OK; client SENT 4 auth requests (nl80211 sent successfully) and timed out; NO entry witness (lastauth 0); pre-client: all four log-filter gates ENABLED but log store EMPTY; admission bitmap 1, slot0 flags 0x02000001 no link; item13_stats=5, item20/21=0, fmt_stamp=0, user0 b3d=4, smac b0 WORK-type2, mask bit2 clear | waves/round275-fireA/ | Fire A read-only evidence: no W2 report form; W1/W3 still open |
| 6 | 2026-12-03 22:05-22:12 (P2; SET_MAC_TWICE=1; class-A boot) | 1 | **ENTRY WITNESS PRESENT** (in-window lastauth ts=0x00D2737C, SA=client 14:ac:60:46:83:9d, post-window persistent); admission record branch ran (bitmap=3, slot0 flags 0x02000009 + link 0x0106726C); client sent 3 auths, all timed out, no-assoc; host got NOTHING (rx_delivered=0, ap_mlme rx queued=0, D2H 0 frames) while g1id13_stats 6->17 and queue0 drained -> R1-type (accepted/appended, lost in D2H/deposit path) | waves/round276-fireP2/ | entry witness on a P2 boot; reproducibility open |
| 7 | 2026-12-03 22:17-22:23 (P2 repeat; SET_MAC_TWICE=1; class-A boot) | 1 | **ENTRY WITNESS REPRODUCED (2/2 P2 fires)**: lastauth ts=0x00D22B83, SA=client; admission record branch again; client sent 2 auths, timed out; host got NOTHING (rx_delivered=0, D2H 0 frames); g1id13_stats=17, queue0 drained, d2h latch/shadow 0, cc0=cc1=26 -> R1-type again | waves/round277-fireP2b/ | set_mac_twice=1 correlates with entry witness 2/2; host D2H delivery is the remaining wall |
| 8 | next (planned) | control fire: set_mac_twice=0, same env, fresh boot (round278) | not yet run | - | open |
