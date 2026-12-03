**Updated:** 2026-12-03 17:50 +07 (docs refresh + adversarial-audit corrections)

**Read first: [WHERE-WE-ARE.md](WHERE-WE-ARE.md)**, then the audit synthesis [AUDIT-2026-12-03.md](AUDIT-2026-12-03.md); open decisions are in [DECISIONS.md](DECISIONS.md). ** — one page, plain language: what this project is, what works, what doesn't, what we proved, how far along we are, and the decision menu for finishing. The wall of text below is the append-only phase history (newest first); you do not need to read it to know where we are.

**Short version (corrected by two adversarial audits, 2026-12-03):** the kernel + clean-room driver boot, the AP radiates, and probe frames are delivered — but the client's unicast auth is not delivered because the closed firmware/MAC routes it away at the intake (the common case) or loses it after the host-forward append (the rare entry case). **The tested host-side configuration levers are closed, but the host side is NOT exhausted** — the technical audit found the strongest untested host-side lever yet (the pre-stamp PKTRAM admission table, plus three admission mechanisms already in the module but never armed: set_mac_twice / role_temp_write / vap_wait_valid), and the claims audit found that the "per-boot mode-word" lead was based on a mis-read wave file (both entry boots read WORK-type2; IDLE is the not-started state) — that staged experiment is withdrawn. The "~95%" self-estimate is withdrawn; the honest position is in WHERE-WE-ARE.md sections 4-5. Next: **P1** one read-only fire with the corrected filter/log-store/admission reads, then **P2** a host-side admission fire that could finish with no firmware patch; **C** the firmware cave is a last resort and its design is not yet implementation-ready. See WHERE-WE-ARE.md section 6 and the audit report.

### Detailed phase history (newest first; historical provenance, do not read top-to-bottom)

**Updated:** 2026-12-03 17:00 +07 (host clock; **PHASE 6 COMPLETE: the route/class/D2 stamp is MAC-owned (no host lever), the SMAC mode word is a per-band task-state signature (IDLE/WORK/SCAN) live-confirmed via the state byte, the read-only `poststate` probe now records the full SMAC state/mask/work-list surface, and two decisive bench techniques are documented and STAGED (mode-word RMW + FC-keyed counter cave), both NOT AUTHORIZED.** Final probe patch `0010-smac-state-rows.patch` `5c06fe53...` (10,653 B, 209 lines; base `1f791ca5...` -> `09e7cef2...`, round-trip verified) fixes the saved-state/smacother addresses and adds the `state` byte, `worklist` and signature-naming rows; final pins module `6dfda93d...` (1,890,620 B, 93 params), deploy `b1f4790d...` (550,692 B), patches 0002-0010, two identical clean builds (CC=63, 0 warnings), KAT 116/87/85, output bounded 3,988 B < PAGE_SIZE. Live bench state (no-entry boot): state byte 0x01=WORK, band0 mode = WORK-type2 `0xf3bd027b`, band1 IDLE `0xf3bf037b`, mask bit2 clear. Lane REPORT SS282.6; A17/A18/A18-mode/A19; EV-461..464; ledger 2026-12-03 17:00.

**Updated (SUPERSEDED, history):** 2026-12-03 16:45 +07 (host clock; **PHASE 6 FOLLOW-UP: THE SMAC MODE WORD IS A PER-BAND TASK-STATE SIGNATURE (IDLE `0xF3BF037B` / WORK-normal `0xF3BF027B` / WORK-type2 `0xF3BD027B` / SCAN `0xF3B5037B`), selected by the band task state byte `u8[rxctx+0x1C8]` - and the LIVE STATE CONFIRMS IT: on the no-entry boot that byte reads 0x01 = WORK and band0's mode word is the WORK-type2 signature, while band1 reads IDLE.** The alternate is a normal WORK branch, not an error path; the IDLE-vs-WORK-type2 XOR is 0x00020100 (bit17+bit8; corrected). Host leverage: `mode_words` refuted; the only decoded message touching +0x50 is the Table B user/station key-0x000F worker (ORs bit17 with side effects, cannot restore bit8). **A direct post-start RMW (write 0xF3BF037B to phys 0x403FA050 after AP-ENABLED, readback-verified, one write/boot) is STAGED / NOT AUTHORIZED** - same writer class as the accepted PD18 pair-B write; PASS = band0 lastauth updates. Corrected addresses: saved-state 0x407FF12C/138/13C (read 0 on this boot [I]), smacother 0x4082D8A8 (live 0x0000c800). Probe correction (patch 0010/A19: corrected rows + state byte + work list) in flight. Lane REPORT SS282.5; A18-mode + corrected A17; EV-463; ledger 2026-12-03 16:45.

**Updated (SUPERSEDED, history):** 2026-12-03 16:20 +07 (host clock; **PHASE 6 INSTRUMENT BUILT: the read-only `poststate` attribute now records the SMAC/mask witnesses - per-band smac pointer + mode words (+0x50/+0x54, normal 0xf3bf037b vs alternate 0xf3bd027b), the whole-band RX-complete mask +0xE8 with decoded bit2, +0xE4/+0xE0, +0x8FC bit2, the saved mask/mode copies, the CB8/CB9 ISR candidates and the descriptor-template class byte** (patch 0009 `a203be44...`, 12,961 B, 248 lines; base `bb1f7459...` -> `1f791ca5...`, round-trip verified). Final Phase-6 pins: module `3b466401...` (1,888,356 B, 93 params), deploy `a6cfcafa...` (549,496 B), patches 0002-0009, two identical clean builds (CC=63, 0 warnings), KAT 116/87/85; worst-case output bounded 3,770 B < PAGE_SIZE. The bench lead is unchanged: band0 mode word = alternate 0xf3bd027b on the no-entry boot vs normal 0xf3bf037b on an entry boot, band1 normal, mask bit2 clear (unmasked). Follow-up in flight: the normal-vs-alternate SMAC path selection + host-leverage verdict + the staged post-start band0+0x50 RMW experiment; the cave remains staged/NOT AUTHORIZED. Lane REPORT SS282.4; A18; EV-462; ledger 2026-12-03 16:20.

**Updated (SUPERSEDED, history):** 2026-12-03 16:05 +07 (host clock; **PHASE 6: THE ROUTE/CLASS/D2 STAMP IS MAC-OWNED (D2 verdict: no host lever), the FC-keyed counter cave is designed and STAGED (NOT AUTHORIZED), and the SMAC band mode word has become the per-boot lead.** Live read-only on the still-up no-entry boot: **band0 mode word phys 0x403FA050 = 0xf3bd027b (the ALTERNATE firmware constant)** while band1 = 0xf3bf037b (normal); an entry boot (round259) read band0 0xf3bf037b (normal). The two constants are written by different firmware paths (normal at CA 0xAE9C4/0xD26D0, alternate at CA 0xAEEBC; they differ in bits 0x00020000 and 0x00000200). The RX-complete mask +0xE8 = 0xc6000002 (bit2=0, unmasked), so the masked-window candidate is excluded on that boot. D2 (the SPLIT's local-branch field, the surviving R1 form) is MAC-stamped with no CPU store and no driver bit; classgate3 RC words are not the per-frame class. Full decode A17 (1,137 lines); the cave design (cave CA 0x108280, counters CA 0x1083C0..0x1083FF / phys 0x407C03C0, CORE+EXT hook sites, fw_patch_builder recipe, attended-fire rules) is staged for a human decision. Follow-ups in flight: normal-vs-alternate SMAC path selection + host-leverage verdict + the read-only SMAC/mask probe extension (patch 0009/A18). Lane REPORT SS282; A17; EV-461; ledger 2026-12-03 16:05.

**Updated (SUPERSEDED, history):** 2026-12-03 15:50 +07 (host clock; **PHASE 5 COMPLETE: the intake-to-dispatch chain is decoded end to end, the W1/W2/W3/W4 witness map is settled, three read-only instrument layers are built, and the remaining wall is explicitly named (W1 vs W3 needs the staged FC-keyed counter cave).** Final instrument: `poststate` extended with **fmt_stamp** (0x171FFC), **user0+0x3D** and the full **cc block** per band (patch 0008 `e3acf1b1...`); module `241d3c95...` (1,884,088 B, 93 params), deploy `01f1cc6a...` (546,660 B), patches 0002-0008, two identical clean builds (CC=63, 0 warnings), KAT 116/87/85. Bench-tested facts (read-only): W4 excluded (gate 0x02 + lastauth ZERO on the no-entry boot); W2 report form excluded (fmt_stamp 0, item20/21 0, user0+0x3D=4); identity/address-filter refuted (pair A+B programmed); the RX log filter is off/store empty (A14 SS12, EV-459) so gate records are unreadable; the identity rung/forwarder/pair/class/boot-class/off-time hypotheses are all closed. Next: the next fire with the final poststate gives the W1/W2 evidence; the Phase-4 post-append decision is a one-read test on the next entry-witness boot; the FC-keyed counter cave is the decisive W1/W3 separator (staged, NOT authorized). Lane REPORT SS281.7/281.8; A16; EV-460; ledger 2026-12-03 15:50.

**Updated (SUPERSEDED, history):** 2026-12-03 15:30 +07 (host clock; **THE LOG-STORE READ ATTEMPT: the firmware log store is EMPTY (head/tail = sentinel 0x001181B4, current chunk = 0) and the RX log FILTER IS OFF (u8[0x407C4120] = 0x00), so the read-only pre-SPLIT gate witness is UNAVAILABLE on this image** - the A14 section-12 log-store plan is a dead end (like the earlier 0x1181CE L-ring plan). Phase-5 answer state: **W4 excluded** (gate 0x02 + lastauth ZERO); **W2 in report form excluded** on the tested boot (fmt_stamp 0, item20/21 0, user0+0x3D=4); **identity/address-filter hypothesis refuted** (band0 pair A and pair B both programmed); **W1 vs W3 not separable read-only** - the deterministic separator stays the FC-keyed per-gate counter cave (a firmware-patch experiment, staged, needs an explicit attended-fire decision; NOT done). The remaining read-only W1/W2 witnesses (g1 item 13/20/21, fmt_stamp, user0+0x3D, cc block pre/post) are being folded into the probe (patch 0008, in flight) for the next fire. Lane REPORT SS281.6; A14 SS12; EV-459; ledger 2026-12-03 15:30.

**Updated (SUPERSEDED, history):** 2026-12-03 15:10 +07 (host clock; **THE W1-W4 WITNESS MAP IS SETTLED AND A SECOND ROUND OF READ-ONLY TESTS ON THE STILL-UP NO-ENTRY BOOT HAS EXCLUDED W4, WEAKENED W2, AND REFUTED THE IDENTITY/PAIR HYPOTHESIS.** Follow-up reads (no fire) on the round274 boot (uptime ~5.2h): `fmt_stamp` CA 0x171FFC = **0** (the 0xBD738 local-report formatter never ran -> W2 unlikely on this boot); `u8[user0+0x3D]` = **0x04** (not 3 -> the item20 report was not disabled, so item20/21=0 is meaningful); **band0 chain pair A and pair B both = 0x00000200/0x68693501** on the no-entry boot -> the address-filter/identity hypothesis for the no-entry variance is REFUTED; `mode+0x50` = 0xf3bd027b here vs 0xf3bf037b on entry-round259 (byte1 bit 0x02 differs; semantics unknown). W4 excluded earlier (gate 0x02 + lastauth ZERO). The decoder confirmed NO per-frame-family RX counter exists, so the read-only W1/W3 separator is the **firmware log store**: 25-byte gate records go to the chunk queue at object base 0x117C00 (+0x5BC/+0x5B8, not the 0x1181CE ring) - decoding and reading it on the still-up boot is the current step; else the FC-keyed counter cave is decisive. Lane REPORT SS281.5; A14 section 11; EV-458; ledger 2026-12-03 15:10.

**Updated (SUPERSEDED, history):** 2026-12-03 14:40 +07 (host clock; **PHASE 5 INSTRUMENT BUILT: the read-only `poststate` attribute now carries the A14 R1 discriminator rows - g1 item 13/20/21 stats (item13 = host-route g1/id13; item20/21 = split-8 local g1/id0x14/0x15), `chip+0x501`, both band-VAP counts and the band1 lastauth row - so ONE attended fire decides W1/W2/W3 (never-decoded / routed-local / pre-class drop) in one boot.** Patch `0007-poststate-items.patch` `09640764...` (9,218 B, 171 lines, 10 hunks; base `2618664a...` -> `7fc92dc0...`, round-trip verified); two identical clean builds (CC=63, 0 warnings, ALL GATES PASS), KAT 116/87/85; module `80f871a0...` (1,880,968 B, 93 params), deploy `96c8eb2b...` (544,604 B). Live no-entry baseline: item13=17 (formula check OK), **item20=item21=0**, band0 VAP count 1, authgate 0x02 (R2 still refuted). Decision: snapshot updates + item20/21 delta>0 -> R1 local-report path (host-side lever: consume g1 id0x14/0x15 into the AP MLME); snapshot 0 + delta 0 + gate 0x02 -> pre-class drop / never-decoded (then the A14 per-gate counter cave). Decoder follow-up on the counter accounting/pre-SPLIT gates still in flight. Lane REPORT SS281.3/281.4; A15; EV-457; ledger 2026-12-03 14:40.

**Updated (SUPERSEDED, history):** 2026-12-03 14:20 +07 (host clock; **PHASE 5 (host-only): THE INTAKE-TO-DISPATCH PATH IS DECODED END TO END (A14) AND THE TWO SURVIVING NO-ENTRY CANDIDATES WERE PUT TO DIRECT READ-ONLY TESTS - R2 REFUTED (authgate 0x02 on the no-entry boot), R1's discriminator counters read ZERO (item20/item21 after four client auth attempts).** The decoded chain: SMAC producer `0xB53A4` -> consumer `0xBBC9C` -> descriptor decoder `0xBA1C8` (band+0xCC1) -> CRX builder `FUN_B9780` -> gates Gclass/G4/S4/S5/class-resolve/FC-0x40-bypass/Gmgmt#1/SPLIT/fan-out -> `FUN_914CC` -> `FUN_8F77C`; the **SPLIT (`0xB9D16-0xB9D20`: `rxinfo[0x15]&0xC==8` -> firmware-local g1 id `0x14`/`0x15` report path) is the only routing decision**, fed by the MAC-stamped route word. Delivered id13 frames on no-entry boots prove the class/Gmgmt/SPLIT!=8/fan-out gates pass, refuting the class/boot-class/off-time/stamp/fan-out hypotheses as the auth-specific mechanism. Direct reads: authgate=0x02 (R2 refuted); item13 stats = formula check OK (0x11=17), **item20/21 = 0** (R1 either wrong, or the local-report counters differ, or the auth never reached the CRX decoder - W1/W2/W3/W4). The 25-byte gate log records go to the 0x117C00 chunk queue, not the 0x1181CE ring (A8's failed L-ring decode explained). Next: the `poststate` extension (g1 item 13/20/21 + gate + band-VAP count + band1 lastauth) so one fire reads W1/W2/W3; if R1 holds, consume the firmware-local g1 id0x14/15 report host-side (driver fix, no firmware patch). Lane REPORT SS281; A14; EV-456; ledger 2026-12-03 14:20.

**Updated (SUPERSEDED, history):** 2026-12-03 09:05 +07 (host clock; **THE OVERNIGHT POWER-OFF TEST RAN (round274): an ~8-hour power-off did NOT produce the auth-entry witness - the longer-power-off hypothesis is REFUTED, and rounds 269-274 are six consecutive no-entry boots.** The Phase-4 `poststate` instrument stayed clean (`queue0 count=0`/notifier ok, `g1id13_stats=17`, g1 id3 35, D2H latch/shadow/out1 0), probes were delivered (410-413 B frames), but `lastauth` ZERO and `auth30=0`. The entries (259/262/268) remain unexplained by off-time, boot class or cycle type; the entry-witness variance is the open bench problem. IMPORTANT SCOPE NOTE: on no-entry boots the MAC intake counters move and probes are delivered, so the gap sits BETWEEN the MAC intake and the `0x8F77C` dispatch (class/route/forward-flag on the way IN), not in the D2H side. The Phase-4 decision remains a one-read test on the next entry-witness boot (id13-stats delta 0 while the snapshot updates -> R3; +1 with queue0 drained and D2H stuck -> R1; +1 with queue0 elevated -> R2). Lane REPORT SS280.5; EV-455 updated to six attempts; ledger 2026-12-03 09:05.

**Updated (SUPERSEDED, history):** 2026-12-03 00:45 +07 (host clock; **FIFTH POSTSTATE ATTEMPT (round273, class A): still no entry witness - rounds 269-273 are five consecutive no-entry boots, all quick cycles, after round268's entry (which followed a minutes-long power-off).** The instrument remains live-validated (`poststate` clean: queue0 count 0/notifier ok, `g1id13_stats=17`, g1 id3 37, D2H latch/shadow/out1 0, class00 `type=2 state=1 bmp=0x3c15`); probes delivered (one 116-B request), but `lastauth` ZERO and `auth30=0`. WORKING HYPOTHESIS (unproven): the auth-entry witness correlates with a **longer power-off interval**, not the golden-page boot class or cycle type - cheap test next session: leave the box unplugged ~10 min, then one cycle. The R1/R2/R3 decision remains a one-read test on the next entry-witness boot (no writes, no firmware patch). Lane REPORT SS280.5; EV-455; ledger 2026-12-03 00:45.

**Updated (SUPERSEDED, history):** 2026-12-02 23:55 +07 (host clock; **THE POSTSTATE BENCH ATTEMPTS RAN (rounds 269-272, attended): the Phase-4 `poststate` instrument is LIVE-VALIDATED (every read matched the decoded steady state, g1 id3 liveness moving), but the R1/R2/R3 decision is still PENDING because none of the four boots produced the auth-entry witness (lastauth ZERO, `auth30=0`; classes C/A/A/C).** The entry-witness variance is now the limiting bench factor: the client's auth entered the `0x8F77C` block on only ~3 of ~10 boots across the session (259/262/268), independent of the boot class (A boots 270/271 did not; the C boot 268 did). No writes, no firmware patch; the bench was left clean. The decision remains a one-read test on the next entry-witness boot (id13-stats delta 0 while the snapshot updates -> R3; +1 with queue0 drained and the D2H side stuck -> R1; +1 with queue0 elevated -> R2; normalize with g1 id3). Lane REPORT SS280.5; EV-455; ledger 2026-12-02 23:55.

**Updated (SUPERSEDED, history):** 2026-12-02 23:35 +07 (host clock; **PHASE 4 (host-only) COMPLETE - THE CPU0 FORWARDER IS EXONERATED: the client's unicast auth is APPENDED by the caller (no frame-content drop survives) and lost DOWNSTREAM of the append (hcc queue0/TX-thread or the D2H deposit/notify/host-read stage).** The peer-lookup miss at `0x908E4` goes to the flag re-evaluation block `0x911FC` (not a drop); the flag stays 1, the flow reaches `0x914A0 -> 0x9148C`, the tail predicate is false for every live class object, `0x8F77C` returns 0 with flag 1, and the caller appends at `0x91966/0x9196A`; the builder `0xBA0A0-0xBA17A` builds the g1 id13 and posts it via `0x102760`. The round268 datum is CONFOUNDED (that boot's G18 config_syn timed out and D2H DIRECT saw only id1/id2 - the g1 channel was already dead at AP start). A new read-only **`poststate`** probe (patch 0006 `c1906708...`) reads the hcc queue0/group1/`g1id13` accepted-post counter + D2H latch/shadow/out1 + band counters + the class dest nibble, with the g1 id3 liveness counter: one attended fire + one `cat poststate` decides R1 (enqueued-not-delivered), R2 (undrained queue) or R3 (post rejected). Pins: module `b4505cc6...` (1,879,068 B, 93 params), deploy `0a8fc835...` (543,224 B), KAT 116/87/85. Lane REPORT SS280; A12/A13; EV-453/454; ledger 2026-12-02 23:35. No bench contact in this phase.

**Updated (SUPERSEDED, history):** 2026-12-02 22:15 +07 (host clock; **THE DECISIVE L1 BOOT (round268, after a longer power-off): THE ENTRY WITNESS WAS PRESENT AND R1 IS FALSIFIED - the A9 tail gate is NOT the drop.** VALID class-C run with `rx_attrib` lastauth = `ts=0x00cfad40 seq=1 SA=[client-mac-redacted]` (the auth DID enter the CPU0 auth block), while the live `authclass` read class 00 (module ctx) `type=2 state=1 bmp=0x3c15` - the tail-gate predicate (`type==2 && state==0`) was FALSE and the auth was still not delivered (`auth30=0`, block user fields unchanged). The boot-class hypothesis is dead too: this class-C boot routed the auth into the block (earlier class-C boots simply did not receive it - timing variance). Next is HOST-ONLY decode of where the flag is actually cleared / the append skipped (0x908E4 continuation, caller sl/r6 gating at 0x91906-0x91938, post-enqueue D2H stall) plus a new read-only enqueue/flag instrument; L2/L3 are moot until then, L3 remains staged/unauthorized. Wave `round268-authclass`; lane REPORT SS279.5; EV-452; ledger 2026-12-02 22:15.

**Updated (SUPERSEDED, history):** 2026-12-02 22:10 +07 (host clock; **L1 ATTEMPT FOUR (round267): a fourth consecutive CLASS-C boot - the `authclass` table is unchanged (class00 `type=2 state=1 bmp=0x3c15`), the last-auth snapshot is still ZERO and `auth30=0` (the unicast auth is not routed into the block on class-C boots), so R1 remains PENDING a class-A boot.** The four post-Phase-3 boots (264/265/266/267, 21:42-22:07) were all class C, while the class-A boots (259/262, ~18:45) followed the day's first cold cycles after a long settled period; rapid repeated power cycles are not restoring class A - a longer power-off (minutes) is the untried variable for a later session. No write/patch; L2/L3 staged and UNAUTHORIZED. Lane REPORT SS279.4; EV-451; ledger 2026-12-02 22:10.

**Updated (SUPERSEDED, history):** 2026-12-02 22:05 +07 (host clock; **THE L1 BENCH ATTEMPT RAN (three attended fires, rounds 264/265/266): the new read-only `authclass` class-state probe is LIVE-VERIFIED, but all three boots were CLASS C and the unicast auth never reached the `0x8F77C` block on them (last-auth snapshot ZERO, `auth30=0`, while probes were delivered - an EARLIER boot variance than the A9 tail gate).** The probe's class table: class 00 **is the module ctx** (`type=2 state=1 bmp=0x3c15 band=0x0015ca08`), class 04 `type=1 state=0` (band1), class 18 `type=0 state=0`, all others `type=0 state=0`; NO object satisfies the tail-gate drop predicate (`type==2 && state==0`) on these boots, and the class table is byte-identical across the three class-C boots. So R1 is not yet confirmed or falsified: **L1 must be re-run on a class-A boot** (wrapper verdict `CLASS A` + non-zero last-auth snapshot); if class0 then reads `state=0` the A9 tail gate explains the class-A loss exactly, if it reads 1/2 R1 is falsified and the next instrument is a forward-flag trace. No write, no firmware patch; L2/L3 remain staged and UNAUTHORIZED. Waves `round264/265/266-authclass`; lane REPORT SS279; EV-451; ledger 2026-12-02 22:05.

**Updated (SUPERSEDED, history):** 2026-12-02 21:25 +07 (host clock; **PHASE 3 (host-only) COMPLETE - THE BENCH FINDING IS EXPLAINED, THE NEXT FIRE IS STAGED.** The CPU0 management-forwarder does not drop the unicast auth by any frame-content test: for FC 0xB0 the frame travels to the block's **final class-object tail gate** (`0x9148C-0x9149C`: `class_obj[+4]==2 && class_obj[+0xE]==0` -> clear the forward flag at `0x8FA18`, free the node at `0x91246`), so the caller append at `0x9196A` (`return==0 && flag==1`, flag initialised 1 at `0x914EE`) is skipped. The failing state is a per-class/interface object (`type==2 && state==0` = never initialised/started; object = `u32[chip+0x630+4*class] + u16[chip+0x6DC]`), **not** the band object that holds the snapshot - all earlier gates pass (the explicit `flag=1` store at `0x906C8` proves it). TrackA side: the `stock_setmac_once` pre-post interlock is now **log-only** on the per-link role byte, and the observer defect behind round258's bogus `0x4B` is fixed (it now dereferences the per-link pointer; `0x4B` was the pointer's bits 8..15). New read-only `authclass` probe built for the next fire (prints each class object's `type/state/bmp/f470/f472/b832/b833/band`; the `0x2810`-bitmap class reading `type=2 state=0` confirms R1). Staged, needs a human decision: the decisive one-byte firmware patch file `0x51497: 0x00 -> 0xFF` (`cmp r7,#0` -> `#0xFF`). Final pins: module `1b347abf...` (1,872,628 B, 93 params), deploy `19936416...` (539,380 B), patches 0002/0003/0004/0005, KAT 116/87/85, two identical clean builds. Lane REPORT SS278; A9/A10/A11; EV-448/449/450; ledger 2026-12-02 21:25. Nothing fired; the bench is untouched.

**Updated (SUPERSEDED, history):** 2026-12-02 21:05 +07 (host clock; **THE ATTENDED BENCH SESSION RAN (five fires, human at the router, recovery door READY, no fire outside it): THE UNICAST AUTH REACHES THE CPU0 AUTH BLOCK AND IS CONSUMED THERE - Track A (stock identity composition: BOTH pair A and pair B = `0x00000200/0x68693501`) and Track B (MAC admission: the `rx_attrib` last-auth snapshot = the client's MAC, written only on auth-block entry) are EXONERATED; the client still times out and the T2 census stays `auth30=0`.** Three candidate levers are CLOSED as valid negatives: the stock identity path (Q1), clearing the `0x8F800` auth-block gate `chip+0x501` bit1 (AUTHGATE instrument: bypass yields `id13_events=4 auth30=0`, only action frames, no entry witness), and removing the host `0x02EA` mgmt-filter post (`MGMT_FILTER=0`: `filter_posts=0 id13_events=0`, nothing is delivered at all). The new read-only `authuser` probe showed the block's attack/rate/duplicate exits did NOT run (user id 0 record byte-identical before/after; only id 0 allocated, `b204=0x32`). The session also caught a real interlock defect (the `stock_setmac_once` pre-post role-byte check false-positives, `per-link[+1]=0x4B`) and captured the first live `rx_attrib` instrument validation. Next is HOST-ONLY decode of the post-snapshot tail (`0x8FEBC` forward), not another bench lever. Benches artifacts/pins in `next/trackA/A8-bench-session.md`; lane REPORT §277; EV-446/EV-447; ledger 2026-12-02 21:05.

**Updated (SUPERSEDED, history):** 2026-12-02 18:20 +07 (host clock; **PHASE 2 DONE (HOST-ONLY BUILD): the next fire is turnkey** - the phase-2 driver artifact (`c7ca788a...`, deploy `f854311c...`, 93 params) adds the read-only `rx_attrib` attribution attribute (one `cat` supplies the Track B/C decisive reads), the g1-id13 size census (auth-shaped 30-B class vs probe class - the free T2 discriminator, now dispatch-independent at the top of `hi5622_hcc_deliver()` so it works on the `AP_MLME=1` line), and the corrected pair-B readback constants; patch `0002-rx-attrib-instrument.patch` (`74eae4e8...`), KAT 116/116+75/75+85/85, two identical clean builds; address-audited (V-ADDR) and implementation-verified (V-I1, including the census-wiring blocker fix). Nothing fired; the bench is untouched.
 **HOST-ONLY MASS-ULTRAWORK DECODE COMPLETE - the three Mode-B tracks are answered, nothing was fired, the stock identity rung is staged (`stock_setmac_once`, 93-param module `65137ebd...`); the pair-B cause and the old-era "auth was delivered" regression are RETRACTED; the next fire queue is `opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md`.** See §0 for the five state changes; lane REPORT §269-§275; EVIDENCE-INDEX EV-433..EV-443; ledger 2026-12-02 18:00/18:05.)

**Updated (SUPERSEDED, history):** 2026-12-02 16:40 +07 (host clock; **MODE B CONFIRMED - THE UNICAST AUTH IS NOT DELIVERED; THE HOST SIDE IS EXHAUSTED; THE NEXT WORK IS HOST-ONLY DECODE.** Today's six attended fires: the first-ever stock-parity fire (AP_START=OK, the five vendor band-config frames posted, the AP radiated at -36 dBm, the client's 4 auths still timed out); the phantom zero-BSSID beacon found (Mode A; fixed host-side by pinning the client's BSSID); with the pin, all auths target the correct BSSID and the firmware STILL does not deliver them (Mode B; probes are delivered, the auth never is); `mgmt_filter=0` identical; `set_mac_twice=0` a class-A variance. The next session's plan: `opensource/docs/incoming/wifi-emission-control/next/DECODE-PLAN.md` (the vendor driver's H2D runtime sequence; the firmware's unicast address-match path; the frame-record forward-flag writer). Lane §266-§268, EV-430..EV-432.)

**Updated (SUPERSEDED, history):** 2026-12-02 10:45 (host clock; the emission A/B reported "closed" - withdrawn by the line above; the §226/§229/§234 conclusion is corrected in lane §235)

**Updated:** 2026-11-29 19:00 +07 (host clock; round 209 - PHYSICAL BENCH SESSION: the first real-client-side confirmation of the emission)
**Pins are not written here.** Derive them with `git rev-parse --short HEAD` and
`git -C opensource rev-parse --short HEAD`.
**This is the only live status page.** Regenerate it; do not append to it. The physical
invariants live in `BENCH-FACTS.md`; the procedure is `RUNBOOK.md`.

## 0. THE 2026-12-01 CORRECTION (read first): the A/B never started an AP

### 2026-12-02 21:25 update (PHASE 3: the drop mechanism decoded - read this first)

The bench finding of 21:05 is now explained. The CPU0 management-forward block FUN_8F77C drops
the unicast 30-B auth at its **final tail gate** (CA 0x9148C-0x9149C): when the class/interface
object selected for the frame has `[+4]==2` (type) and `[+0xE]==0` (state = never
initialised/started), the forward flag is cleared at 0x8FA18 and the node is freed at 0x91246, so
the caller's append at 0x9196A (`return==0 && flag==1`, flag initialised 1 at 0x914EE) is
skipped. Every earlier gate passes for FC 0xB0 (the explicit `flag=1` store at 0x906C8 proves
it); the auth block's dup/rate exits remain bench-excluded (user record byte-identical). The
object is per-class (`u32[chip+0x630+4*class] + u16[chip+0x6DC]`, class index from `info[6]`;
it carries the driver 0x02EA bitmap at +0x188), not the band object that holds the snapshot.

Phase-3 deliverables: (a) the decode answer with per-instruction evidence
(`next/trackA/A9-post-snapshot-decode.md`, 637 lines); (b) the TrackA interlock relaxed to
log-only on the per-link role byte, with the observer defect behind round258's `0x4B` fixed - the
observer now dereferences the per-link pointer and reads the true `u8[perlink+1]`; refusals
remain for unreadable/zero mctx, PRE_POST VAP-zero and `u8[mctx+0x3E9]!=0`
(`patches/0004-interlock-rolebyte-logonly.patch`, KAT 87/87); (c) the read-only `authclass`
probe for the next fire (`patches/0005-authclass-probe.patch`) printing each class object's
`type/state/bmp/f470/f472/b832/b833/band` - the `0x2810`-bitmap class reading `type=2 state=0`
confirms R1. Final pins: module `1b347abf...` (1,872,628 B, 93 params), deploy `19936416...`
(539,380 B), KAT 116/87/85.

Staged for the next attended fire (human decision required): **L1** one `cat authclass` in the
same boot as an auth burst (read-only, zero risk, now built); **L2** if R1 holds, find the host
config message that starts the management class (CPU0 has 1->2 and 2->1 transitions but no 0->1
writer); **L3** decisive but firmware-patch decision: file offset `0x51497: 0x00 -> 0xFF`
(`cmp r7,#0` -> `#0xFF` at CA 0x91496) makes the tail-gate drop unreachable; **L4** file
`0x5148F: 0x02 -> 0xFF` only if the probe shows `type==2` but `state!=0`. L3 is STAGED, not
authorized.

### 2026-12-02 21:05 update (THE ATTENDED BENCH SESSION - superseded by the 21:25 update)

Five attended fires ran at the router (one INVALID, three VALID negatives, one aborted). The
decisive new datum: on a VALID boot with `SET_MAC_TWICE=0` (the one-frame stock identity
composition) the AP starts, **both** chain address pairs read `0x00000200/0x68693501`, the client
selects the BSSID and sends 3 auths (all timed out), the T2 census is `id13_events=1 auth30=0`,
and the `rx_attrib` last-auth snapshot reads `ts=0x00c3dfa4 seq=0x0001 SA=[client-mac-redacted]` -
the client's own MAC. That snapshot is written only by the CPU0 auth-forward block
(`0x8F77C`/`0x8F874`) on entry, so the **unicast auth passes the MAC admission, the SPLIT host
route and the class==1 gate and enters the auth block** - then no host event. Track A and Track B
are exonerated.

Closed on the bench (valid negatives, do not repeat): the stock identity path (Q1); the
`0x8F800` auth-block gate bypass (AUTHGATE instrument cleared `chip+0x501` bit1 with a verified
RMW - the census stayed `auth30=0` with only 4 action frames delivered and no entry witness);
the `0x02EA` host-filter removal (`MGMT_FILTER=0`: nothing is delivered, not even the block
entry witness). New read-only probe (`0003-authuser-probe.patch`): the block's user table has
only id 0 allocated (`b29=0x00 b204=0x32 w240=0 w244=0 b25f=0x00`) and the record is byte-identical
before/after the auths - the attack/rate/duplicate exits (which write those fields) did not run, so
the flow leaves the block after the snapshot through the general tail `0x8F82E -> 0x8FAC8 ->
0x8FEBC`. Next: host-only decode of that tail; the bench artifacts (AUTHGATE tool + authuser
probe, module `66a46cb7...`, deploy `8002c046...`, patch 0003 `3792f1e3...`) are recorded in
`next/trackA/A8-bench-session.md`. Also found: the `stock_setmac_once` interlock false-positives
on a real boot (`per-link[+1]=0x4B`) - relax it to a log-only check.

### 2026-12-02 18:20 update (PHASE 2: the turnkey attribution instrument)

The decode round left the next attended fire needing three things; all three are now built
host-only into the driver (no new parameter, no behavioural path, no device writes):

1. **The corrected pair-B readback**: the set_mac probe read `0x400420EC+0xF4 = 0x400421E0`
   (false "pair B = 0"); new explicit constants `0x400420F4`/`0x400620F4` are used and the
   evidence lines print the true pair A/pair B for both bands.
2. **`rx_attrib`**: a read-only sysfs attribute (beside `cfg80211_status`) that prints the B2
   last-auth snapshot + gate byte, the B1 filter/mode/RX-mode pack, the C1 counter ladder and the
   C2 registration words with expected values - **one `cat` replaces the whole Q3 `bar0read` pass**.
   Safety audited: reads only (no writes/locks), bounded loops, aligned-word byte extracts,
   `windows_programmed` guard, exact-base checks, snapshot tear flag; band1 values are
   informational/[U].
3. **The g1-id13 size census**: counted at the top of `hi5622_hcc_deliver()` (dispatch-independent,
   so it works on the `AP_MLME=1` line - the V-ADDR blocker fix), exposed on the `mgmt:` line as
   `id13_events auth30 probe191 b24_39 b40_79 b80_159 b160_511 b_other min_wire max_wire`. A
   non-zero `auth30` in the client's auth window is the free T2 proof the firmware delivered an
   auth-shaped 30-B frame to the host; the on-air observer and `KEEPALIVE_MS=0` preconditions stand.

**Pins:** module `c7ca788a...` (1,866,360 B, 93 params), deploy strip-debug `f854311c...`
(536,000 B), patch `next/trackA/patches/0002-rx-attrib-instrument.patch` (`74eae4e8...`, 8 files),
builds identical (CC=63, 0 warnings, ALL GATES PASS), KAT 116/116 + 75/75 + 85/85, address audit
`next/verification/V-ADDR.md` (42 claims, 3 defects found and fixed), implementation verification
`next/verification/V-I1.md`. The Q1 fire env is unchanged and now uses this artifact; Q3 becomes
one `cat /sys/bus/pci/devices/0000:00:00.0/rx_attrib` plus the existing `cfg80211_status` (only the
firmware log ring stays UART). Nothing was fired; the bench is untouched.

### 2026-12-02 18:10 update (the mass-ultrawork HOST-ONLY decode - history)

The Mode-B decode plan ran host-only (no router contact, no fire) and answered its three tracks;
the full record is lane REPORT §269-§275, the track reports are
`opensource/docs/incoming/wifi-emission-control/next/track{A,B,C}/`, and the next fire queue is
`next/FIRE-QUEUE.md`. The five things that change the state page:

1. **Track A is a decisive negative for the "missing H2D message" hypothesis** [V]: the vendor
   module's H2D config surface is covered by our stock-parity line, the stock's own 1,129-record
   capture has no unexplained post-start message, and the vendor host writes no MAC accept/filter
   register. The H2D key-`0x014D` generic register-write is **debug-only** (the optional
   `wifi_debug.ko` "regwrite" command, factory mode only) and is withdrawn as the missing lever.
   The one capture-proven stock path never validly fired - a **single key-`0x0000` set_mac with
   mode byte 0** (the chain-A branch; the accepted line posts twice + writes firmware RAM
   `u8[mctx+0x3E9]=2`) - is implemented as the fail-closed `stock_setmac_once` param: **93 params,
   CC=63, 0 warnings, ALL GATES PASS**, module `65137ebd...` 1,850,040 B, deploy strip-debug
   `138553e8...` 527,488 B, KAT 116/116 + 75/75, tracked patch `78c85ecc...`; verifier V-A5:
   safe to stage.
2. **Track B**: pair A/B are **written and exonerated** as the drop cause - the sibling
   "pair B=0" datum was a probe-arithmetic bug (CA `0x400420EC + 0xF4` instead of `0x400420F4`).
   The host/local decision is the MAC-stamped **SPLIT** at `0xB9D1E` (descriptor route bits; CPU0
   never authors them); the CPU0 auth block `0x8F77C/0x8F874` is a pass-through additive filter
   (duplicate/rate only), so it cannot consume a first auth. One **read-only attribution pass**
   (band-0 counter ladder + the band-object auth snapshot `0x408164CC/D0/D2/D8` + `0x40829329`)
   localises the drop in one attended boot; the old pair-B write experiment is withdrawn.
3. **Track C**: the `info[+6]` byte is the **CPU0 CRX builder's destination index**
   (`0xB9BDA/0xB9F8C`, downstream of the append decision) - not a hardware forward flag, so it
   cannot explain the auth-vs-probe asymmetry. The SMAC ACK/response builder is permanently gated
   (`u8[per-link+0x115]==1` with no writer of 0; `u32[per-link+0x40]` never written) - the missing
   ACK explains the client's timeouts but not the host non-delivery. The CPU0
   interrupt/vector/registration path is decoded and qemu-verified (ROM vector -> `0xC2EFC` ->
   ids `0x31/0x37` -> the RX producer `0xB53A4`).
4. **The old-era "the auth was delivered then" premise is RETRACTED** (A3): the earlier
   association-era `86 B` g0-id6 post is a **26-B deauth**, the `252 B` post is the probe
   response; the only delivered frame was the client's probe request (0x04). There is no RX
   regression; EV-413 is superseded by EV-433.
5. **Nothing was fired**; the bench state is unchanged from round 247. The staged fire queue is
   `next/FIRE-QUEUE.md` (Q1 the stock identity rung + the free g1-id13 size census; Q2 the
   AP_MLME=0 A/B control; Q3 the read-only attribution pass; Q4 the 0x014D instrument, validation
   only; Q5-Q6 demoted).

### The 2026-12-01 correction (history)

**What was wrong.** Rounds 183-210 ran the LINE A rung (`build/lineA-box.sh`) with a reduced insmod
parameter set that set `vap_two_cycle=1` but omitted `vap_start_g0=1`. The deployed stockparity
module's own two-cycle validator (`hi5622_bind_cycle_check`) refuses `start_ap` with `-EINVAL` in
exactly that combination, so hostapd failed (`Failed to set beacon parameters`, rc=1) and **no AP
existed on those boots**. A stack with no AP cannot emit: the A/B's "the complete emission-era
configuration is silent on both firmware images" is a **false negative** and the §230 residual
candidates (boot class / pre-release block content) were never actually tested. The campaign's
documented "hard block" was a transcription defect in the rung.

**The evidence** (preserved; README + MANIFEST in the dir):
`build/linux-kbuild/waves/round210-lineA-aprefused/` - the round-210 box log (hostapd=1, no
`AP-ENABLED`), the loaded instance's params (`vap_two_cycle=1 beacon_static=1 vap_start_g0=0`), the
boot-time driver refusal at t=35.02 s, the on-demand live reproduction, the host validator proof
(`(1,1,0) -> -EINVAL`, `(1,1,1) -> 0`), and the read-only devmem classifier (per-link ABSENT). Tracked
record: `opensource/docs/incoming/wifi-emission-control/REPORT.md` §235.

**The fix (round 211, applied):**
* `build/lineA-box.sh` now runs the **full emission-proven 89-param insmod line** (the
  `build/apmlme-box.sh` line, `vap_start_g0=1` + `band_start=1` included; all names exist on the
  stockparity module), prints the loaded param values, and asserts the AP start:
  `AP_START=OK` or `AP_START=FAILED - RUN INVALID`;
* the boot class is recorded by the variance lane's read-only devmem classifier
  (`beaconvar-2g-probe.sh`), run after the AP start - the stockparity module has no `mac_word`
  attr (the §234 gap), and the committed `CA -> PA` rule (+0x3B8000) is used;
* `build/assoc-final-fire-lineA.sh` deploys the probe/reader, uses the raw host scan loop as the
  primary instrument (host supplicant opt-in), and prints
  `RUN VERDICT: AP_START / BOOT CLASS / SCANS / AP SIGHTINGS / RESULT: VALID|INVALID RUN`;
* the fixed rung + wrapper are tracked in the lane's `tools/` dir (byte-identical copies).

**Status: RUN - and POSITIVE (round 212, 2026-12-01 16:48).** On a fresh cold boot the fixed rung
printed `AP_START=OK`, the devmem classifier said **CLASS C**, and the host scan loop saw
`cudy-ap-test` on ch 6 at **-29..-35 dBm on 5 consecutive scans** (16:52:50-16:53:25), a bounded
**~11 s start burst**, then silence. The A/B false negative is refuted on hardware; the residual is
**emission continuity**. Evidence: `build/linux-kbuild/waves/round211-lineA-fixed-fire/` (ROUND.md +
fire.log + box-out.log + scan.log + uart log + MANIFEST). See §4 for the next experiments.

## 1. Bench (re-verified 2026-11-21 12:50 +07)

> **Box state (reconciled 2026-11-27 17:30): pair B = the flashed image #3** (the WPA3-SAE + the
> per-fire modules loaded by hand; pair A = stock 2.5.24. The W27b record below is the
> 2026-11-23 recovery baseline (history); the current image deliverable is #3 = FLASHED + ACCEPTED 2026-11-26 (the WPA3-SAE + the Wi-Fi 6 HE on air).

- **Box: running OUR image W27b (sha256 4af1d1fa, 6.18.60 + dma-ranges), healthy, pair B.**
  Recovered 2026-11-23 from the stock 2.5.24 firmware that the armed-TFTP incident had left on
  both pairs, via the new no-broker install channel (see below): a crafted config-restore
  backup gave root on stock, pair A was restored to stock 2.5.24 and pair B reflashed with
  W27b; env bootflag=b + selector cell 0x11 are re-recorded by luofu-pair-record and a reboot
  test still boots our image. OpenWrt
  6.18.60, 2 CPUs, br-lan 192.168.1.1/24 up, SSH works, /overlay on ubifs rw. Pair A = vendor
  stock. **The luofu PCIe link now trains on our kernel** (GPIO0 20/21/28 power/reset fix in
  pcie-luofu.c) and **both Hi5622 Wi-Fi endpoints enumerate** (59e7:0005); the clean-room
  transport module passes the bench stages A, B1 and B2: firmware upload+verify (928,920 B,
  diffs=0), CPU release (0x5a5a), D2H gate (0xcece), DEVICE READY (D2H id 2), ETE SR0/DR0 rings
  programmed in the DMA window (0x8360c000 / 0x83634000, depth 32), H2D doorbell smoke clean.
  The Wi-Fi chip CPU is executing the uploaded firmware (abank_code free-running, efuse_chip_id
  0x186, dcoldo_vset 0x260d4184 - vendor-stock values). See the 2026-11-22 ledger entries; the
  transport lane is opensource/docs/incoming/wifi-transport-port/. **Timing lesson:** the chip
  posts DEVICE READY about 3 s after release; start the D2H poll after that (the module now has
  a 2 s initial poll delay; polling during chip boot can disturb it).
- **Host bench link:** the bench USB-Ethernet (MAC `00:e0:4c:68:02:14`, currently
  `enp103s0u1u3`; NOT the phone tether `enp195s0f3u1`) UP at 1 Gbps, NetworkManager-unmanaged, carrying
  192.168.1.88/24 (TFTP) and 192.168.10.44/24 (stock LAN/broker). Re-applied 2026-11-21 after an
  overnight carrier/IP loss looked like a box hang - the box was alive (UART heartbeat); bench
  rule: check carrier/bench-link.sh before attributing a hang to the kernel.
- **Recovery door: READY host-side, physical trigger.** TFTP listens on UDP 69 and
  tftp/recovery.bin matches md5 421114c8ea999c925b7aa79cc548af81; trigger is the physical RESET
  counter on a true power-on reset, then recovery.bin. UART capture is stopped; start it with
  tools/uart-capture.sh for any attended boot. Stock pair A is still available if a stock boot is
  needed (write boot selector a / cell 0x10 and reboot).
- **Images on flash:** pair B = W27b 4af1d1fa/9a8e994f (our 6.18 target + dma-ranges); pair A =
  stock 2.5.24 (vendor kernel 5.10.201 + rootfs, official image, kernel layer 4,333,112 B
  dd16163b..., rootfs layer 16,515,072 B fb1a611e...). The boot-pair recorder re-records the
  running pair so our image survives reboot (verified with a reboot on 2026-11-23: the box
  came back on our image, selector current_pair=b, raw=0x11). Selector flip recipe for bench:
  env bootflag + /sys/devices/platform/boot-selector (our kernel) or sysenv/boot_reg (stock
  5.10 kernel) - see opensource/docs/SELECTOR-0x21.md. Debug builders (canonical / maxcpus=1 /
  lockdep) are archived in staging-fi/ as diagnostics only.
- **Install channel hardware-validated 2026-11-23 (no broker, no SSH needed):** the stock
  config-backup crypt was reversed and a crafted encrypted backup (opensource/docs/incoming/
  cudy-backup-root/) flashed through LuCI System->Backup->Restore gives a root channel on the
  stock firmware (etc/rc.local + /etc/uci-defaults payload carry-over, sysupgrade -r extracts
  arbitrary paths to /). Used it to recover this box end-to-end; the same channel is the new
  documented fallback install path (RUNBOOK section 6). The stock overlay left by the payload
  is gone now because our image reformatted rootfs_data; pair A + stock still selectable.

## 2. Gates (bench-reversal history, 2026-11-14)

| gate | state | receipt |
| --- | --- | --- |
| **G1** FMC reads real flash | GREEN | page-0 magic `UBI#`; level-7 MTD probe found the partition, the EC magic, `vid_hdr_offset = 0x800`, and `PEB0+0x800 = 'U'` |
| **G2** program path | GREEN | a page written by our kernel read back byte-exact through the vendor driver |
| **G3** our kernel + real rootfs + userspace | GREEN 2026-11-14 | vendor preinit, `mount_root`, procd and the full rc.d chain run on our kernel from the squashfs root |
| **G4** Ethernet on our kernel | GREEN via vendor modules | vendor switch/MDIO/PHY/MAC modules load as patched modules; `eth2` up 1 Gbps, `br-lan` 192.168.10.1, ping 3/3 on the 2026-11-14 stack. Our `luofu-mdio`/`luofu-gmac` also carry a link, but **M2 ("no vendor network modules") is NOT met** |
| **G5** Wi-Fi on our kernel | vendor-only | the vendor modules provide the radio; no wiphy from our driver |
| **G6** sustained uptime | GREEN 2026-11-14 | the reset was a userspace watchdog race, not a panic; the initramfs keeper holds the 25-minute timer |

These are bench-reversal gates. They are **not** upstream artifacts; see section 5.

## 3. Current state: bench line at its documented ceiling; the upstream design docs now exist

**Bench lab-kernel line (v6-v17, 2026-11-17/18):** our kernel boots the vendor userspace, the full
vendor module stack loads (`ret=0`, including `hi_kpie`, `hi_swa`, the `hi_lsw_*`/`hi_kcfe_*`
chain, `hi_netif`/`hi_kmsgcenter`/`hi_kipc`), eth2 comes up at 1 Gbps and `br-lan` is created.
v17 removed the HYFI crash (no hyfi preload, ABI-correct bridge hook pointer variables) but HSLINK
then created/destroyed `br-lan` in a loop and userspace went silent; the vendor HYFI/bridge
contract needs the vendor `sk_buff` ABI (+0x74/+0x78) and the vendor bridge patches (hook call
sites, `net_bridge` cache), i.e. a multi-step port. The full evidence trail is in
`EVIDENCE-INDEX.md` and the ledger entries 2026-11-17 08:45/10:15/18:00/18:55/20:15/20:40 and
2026-11-18 06:50.

**Upstream track (2026-11-18):** the missing design layer now exists, but there is still **no
OpenWrt target, board DTS, image recipe, driver series or upstream submission**.

- `opensource/docs/TARGET-DESIGN.md` - concrete design: `target/linux/hisilicon` + `luofu`
  subtarget, FIP trailer/dual-slot/sysupgrade recipe, DTS conversion plan, per-driver upstream
  readiness, acceptance criteria.
- `opensource/docs/ROADMAP-OPENWRT.md` - refreshed to the 2026-11-18 reality (phase plan +
  status notes; superseded claims point at the ledger).
- `opensource/docs/GPL-REQUEST.md` - status 2026-11-18: original request sent 2026-10-01, still
  no reply or evidence copy; ready-to-send follow-up, escalation ladder, tracking table and an
  updated requested-artifacts checklist.
- `opensource/docs/VENDOR-SKB-BRIDGE-PORT.md` - feasibility/design spec for the optional hybrid
  vendor HYFI/bridge lane (ABI deltas, options, offset probe, staged fires, acceptance criteria).
- `opensource/docs/DOCUMENTATION-HUNT.md` - refreshed open-gaps table.
- `opensource/target-skeleton/` + `opensource/docs/TARGET-SKELETON.md` - target files from the
  design (target/linux/hisilicon/luofu Makefiles/Kconfig/profile/board.d, a draft DTS, the
  `fip-slice.py` tool, **and a kernel platform patch series**). Status: **structure + kernel-config
  validated, not compiled into a correct image** - copied into OpenWrt `main` (commit `27663a0`):
  `make defconfig` PASS, `make target/linux/prepare` RC=0 (kernel 6.18.60); patches-6.18/ adds
  arch/arm/mach-hisilicon (clean UP-only machine descriptor, ARCH_LUOFU via the existing
  ARCH_HISI) + Kconfig/textofs; `config-6.18` was canonically re-derived (281-symbol delta,
  idempotent) with the tree's own GCC 14.4 toolchain and the machine code compiles with it. Patch `003` fixes the last compile blocker
  (`TEXT_OFFSET=0x00608000` is not an ARM rotated immediate) with the kernel's own `mov_l`
  idiom, and **`make target/linux/compile` now reaches RC=0** with the real offset, no
  workarounds: zImage produced (local-only evidence, sha256 `45ad00d5...`), linked/load
  address verified as `0x80608000` (mkimage `-a/-e 0x80608000`). This is still **not a
  deliverable image**: no FIP slice, rootfs, target image, dtbs_check or boot
  (`opensource/docs/SKELETON-SMOKE.md`).
- **FIP trailer decoded and generation implemented (2026-11-18, offline):** U-Boot `bootfip`
  fully decoded (gate, 96-byte descriptor, 11-row vendor/board match table, applier validation
  order; uImage CRCs are not checked). `target-skeleton/tools/fip-slice.py make-trailer` now
  generates a fail-closed trailer from user-supplied base DTB + overlays and reproduces the vendor
  2.4.15 (40,828 B) and 2.5.24 containers byte-for-byte; the bench lane still copies its fixed
  40,732-byte artifact. A novel generated trailer still needs **one attended boot**.
  Details: `opensource/target-skeleton/docs/TRAILER-FORMAT.md`.

- **First own-artifact FIP kernel slice assembled and structurally validated (2026-11-18, host-only).**
  `target-skeleton/tools/build-kernel-slice.sh` compiles our draft DTB + a loader-match stub
  overlay (`vendor_id=hsan`, `hsan-luofu`, `board_id=3`, no-op fragment), builds the uImage
  (`-a/-e 0x80608000`, `Linux-6.18.60`), generates a 9,278 B trailer with `fip-slice.py
  make-trailer`, assembles the slice and validates it: size 3,214,542 B, gate `0xd7b7ab1e` at
  `0x310ba8`, 5,436,210 B under the slot limit, reproducible byte-for-byte. This is **not a
  deliverable image and has never been booted**; the bench fire preflight still expects the fixed
  40,732-byte vendor trailer, so adopting this lane needs one attended boot plus preflight/recipe
  updates. Details: `opensource/docs/SKELETON-SMOKE.md` (2026-11-18 slice section).

- **First drivers ported to 6.18 with bindings (2026-11-18, host-only).** `patches-6.18/004`
  adds the CRG clock+reset controller (`drivers/clk/hisilicon/crg-luofu.c`, 16 gate clocks,
  2-cell reset controller, `include/dt-bindings/clock/hisilicon,luofu-crg.h`, YAML binding) and
  `005` adds the watchdog (`drivers/watchdog/luofu-wdt.c`, 6.18 watchdog API, syscon regmap child,
  YAML binding). The shared `0x14880000` page is modelled as one `syscon`+`simple-mfd` node, so
  neither driver maps/claims the MMIO region; no restart handler yet (vendor restart path still
  documented as TODO). Verified in the clone: pristine patch dry-run + OpenWrt prepare RC=0,
  **full `make target/linux/compile` RC=0** (zImage sha256 `50cd07a1...`), both drivers built-in
  with zero warnings from the new files, `dt_binding_check` PASS, DTS compiles with zero warnings
  (8,944 B DTB), clock-ID cross-check 16/16, no lab/bench breadcrumbs. Not hardware-tested; gate
  offsets for one group and reset polarity remain provisional. Details:
  `opensource/docs/SKELETON-SMOKE.md` (driver section).

- **FMC/SPI-NAND and network drivers ported (2026-11-18, host-only).** `patches-6.18/006` adds a
  SPI-MEM controller + SPI-NAND stack for the board's ESMT F50L1G41LC die (17 partitions, CRG
  clock/reset); it relies on OpenWrt's generic v6.19 ESMT support backport for that chip entry, so
  an upstream submission needs that entry or a kernel bump. `007`-`009` add the MDIO bus
  controller (clock + 7 CRG resets) and the Genius PHY (PHYLIB, ID `0x20669a00`/mask
  `0xffffff00`) complete, and GEMAC as an **honest partial** (binding + resource validation; probe
  refuses; DTS nodes disabled; no rings/DMA/NAPI). Per-lane verified: pristine dry-run RC=0,
  prepare RC=0, **full compile RC=0** (zImage shas `51f340ad...`/`2749c294...`), zero warnings from
  the new files, `dt_binding_check` PASS, zero-warning DTS. The combined tree (patches 004-009,
  both lanes merged) compiles its DTS cleanly (9,659 B). Unverified: hardware behaviour (FMC
  ECC/DMA, MDIO handshake, PHY link/autoneg, GEMAC data path). No bench/boot.

- **Machine restart driver ported (2026-11-18, host-only; provisional reset command).** `patches-6.18/010`
  adds `drivers/power/reset/luofu-reboot.c` (+ bindings for the reboot and the SYSCTRL syscon node):
  it saves the stock boot selector with a read-back/write-same (only on the measured `0x10`/`0x11`
  values; never invents it), writes the vendor CRG `softrst_val0/1` pair to the reboot word, and
  falls back to a bounded 1 s watchdog arm if the reset does not take - never parks. Both pages are
  shared syscon regmaps; probe touches no register. Verified: pristine dry-run RC=0, prepare RC=0,
  **full compile RC=0** (zImage `e548bc7b...`, both YAML bindings pass `dt_binding_check`, DTB
  9,891 B zero warnings, config derivation 297/297 symbols idempotent, checkpatch clean). The CRG
  reset command itself is **PROVISIONAL** (vendor-DT values/offset; write order/width never
  measured) and the selector protocol remains [U]; **nothing has run on hardware**.
- **Remaining-driver plan (2026-11-18).** `opensource/docs/REMAINING-DRIVERS.md` (914 lines) is an
  evidence-graded plan for the five blocks with no driver source: pinctrl, thermal, PCIe host
  (Wi-Fi endpoint [X]), internal LSW switch (switchdev, not DSA) and the GEMAC data path. Key
  structural finding: the wired data path lives in **hi_kpie (PIE rings/NAPI/DMA)**, not hi_kmac,
  which only tail-calls it; the internal switch is switchdev and has no source in either tree.
  Estimate: 32-55 focused host sessions + 11-19 attended bench sessions; bench is currently
  blocked (no 6.18 image/install path, fires stopped), so the offline order starts with
  thermal+pinctrl, then PCIe host, then PIE/GEMAC, then LSW.

- **Pinctrl and thermal ported (2026-11-18, host-only).** `011` adds
  `drivers/pinctrl/hisilicon/pinctrl-luofu.c` (+ YAML): vendor pin tables re-verified from
  `hi_kpinctrl.ko` (37 pins/24 groups/24 functions, 5-hit mux, cfg_off=4*pin), six pinconf params
  decoded, probe writes nothing, consumer states still [U]. `012` adds
  `drivers/thermal/luofu_tvsensor.c` (+ YAML): read-only vendor v4 conversion, 6.18 of-thermal API,
  DTS `cls0-thermal` with the vendor trips (115/125 C, 3 C hysteresis, 1 s poll) and no cooling
  map; threshold/IRQ/enable/trim registers undecoded and unwritten. Per lane: pristine dry-run,
  prepare, **full compile RC=0** (zImages `a4686a41...`/`34ed6116...`), 0 warnings, both YAMLs
  `dt_binding_check` PASS, zero-warning DTS (DTBs 9,887/9,799 B), config re-derivation
  idempotent, checkpatch clean. Never booted; no bench.

- **PCIe host, CRG reset-polarity fix, PIE data-path spec (2026-11-18, host-only).** `013` adds
  `drivers/pci/controller/dwc/pcie-luofu.c` (+ YAML): DWC host glue, CRG clock + 4 resets, RC
  mode/iATU from DT `ranges`, aligned-dword DBI accesses, `pci_host_probe`; the hard rules are
  encoded (never read the misc window), RC/endpoint nodes stay disabled (Wi-Fi endpoint `[X]`).
  The lane found a real defect in `004`: the vendor reset class is **active-low** (assert clears,
  deassert sets; measured `0x14880034 = 0x000ff309` with both RCs up), so `014` swaps the reset
  operations and inverts `reset_control_status`. `docs/PIE-DATAPATH.md` (743 lines) specifies the
  real wired data path (the MAC owns netdev/phylink, **PIE owns rings/DMA/NAPI**), correcting the
  earlier layering note. Combined verification: series 001-013 full compile **RC=0** (zImage
  `8654b99a...`, 0 warnings/errors, all CONFIG_LUOFU_* symbols, DTS 10,133 B zero warnings); `014`
  compiles as the changed driver object in the same tree. Nothing booted.

- **PIE packet-engine draft (015) and LSW switch spec (2026-11-18, host-only).** `015` adds
  `drivers/net/ethernet/hisilicon/luofu-pie.c` (+ YAML): validates window/clock/reset/4 named
  IRQs/`dma-coherent`, allocates coherent RX/TX ring bookkeeping, then **refuses to probe**
  (`-EOPNOTSUPP`) - no register access, clock, reset, IRQ or NAPI, because the read-only P3
  inventory is not captured; DTS node disabled. Lane-validated: prepare/compile RC=0 (zImage
  `5231214b...`), zero warnings, `dt_binding_check` PASS, DTB 10,193 B zero warnings, config 307
  symbols idempotent, checkpatch clean. Combined whole-series verification (patches 001-015 applied
  from the repo in a scratch tree): prepare RC=0, **full compile RC=0** with 0 warnings/errors,
  zImage `c82d0ffe...`, all `CONFIG_LUOFU_*` drivers built in (including the polarity-fixed CRG),
  combined DTS 10,193 B with zero warnings. `opensource/docs/LSW-SPEC.md` (1,375 lines) decodes the
  internal switch: module layering, synthetic module-id register map, port/queue/qid model, table
  formats, and two corrections - the vendor switchdev handlers are **stubs** in the shipped build
  and its rootif write is a userspace compatibility layer, not a hardware API; recommended shape
  is switchdev over per-port netdevs, D0-D2 plan. No driver for the switch yet.

- **First real target image built (2026-11-18, host-only; never flashed).** The image recipe is
  now wired (`image/luofu.mk` real `Build/` stages, `luofu-ubinize.cfg`, `platform.sh` with a
  real structural `platform_check_image` and a refusing `platform_do_upgrade`,
  `opensource/target-skeleton/tools/luofu-image.py`,
  `KERNELNAME:=zImage`). In an isolated OpenWrt main clone, `make world -j16` reached **RC=0**,
  producing `openwrt-hisilicon-luofu-cudy_wr3000-v2-squashfs-sysupgrade.bin` (6,185,262 B, sha256
  `362ca4ec...`) with the own FIP kernel slice (3,285,206 B, `e0826f8e...`), rootfs UBI (2,883,584 B,
  `97ba0488...`), generated trailer (10,958 B `0cf73b47...`) and manifest; the first (001-015) build
  was byte-reproducible and the final corrected (001-017 + selector/recorder) build also reached RC=0. The
  container and all structural fields were independently re-read (`luofu-image.py check-container`
  PASS; real `platform_check_image` PASS; corrupted/wrong-board/foreign images refused). **Nothing has been flashed or booted**;
  the A/B install path is implemented and mock-tested (never executed on hardware) and the
  factory/first-install path remains [U].

- **A/B selector + install path implemented (2026-11-18, host-only; hardware-unproven).** `017`
  adds `drivers/soc/hisilicon/luofu-selector.c` (+ YAML/ABI doc): a syscon-regmap interface on the
  existing SYSCTRL node (no second ioremap) exposing `current_pair` (`a`=0x10, `b`=0x11,
  `manual-b`=0x21, uninitialised/unknown), `raw`, and a write-only `next_pair` that accepts only
  `a`/`b`, does a low-byte RMW preserving the upper 24 bits and verifies the whole-cell read-back;
  probe touches no register. The 0x21 research (`SELECTOR-0x21.md`) corrected the provenance: the
  env `bootflag` is the actual pair selector, the cell is the failure record, 0x21 is the project's
  bench value (the vendor writes only 0x10/0x11), and a successful boot requires userspace to
  re-record the running pair.
  `platform_do_upgrade` is now implemented: two-witness active-pair detection (selector +
  booted rootfs slot), label-only inactive slot selection (`kernelb`+`rootfsb` after A, vice
  versa), slot-size validation, `mtd write` kernel + `ubiformat` rootfs with read-back, sync, then
  the selector store (last step, A pair preserved on failure); it never touches the active pair,
  `rootfs_data` or the env blocks, and refuses 0x21/unknown/mismatch/oversize/foreign images.
  A boot-time recorder (`/etc/init.d/luofu_record_pair`, S96) now re-records the running pair from
  the booted rootfs slot, closing the silent-rollback gap for our image. Mocked harness passes
  **94/94** fixture assertions and **100/100** against the real rebuilt container (A→B and B→A
  slot choice, kernel→rootfs→sync→selector order, recorder scenarios, every refusal path). Full
  001-017 series compiles cleanly; the corrected image is the final build above. **No write has
  been executed on the router**; the in-boot cell/env re-stamp, NAND writes and first boot of the
  written pair are the remaining attended validations.

- **Reversal report and review-form submission series (2026-11-18, host-only).**
  `REVERSAL-REPORT.md` (1,543 lines) consolidates the whole reversal with an evidence map and the
  remaining gates. `opensource/upstream/series-6.18/` is the 001-017 series in submission form:
  cover letter, 17 commit messages, MAINTAINERS proposal, tree-placement rationale, sequential
  `git am`/`patch(1)` validation on pristine linux-6.18.60 (RC=0, identical trees) and checkpatch
  (0 errors; 46 warnings / 4 strict checks, all enumerated). Pre-submission work is documented:
  split bindings from drivers, add MAINTAINERS, fold `014` into `004` for bisectability, DCO
  identity/provenance, regenerate `008` on mainline. **Not submitted**, nothing booted.

- **MAC source resolved; remaining SoC blocks decided (2026-11-18, host-only).**
  `opensource/docs/MISC-SOC-BLOCKS.md` (1,146 lines) decodes the remaining SoC blocks. Key result:
  the **factory MAC is in the encrypted `bdinfo` partition** (mtd6) with a plaintext 6-byte copy at
  `0xde00` (vendor userspace uses `mtd_get_mac_binary bdinfo 0xde00`; WAN = base+1); the efuse has
  **no MAC cell**, `fac` has no plaintext MAC, and U-Boot `ethaddr` is a random locally-administered
  address, not the factory MAC. Other decisions: eFuse write path not to be ported (one-way
  fences/key material), RNG is a software jitterentropy wrapper (drop), LED PWM is absent on this
  board, PMU PWM is the `vdd_logic` pwm-regulator (optional attended power-rail work), and the CRG
  parents/PLLs/muxes are decoded for a future clock-model extension (the vendor's real parents are
  recorded; patch `004`'s "provisional 0x20 offsets" are resolved in the decoded table). No
  bindings invented; TARGET-DESIGN open question 5 is now resolved.

- **SMP vendor bring-up decoded; draft platsmp patch 018 (2026-11-18, host-only).**
  `opensource/docs/SMP-RE.md` decodes the vendor `hisilicon,hsan_smp` method from the stock kernel
  (recovered vmlinux + kallsyms): a `CPU_METHOD_OF_DECLARE` entry with only `smp_boot_secondary`,
  which maps SYSCTRL/CRG, writes `secondary_startup`'s physical address to the SYSCTRL pen word
  (`+0xc00`), RMW-clears the core's two CRG resume bits (`0x16/0x18` CPU0, `0x17/0x19` CPU1 at
  `CRG+0x38`) and sends the wakeup IPI - **no SMC/HVC/PSCI** anywhere (correcting the earlier
  "pen/smc" assumption; pen [V], SMC [X]). Patch `018` adds `arch/arm/mach-hisilicon/platsmp.c`
  (`CPU_METHOD_OF_DECLARE(luofu_smp, "hisilicon,luofu-smp")`, fail-safe `-ENODEV` when nodes are
  missing), the machine refactor and the DTS `enable-method` via the shared patch. Validated:
  001-018 series applies and compiles (RC=0, zImage `ae59d998...`, zero warnings attributable to
  the new files, `platsmp.o`/method table linked, TEXT_OFFSET unchanged), dt_binding_check/DTS
  clean, config derivation idempotent. **The release has never run on our kernel**; pen consumer,
  CRG-bit semantics, SCU pre-state, TWD/GIC and secure-world traps are the attended gates. For the
  UP-first submission the DTS enable-method hunk is dropped (driver inert/fail-safe without it).

- **Factory-MAC provisioning implemented (2026-11-18, host-only).** The target image now reads
  the factory MAC from the encrypted `bdinfo` partition at **`0xde00`** via OpenWrt's
  `mtd_get_mac_binary bdinfo 0xde00` (fallback: label-based `/dev/mtdN` read), validates it
  (rejects non-MAC/all-zero/all-ff/multicast/locally-administered/`00:00:00`/WAN-wrap), derives
  LAN = base and WAN = base+1 with OpenWrt `macaddr_add` semantics, applies via `board.d`
  `ucidef_set_interface_macaddr`, and falls back to a logged locally-administered random pair when
  bdinfo is missing/corrupt (never writes factory data, never mixes in U-Boot `ethaddr`). Mocked
  harness: **103/103** assertions (both read paths, label-not-index, exact offset with decoys, all
  rejections, derivation, random fallback); isolated clone `make world -j16` RC=0 with the scripts
  installed byte-identically in the image (sha256 `54652e56...`, `check-container` PASS). Interfaces
  remain placeholders until the switch port map exists, so MACs currently reach `board.json` only;
  nothing booted.

- **CRG gate parents + fixed clocks + read-only PLL/mux model (019, 2026-11-18, host-only).**
  `019` extends the CRG driver with the real decoded gate parents (`ahb`, `gemacN`, `lsw_dp`,
  `lsw_pfe`), two **read-only** PLLs (0x198/0x1e0: `.recalc_rate`/`.is_enabled` only, no
  `.set_rate`; the vendor PLL write protocol was decoded but deliberately not implemented because a
  wrong store can hang the core), two **read-only** muxes (0x138: `.get_parent` only; CPU mux never
  writable) and the missing fixed clocks (`gemacN` 125 MHz, `lsw_dp` 166 MHz, `lsw_pfe` 333 MHz,
  `efuse_ring` 20 MHz). The vendor `hi_clk.ko` rate equation is reproduced: parent * (int +
  frac/2^24) / fbdiv with divider-select fields; probe stays register-free. Validated in an isolated
  clone (series 001-019): prepare/compile RC=0, zImage `4456b0ec...`, zero warnings, TEXT_OFFSET
  unchanged, `dt_binding_check` PASS, DTS zero warnings (11,346 B), config idempotent, checkpatch
  0/0. **PLL rates/mux parents are decoded, never measured**; attended read-only `clk_summary`
  check remains.

- **Public-strategy pivot (2026-11-18): curated public repos + notebook cleanup.** Owner decision:
  the work is intentionally public for career purposes, so novel work is published as curated repos
  with fresh histories while the root notebook is kept as the raw record. Published: 
  **https://github.com/ShibbityShwab/cudy-wr3000v2-cve** (public, MIT, 13 files; CVE-2026-71960/71961
  and systime-RCE writeups + sanitized demo PoCs, no secrets/per-unit data; API-verified) and
  **https://github.com/ShibbityShwab/cudy-wr3000v2-openwrt** (public, fresh history, 5 curated
  commits/138 files: showcase README, 14 design/RE docs, target-skeleton with patches 001-019,
  image/A-B install layer, 19-patch review-form series, tools/tests; MIT+GPL-2.0 split; no vendor
  binaries; API/fresh-clone verified clean). Root notebook: local redaction in
  progress (exposed lab password and per-unit MACs in HEAD) plus PUBLISH.md policy and curated links;
  **not pushed yet** pending owner approval. Legacy `open-firmware` submodule remains public with 10
  vendor `.o` blobs in history/tree (B0) and the full history-purge plan is documented in
  `opensource/docs/PUBLISH-PREP.md` (non-destructive; owner-gated). Security note: the lab web-admin
  password in old public history must be treated as compromised (rotation recommended; the current
  stock build no longer accepts it).

- **First-install-from-stock tooling ready (2026-11-18, host-only; not run on device).**
  `tools/first-install-stock.sh` is a fail-closed, attended installer: read-only inspection by
  default; `--write`/`--handover`/`--reboot` require `--attended --recovery-armed` and a validated
  `--image`; it writes **only the inactive pair** (kernel via `mtd erase`+`mtd write`, rootfs via
  `ubiformat`) with full-region sha256 read-back, aborts on bad blocks, never writes the active
  pair/rootfs_data/env/vendor data, and performs the selector handover using only the measured
  `SELECTOR-0x21` semantics (A=0x10/B=0x11, selector last, env-unchanged check; 0x21 never used).
  Mocked harness: **144/144 assertions**, including the real built container through
  `luofu-image.py check-container`; design/recovery/rollback in `opensource/docs/FIRST-INSTALL.md`
  and the RUNBOOK pointer. **Nothing has been written to the device.**

- **Public publishing completed (2026-11-18).** The owner approved publication: the root notebook
  was fast-forward pushed (`master` 359ee59..51049b9) after removing the last vendor-derived
  artifacts from HEAD (`patched/*.lua` are now local-only/gitignored), and the legacy submodule was
  pushed to a clean tip (`7ff9242..9978723`; its pre-policy history still contains the vendor `.o`
  files - optional purge plan in `opensource/docs/PUBLISH-PREP.md`). Remote trees verified clean
  (no `.ko/.o/.bin/.img/.dtb/.ubi`, or `.lua` in root). Live curated repos:
  `cudy-wr3000v2-openwrt` (portfolio: docs + 001-019 series + tools) and `cudy-wr3000v2-cve`
  (security research). The exposed lab credential was confirmed by the owner to be the vendor's
  stock/default password (low risk; optional rotation remains hygiene).

- **First read-only silicon inventory COMPLETE (2026-11-18, attended, no writes).** The bench
  inventory ran end-to-end: **600/600 allowlisted reads, one boot, 0 errors, 0 failed batches**,
  40 expected-value checks pass and 16 PIE expected-token corrections; post-run health fine. Live
  measurements closed the big `[U]` items: **PIE only channels 0/1 are active** on stock wired-only
  (TX bases 0x825c0000/0x82600000, RX 0x82420000/0x82518000, configs 0xc/0x8; ch2/3 ring regs 0 and
  RX IRQ masked; DT tx_ring=[0xc,2], rx_ring=[8,0x600]x2); **LSW qid table A** has 72/128 words -
  ports 4..12, 8 slots, qids `0x101..0x148`, table B zero; **queue/flow DDR windows** resolved to
  `0x80000000`/4 MiB and `0x80400000`/1 MiB from the live U-Boot overlay; CRG gates/resets/mux/PLL
  raw words captured and `clk_summary` shows CPU 1.2 GHz, lsw_dp 166 MHz, lsw_pfe 333 MHz, gemacN
  125 MHz, ahb 200 MHz, apb 100 MHz, osc 20 MHz (the decoded PLL equation reproduces 1.2 GHz);
  **SYSCTRL pen word = 0x80609680**, exactly SMP-RE's `secondary_startup` target (validates patch
  018), selector `0x10`, reset record `0x82000000`, cmdline `maxcpus=2 nr_cpus=2`. The tool's
  context capture was empty because stock busybox lacks `od`; fixed to use `hexdump` with `od`
  fallback (145/145 tests pass) and the DT values were re-read read-only into a provenance-stamped
  `followup/` sub-bundle. Bench torn down afterwards (TFTP/broker down); box stock and pingable.
  Analysis/spec updates land in `opensource/docs/INVENTORY-2026-11-18.md`, `PIE-DATAPATH.md`,
  `LSW-SPEC.md`, `MISC-SOC-BLOCKS.md`, `SMP-RE.md`.
- **Read-only bench inventory tool ready (2026-11-18, host-only; never run on hardware).**
  `tools/bench-inventory.sh` performs **600 static allowlisted 32-bit reads** (LSW/PIE/CRG/SYSCTRL)
  under fail-closed gates (attended/transport/no-active-fire/bench-link PASS/recovery READY/
  read-only UART/stock health) with re-scanned read-only scripts, a denylist for the RC misc window
  and forbidden CA, aligned dwords only, batching/timeouts, and PARTIAL/INVALID handling. Evidence
  bundles carry spec-mapped JSON/TSV, raw batches, DT/mtd/cmdline/UBI/clk context and SHA256SUMS;
  the attended procedure and expected-value tables are in
  `opensource/docs/BENCH-READONLY-INVENTORY.md`. Mocked suite: **145/145** assertions PASS, shellcheck
  clean. This is the first step of the next attended session (it closes the LSW D1b baseline, PIE P3,
  clk-rate and SYSCTRL [U] items without any write).

- **PIE datapath ring engine + GEMAC front end implemented (020, 2026-11-18, host-only).**
  Patch 020 turns the patch-015 PIE scaffold into a real datapath built on the measured baseline:
  coherent 32-byte descriptor rings for the **measured 2 RX / 2 TX channels** (log2 8 RX + 1536 B
  buffers, log2 12 TX), recovered v250 init sequence (mask-all → unmask-active, global RX enable
  via 0x3200 bit0), four IRQs with the recovered schedule/mask/ack order, NAPI RX polling that
  recycles completions but **does not decode the still-`[U]` status/length words**, TX producer
  with poll completion, and read-back verification that tears the engine down on mismatch. The
  probe is **fail-closed**: it refuses with `-EOPNOTSUPP` before any register write/clock/reset/IRQ
  unless `luofu_pie.arm=1` is on the cmdline, and the DTS nodes remain disabled. GEMAC becomes a
  phylink/netdev front end only when armed and writes only the measured 1 Gbps link words.
  Validated in an isolated clone: series 001-020 applies RC=0, prepare/compile RC=0 with **zero
  warnings under `CONFIG_WERROR=y`** (zImage `dfc7b753...`), TEXT_OFFSET unchanged,
  `dt_binding_check` PASS, board DTS zero-warning, config idempotent, checkpatch 0/0/0. **Never
  run on hardware** - attended ring/IRQ/descriptor checks remain.

- **LSW read-only D1b baseline probe implemented (021, 2026-11-18, host-only).** Patch 021 adds
  a register-map driver and a **read-only** probe of the measured baseline: new
  `luofu-switch-regs.h` with every offset/value graded in-line and a 17-window model (15 MMIO
  windows mapped; the measured DDR windows `queue=0x80000000/4 MiB` and `flow=0x80400000/1 MiB`
  validated from DT and never ioremapped), variant `hwver=0x250` match data (no ID register was
  measured, so none is invented), a fail-closed powered-state gate through the CRG syscon gate
  bits + corrected active-low resets (refuses without touching the block), validation of the 30
  measured baseline words, word-for-word re-derivation of both qid maps (384 words), the
  `port_bitmap <0xf01 0x1ff0>` baseline check and port-ownership resolution without netdev
  registration. **It performs no writes at all** (no `writel`); the qid-table write recipes are
  documented as the D1b W2 set but not executed, and the probe always exits `-EOPNOTSUPP`.
  Validated in an isolated clone: series 001-021 applies RC=0, prepare/compile RC=0 with **zero
  warnings under `CONFIG_WERROR=y`** (zImage `96b927d3...`), TEXT_OFFSET unchanged,
  `dt_binding_check` PASS, board DTS zero warnings, config symbol-identical/idempotent,
  checkpatch 0/0/0, inventory cross-check 0 mismatches. **Never run on ARM** - W3/W4/W5/W6 are the
  attended write-stage checks.

- **Submission form now 001-021; curated repo synced (2026-11-18).** The review-form series was
  extended with **020** (PIE datapath + GEMAC: fail-closed `luofu_pie.arm=1` gate, coherent
  measured rings, RX decode still `[U]`) and **021** (read-only LSW D1b probe, no writes, W2-W6
  attended campaign owed), revalidated on pristine linux-6.18.60: **patch(1) 21/21 and git am
  21/21 RC=0 with identical trees**, checkpatch **0 errors** (53 warnings/6 strict CHECKs), 42/42
  hashes OK. Both sit in the RFC/partial-drafts "do not merge" group with their dependencies
  documented. The curated public repo **cudy-wr3000v2-openwrt** was synced to source HEAD
  `6bcea12` (push `ee5b882`): new inventory + bench-inventory docs, measured spec updates,
  patches 020/021, port notes and status tables; API/fresh-clone verified clean; a follow-up sync
  brings its review-form copy to 001-021. The remaining review gaps are mechanical/documentary
  (binding split, MAINTAINERS entry, 0014->0004 fold, DCO identity, second-boot stability sample).

- **MILESTONE 2026-11-19: our kernel 6.18.60 + our OpenWrt rootfs booted to userspace on the
  WR3000 v2.** U-Boot failover booted kernelb (1 CPU: the image carries series 001-017, SMP patch 018 was not in this build), UBI attached rootfsb, ubiblock0_0 ->
  squashfs mounted, /sbin/init -> preinit -> procd -> kmodloader -> urngd -> overlayfs ->
  console prompt. Fixes: built-in CONFIG_CMDLINE_FORCE (loader supplies no cmdline; DTB bootargs
  crashed U-Boot), 4 KiB squashfs padding (ubiblock rounds to 512 B), CONFIG_XZ_DEC_ARM=y
  (squashfs uses XZ ARM BCJ), semantic UBI-volume read-back verification (ubiformat rewrites
  image_seq), single-write selector recipe. Evidence: build/evidence-firstboot/
  (uart-boot8-SUCCESS.log, SUCCESS.md). The box is running the debug-CRC kernel (slot sha
  897d4926...); a clean production image e893c388... (config-verified) was rebuilt but not yet
  re-flashed. Remaining gaps: no network (LSW/PIE/GEMAC netdevs not wired), no persistent overlay
  (no rootfs_data volume; tmpfs fallback), /lib/functions/board.sh missing for board_detect.

- **Minimum connectivity path implemented (022/023, 2026-11-19, compile-validated only).**
  Patch 022 adds the gated LSW write path: default stays the 021 read-only probe; luofu_lsw.arm=1
  runs W3 (gate clocks + resets, powered-state verify, read-only snapshot, no LSW writes), and
  +luofu_lsw.qidmap=1 runs W4/W5 (conformance gate, W2 qid-table programming for table A ports
  4-12 and table B ports 40-43, word-by-word read-back, restore on mismatch). Patch 023 makes GEMAC
  register netdevs only when PIE is armed and the switch is ready (and fixes the 020 draft's
  PHYLINK_DEV type to PHYLINK_NETDEV, which would have kept carrier dead). DTS enables
  lsw/pie/gmac1-4 with measured port ids. Validated in an isolated clone: **23/23 patches apply,
  compile RC=0 with zero warnings under WERROR** (zImage 5903db04...), bindings/DTS/config clean,
  checkpatch 0/0/0. **Never executed on hardware** - the next attended boot must run W3 -> W4/W5 ->
  PIE arm and then test carrier/DHCP; PIE RX decode and TX-to-LSW-egress mapping remain [U].

- **Final full-series image with persistent overlay ready (2026-11-19, host-validated, not flashed).**
  Image 6,205,742 B sha256 15dae772... built from the **full 001-023 series** (SMP, clock tree,
  PIE datapath, LSW probe, gated LSW W2/W3/W4/W5 writes, GEMAC netdev readiness) plus the boot
  fixes (CMDLINE_FORCE, XZ_DEC_ARM, 4 KiB padding). Rootfs UBI now carries a dynamic
  **rootfs_data** volume (reserved_pebs 9, autoresize) so mount_root gets a persistent UBIFS
  overlay instead of tmpfs; the stale board.sh reference was removed and a build-time guard
  checks board.d helper sources. Marker: BOOT-VERIFIED RECIPE / NOT FLASHABLE-UNTIL-INSTALLED
  (records the earlier 001-017 userspace boot; this rebuild is untested on hardware). Harnesses:
  first-install 144/144, abinstall 100/100, MAC 103/103, check-container PASS. **The next attended
  boot is the first test of SMP/CPU1, the persistent overlay and the connectivity gates** - the
  box still runs the proven 001-017 image.

- **Review-form series finalized at [PATCH 00/23]** (2026-11-19): 022 (gated LSW write path:
  default read-only; W3/W4/W5 behind luofu_lsw.arm=1 and +qidmap=1, conformance gate, readback,
  restore-on-mismatch, never executed) and 023 (GEMAC netdev readiness, PHYLINK_NETDEV fix,
  registers only when PIE armed + switch ready) regenerated with cover/mapping/MAINTAINERS/
  rationale/validation; pristine-6.18.60 revalidation patch(1) 23/23 and git am 23/23 RC=0 with
  identical trees, checkpatch 0 errors/56 warnings/6 strict checks, 46/46 hashes OK. Both are
  RFC/do-not-merge drafts; the attended W3/W4/W5/PIE gates are unexecuted.

- **All surfaces synced and current (2026-11-19).** Curated public repo
  cudy-wr3000v2-openwrt was synced to the final state and pushed (tip 1b53485): full 001-023
  series, overlay image recipe, final image facts 15dae772..., connectivity gate plan and honest
  caveats; independently revalidated 23/23. All repos are committed and pushed; no work is in
  flight. The box runs the proven 001-017 image (console-only); the final 001-023 image is staged
  for the next attended session (SMP/CPU1 + persistent overlay + LSW/PIE gates).

- **Egress (025) + bdinfo-MAC nvmem (026) integrated; final image rebuilt to 001-026**
  (2026-11-19). Patch 025 adds the gated W4 egress/dp/eqm/ips init write stage (vendor order,
  conformance gate, readback/restore; W3 -> W4 -> W5 order) and closed the port_bitmap/EQM
  command-word decode; per-frame TX carries zero LSW writes, but EQM queue tables and qid->egress
  remain [U]. Patch 026 exposes the factory MAC at bdinfo+0xde00 as read-only MTD nvmem with
  mac-base cells for the GEMAC nodes, plus board.d LAN/WAN mapping ahead of the unchanged
  userspace provisioner. Final image 6,205,742 B sha256 aa642862... (001-026 + rootfs_data
  overlay, check-container PASS, harnesses 144/100/103/82) supersedes 15dae772; still NOT
  flashed. Remaining network unknowns: PIE RX decode never executed, LSW EQM queue tables/
  qid->egress [U], nvmem MAC read unverified.

- **PIE completion/TX decode (024) integrated; final image rebuilt to 001-026 with the PIE DTS**
  (2026-11-19). Patch 024 decodes RX completion length/status/port and the full normal non-TSO TX
  descriptor from the vendor module, delivers frames via napi_gro_receive to the per-port netdev,
  implements ring pointer/doorbell/reclaim semantics, and requires hisilicon,port (8..12) in the
  DT; bindings updated. Validated: 001-024 apply 24/24, compile RC=0 zero warnings, cross-lane
  fully-clean 001-026 compile RC=0. Final image 6,205,742 B sha256 26dde6fe... (kernel slice
  3,307,134 B with the port properties, rootfs squashfs + dynamic rootfs_data; harnesses
  144/100/103/82, check-container PASS) supersedes aa642862/15dae772; still NOT flashed.
  Remaining network unknowns: EQM qid->egress mapping [U], nvmem MAC read unverified, and the
  attended W3/W4/W5/PIE-gate run.

- **Review-form series finalized at [PATCH 00/26]** (2026-11-19): 024 (PIE RX completion/TX
  descriptor decode, arm-gated), 025 (gated LSW W4 egress/dp/eqm/ips write stage), 026 (bdinfo
  MAC read-only MTD nvmem + board.d map) added with regenerated cover/mapping/MAINTAINERS/
  rationale/validation; pristine-6.18.60 revalidation patch(1) 26/26 and git am 26/26 RC=0 with
  identical trees (63 files, +10,276/-4), checkpatch 0 errors/58 warnings/6 strict checks,
  52/52 hashes OK. All three are RFC/do-not-merge drafts; attended decode/egress/nvmem gates
  unexecuted.

- **All surfaces final and clean (2026-11-19).** Curated cudy-wr3000v2-openwrt pushed to f74ce61
  (001-026 series, patches 024-026, final image facts 26dde6fe..., gates/[U]s, independently
  verified 26-patch/52-hash/harnesses clean). All repos committed and pushed; no work in flight.
  Box runs the proven 001-017 image (console-only); final 001-026 image 26dde6fe is host-validated
  and staged for the next attended session (SMP/CPU1 + persistent overlay + gated LSW/PIE path).

- **BENCH MILESTONE (2026-11-19): full 001-027 gate image boots with persistent overlay; W3/W4/W5
  accepted on silicon; PIE armed; GEMAC netdevs up with 1 Gbps carrier.** W4 probe config
  programmed+verified (dp+0x1c=0x10000 ... fam+0x504=0x2000), W5 qid map programmed, eth2 in
  br-lan forwarding. ARP/ping still fails (no frame traverses the PIE RX/TX datapath yet); SMP
  still 1 CPU (pen 0x8070a000, CPU1 failed even with all resume bits cleared). The earlier CRG
  regression was fixed (read-only mux .set_parent violates 6.18 clk-core rules). Box runs the gate
  image (console-only, recovery proven); next is a PIE TX/RX trace image, then SMP.

- **PIE trace (2026-11-19): TX descriptors are accepted/consumed by the engine, but no frame
  reaches the wire and no RX is delivered.** Trace image 36da0bd8 (patches 001-030) reproduced the
  gate milestone (W3/W4/W5 accepted, PIE armed, GEMAC netdevs, 1G carrier); TX doorbells written
  and the TX read pointer advances (1,3,5,...,0xb), so submission works. Host sniff sees only its
  own ARP requests (no box frames) and the PIE RX trace is empty. Blocker: the EPS channel map/
  companions and EQM queue tables (W3 snapshot: eps ch7=0x0 vs vendor 0x83090, companions 0x0 vs
  0x8000ffff/0x8001ffff, eqm+0x40=0x0 vs 0x80000000) were never programmed - exactly the [U]
  area the egress lane excluded. Next: decode/gate those writes + RX poll counters.

- **W6 EPS channel-map gate (2026-11-19): accepted and verified, but the data path still does not
  pass frames.** Image 1db10314 (001-031) programmes the measured EPS channel-map/companion words
  (readback-verified) and still reports READY with GEMAC netdevs; TX descriptors are consumed
  (doorbells + TX read pointer advance) but no box frame reaches the wire, and the new RX-poll
  trace never fires (no PIE RX interrupts at all). Conclusion: EPS maps alone are insufficient;
  the next layer is the queue-manager/EQM init (queue tables + per-port MAC<->EPS deque config),
  which must be decoded from the vendor before another write attempt. SMP still 1 CPU. Box runs
  the EPS image (console-only, recovery proven 6x); evidence under
  build/evidence-bench-gates/2026-11-19/.

- **CPU1 release diagnosed; patch 033 ready as a one-boot measurement (2026-11-19).** The pen
  value 0x8070a000 is correct (our secondary_startup = _text+0x102000 due 6.18 STRICT_KERNEL_RWX
  layout; vendor used _text+0x1680) and the stock U-Boot polls the pen with MMU off, so the IPI is
  not the release. Remaining: CPU1 never consumes the pen vs dies in the 6.18 secondary entry.
  Patch 033 adds default-off attended gates: diag (SCU/pen/resume re-reads), a pen-probe stub that
  prints MPIDR+“P” then branches to secondary_startup (proves consumption), SCU power-mode,
  all-bits/force-pen/retries, with vendor two-bit release semantics + explicit ordering. Validate
  001-033 host-side only; next boot makes the failure measurable. SMP still 1 CPU until then.

- **W7 queue-manager init integrated; combined W7+SMP-probe image built (2026-11-19).** Patch 032
  (submodule 32f16b7) decodes the EQM indirect engine and the full queue-manager init set (tables
  19/32/35/17/16/34, 169 entries/845 words for qids 1..72) and adds luofu_lsw.qminit=1: EQM-idle
  refusal, two-read snapshot, write via the decoded engine, readback of all 845 words, full restore
  on mismatch; ready() requires the complete W3-W7 set. Host-validated 001-032 apply/prepare/compile
  RC=0 zero warnings. Combined bench image 6,205,742 B sha256 14791958... bakes all five switch
  gates + PIE arm + SMP diag/probe into the cmdline (patches 001-033); NOT flashed yet (box still
  on the EPS image 1db10314). Next attended boot: W7 verified + pen-probe "1P" + one ping/tcpdump.

- **W7 run (2026-11-19): fail-closed refusal at the first EQM readback (safe, no partial path).**
  Snapshot 169 entries/845 words stable, EQM idle; table 19 entry 0 word 0 read back 0x3fff vs
  expected 0xffffffff -> full restore, readiness refused, GEMAC registered no netdev (fail-closed
  works). The QM lane is fixing the write/readback implementation. **SMP probe: no pen
  consumption** - diag shows pen 0x8070a000, resume 02a00000 (mask 02800000), SCU status 00, no
  "1P" stub output, CPU1 offline; the SMP lane is preparing the next single-variable variant
  (SCU power/CRG measurements). Box runs the W7 image (console-only), recovery proven 7x; evidence
  under build/evidence-bench-gates/2026-11-19/.

- **SMP diagnosis corrected; patch 034 ready (2026-11-19).** The W7-run "no 1P" was invalid: the
  built-in module_param tokens were silently unknown (correct names would be platsmp.*), and SCU
  status 00 means NORMAL, not dormant. Patch 034 uses bare __setup knobs, dumps SYSCTRL/CRG/SCU
  unconditionally at prepare/pre/+1 ms/+21 ms (read-only), and makes a marker-backed pen stub the
  default (prints MPIDR nibble + "P", then branches to secondary_startup; luofu_smp_probe=0 is the
  plain-entry control). Host-validated 001-034 apply/prepare/compile RC=0. Next boot: marker/1P =
  pen consumed -> direct-entry control or instrument __secondary_switched; no marker = core never
  consumes it -> cold boot, clear_mask variants, earlier pen write. QM lane still fixing W7.

- **W7 verification fixed (table 19 write-only) and final combined image built (2026-11-19).**
  Patch 032 revision acknowledges the write-only table-19 record (same vendor bytes, completion
  verified, read view logged) and verifies the other tables only on the fields the vendor's own
  readers consume (per-field masks, restore skips write-only entries). Combined image
  6,205,742 B sha256 5d2c5476... carries patches 001-034, the five switch gates + PIE arm, and the
  default-on SMP pen-probe/dumps from 034 (no cmdline token needed). Host-validated; NOT flashed.
  Next boot: W7 expected 168 verified on vendor-read fields + 1 write-only acknowledged, 034
  dumps/marker/1P, then ping/sniff. Box runs the failed-W7 image (console-only, recovery 7x).

- **Final image 5d2c5476 run (2026-11-19): W7 table-19 ack works; table-17 read-view mapping bug
  caused restore/refuse; SMP probe marker mapping failed but pen untouched.** W3-W6 verified;
  W7 169-entry snapshot stable and table 19 acknowledged write-only; table 17 entry 17 word 0 read
  0x0 vs expected 0xbb8 with expected words visible in read-view slots 1..3 -> EQM read/write
  data-word mapping/order off by one; driver restored, powered down, refused (GEMAC no netdevs).
  034 dumps ran; SCU ctrl=3 config=0x511 status=0x03030000 cpu0/1=0; prep pen 0 (loader state),
  write 0x81195000 remained, marker ioremap failed, no 1P -> CPU1 likely never consumed pen (probe
  instrumentation to fix). Both lanes reopened; box on this image (console-only, recovery 8x);
  evidence uart-w7smp-final.log sha f27437b2....

- **SMP probe marker fixed (2026-11-19, patch 035).** 034's "cannot map marker" was ioremap on
  System RAM being rejected (and the UART poll was unbounded), so the probe was inconclusive; 035
  writes MPIDR to marker word0 on entry, marker word1 = PEN! after a bounded poll, reads back via
  cache maintenance + linear map, and re-reads in late_initcall. Lane also proved loader-left pen 0
  is expected (stock 0x80609680 was the vendor kernel's runtime write; 034 observing 0 proves the
  loader's clear-pen path ran), SCU status 0x03030000 = CPU0/1 NORMAL + CPU2/3 off, SCU ctrl=3/config
  0x511 = 2 cores, CRG resume matches the stock 2-CPU reference. Next boot: consumed=yes -> direct
  entry/__secondary_switched; consumed=no -> cold boot, then probe=0/power=1/clear_mask controls.
  Host-validated 001-035 apply/prepare/compile RC=0. QM lane still fixing EQM read mapping.

- **Combined image 75868fe0 built (2026-11-19): W7 tiered verification + SMP marker fix.** Patches
  001-035; W7 STRICT only on bench-proven fields (table 32 priorities, table 35 word0 bytes1-2,
  table 17 words1..3 = 91 entries), DIAG read views for tables 16/34 (77), ACK for write-only table
  19 (1); expected success line 91/77/1 then GEMAC registration. SMP 035 stores MPIDR on entry and
  PEN! after a bounded UART poll, marker read via linear map + cache maintenance, probe on by
  default. Image 6,205,742 B sha256 75868fe0... (check-container PASS), NOT flashed. Next attended
  boot tests W7 + SMP + traffic; box on previous image, recovery proven.

- **W7 rev3 arms the data path: queue-manager accepted, GEMAC netdevs + 1G carrier, br-lan
  forwarding (2026-11-20).** First boot where the whole switch/PIE init chain is accepted: W4/W5/W6
  verified, W7 169 entries/845 words programmed (168 diag/1 write-only ack; strict count printed 0
  vs expected 91 - tier-count bug, no vendor-read field differed), "connectivity path armed",
  GEMAC registered, eth2 1Gbps/Full, br-lan forwarding. **Traffic still does not move**: host
  sniff sees only its own ARP; PIE TX descriptors consumed but no wire frame and no RX polls ->
  missing MAC<->switch forwarding (LSW port/MAC enable, EPS deque, IFC/L2/VLAN or PIE egress queue
  handle). **SMP definitive: consumed=no** (markers zero, pen 0x81195000 untouched, SCU NORMAL) ->
  CPU1 never consumes the pen on warm boot; next variable is cold power-on, then probe=0/clear_mask.
  Box on the armed image (recovery 9x); evidence uart-r3-armed.log.

- **Cold-boot SMP test (2026-11-20): same consumed=no.** Normal power-cycle boot of the armed image:
  markers stay zero, pen 0x81195000 untouched, SCU CPU0/1 NORMAL, CPU1 offline, late_initcall
  consumed=no. Only difference vs warm boot is SYSCTRL 0x10100c10 (0x02000000 cold vs 0x42000000
  warm, reset-source marker). So CPU1 never consumes the pen on either path; the SMP lane is now
  investigating loader parking vs early-boot resets vs pen semantics, and can use read-only stock
  /sbin/devmem measurements. Network: W7 accepted and the path arms, but traffic still does not
  move; QM lane is decoding the remaining MAC<->switch forwarding layer (port/MAC enable, EPS
  deque, IFC/L2/VLAN, table 38, egress queue handle) and the strict-count bug. Box runs the armed
  image (console-only, recovery 9x); evidence uart-coldboot.log.

- **Image 6cb3d908 built (2026-11-20): PFE W8 forwarding-engine init + SMP loader-window test.**
  Patches 001-037; switch gates arm/egress/qidmap/eps/qminit/pfe + PIE arm; SMP cmdline
  luofu_smp_reserve_low1m=1 (reserve the 0x80500000 window before first allocation - the leading
  hypothesis is the loader parked CPU1 in RAM our kernel treats as free; vendor kernel starts at
  0x80600000 and reserves 0x80600000+16KiB, ours starts at 0x80500000). 036 also fixes the W7
  tier count (91 strict/77 diag/1 ack) and adds the PFE base init after W7 armed. Host-validated;
  NOT flashed. Next boot: W8 verified + CPU1 consumption test + ping/sniff (first forwarded frame).

- **W8 PFE base init verified; traffic still dead; reserve_low1m does not revive CPU1 (2026-11-20).**
  Image 6cb3d908 (001-037): W7 tier counters fixed (91 verified/77 diag/1 ack), W8 PFE base init
  programmed+verified (pe+0x400=2, pfe_glb+0x2c=0x34, pfe_glb+0x204=1, opp+0x110=0), connectivity
  path armed, GEMAC netdevs + 1G carrier + br-lan forwarding. Traffic still does not move (sniff
  only host ARP, zero RX polls, TX descriptors consumed) -> next layer is IFC default-classification
  table / per-port MAC config (hi_mac_hw_config full write set) / L2/VLAN/CFE. SMP
  luofu_smp_reserve_low1m=1 reserved the window but CPU1 still consumed=no; next variable is
  reserve_flashinfo or early_probe modes. Both lanes reopened; box runs the armed image (recovery
  10x); evidence uart-pfe-run.log.

- **Image a6b57361 built (2026-11-20): seven-gate chain incl. W9 MAC max-frame init + SMP early
  probe.** Patches 001-038; gates arm/egress/qidmap/eps/qminit/pfe + PIE + luofu_gmac.hwinit=1 (MAC
  reg 0x100 low14 = MTU+4 with snapshot/readback/restore; the MAC drops over-limit frames both
  ways and our front end never wrote it - prime remaining wire-direction suspect) + SMP
  luofu_smp_early_probe=1 ('E' marker from setup_arch, mode 1 pen only). Host-validated 001-038
  apply/prepare/compile RC=0; image 6,205,742 B sha256 a6b57361... check-container PASS; NOT
  flashed. Next boot: W9 verified -> GEMAC/eth2/br-lan -> ping/sniff (RX poll trace), and EARLY
  probe 'E'/marker for CPU1 pen consumption (or silence -> stock reads next).

- **W9 clean run: W9 verified on all GEMACs, boot stable, but the first traffic attempt reset the
  box to stock (2026-11-20).** Image 45d248ff (001-038, seven gates incl W9, 1 CPU): W7 counters,
  W8 PFE, W9 (0x100 = 0x334005e0 on all four GEMACs), GEMAC netdevs, eth2 1Gbps/Full, br-lan
  forwarding all good. Sending host traffic produced no frames and then a reset/fallback to stock;
  the W9 2-CPU image also reset around its traffic test, while the W8-only image survived the same
  test. So W9/TX is the likely hang trigger (MAC max-frame write arming a TX path that wedges, or
  missing MAC config/egress when a frame is queued). UART captures saved
  (build/evidence-bench-gates/2026-11-20-w9*.log, sha 20e66b11.../02f58c42...) with stock segments
  interleaved. QM/SMP lanes reopened; box is stock and reachable (no recovery needed).

- **W9 read-only diag + early_probe=2 run (2026-11-20).** Image 6cf5de37 (001-040, W9 read-only,
  gmac trace, oops=panic): boot stable, seven gates armed; W9 diag reads 0x334005ee (limit 1518) on
  every GEMAC; early_probe=2 leaves pen 0x81293440, markers 0, consumed=no -> CPU1 never consumes
  the pen even with pen+resume-clear. Traffic test: one xmit (ctrl reads 0x0, maxframe 1518,
  port_mode 0x10c0008), descriptor+doorbell written, then box hangs/falls back to stock with no
  Oops. So the TX wedge is in engine processing/DMA or MAC TX-enable config, not W9. Stock
  reference registers captured (SCU config 0x531 vs ours 0x511, GIC words, SYSCTRL c10=0x0A000000,
  CRG 0x38=0x00200000; evidence 2026-11-20-stock-reads.txt sha dc791481...). Box stock/reachable;
  QM lane pursuing MAC ctrl + no-doorbell diagnostics, SMP lane has the stock reads.

- **Heartbeat liveness probe added; "idle hang"/several "hung box" conclusions were false alarms
  (2026-11-20).** A userspace heartbeat (HB <uptime> to kmsg every ~10 s) now runs in the target
  base-files. Image 5bd06925 (six gates + PFE, W9 inert, heartbeat) ran stable from HB 68 to
  HB 338 (5.6 min) through a traffic test with zero Oops/panic - the box was alive, and silent
  images without a data path had looked "hung". Only the runs with an actual Oops were real
  crashes. Traffic is still dead (host sniff sees only its own ARP; ping fails). Next: macconf
  vendor-MAC-sequence test, corrected W9 single-port write, then IFC table decode; every future
  test has the heartbeat detector.

- **macconf vendor MAC link sequence executed cleanly; box stable; traffic still dead (2026-11-20).**
  Image f58c516e (six gates + PFE, W9 inert, heartbeat, macconf=1): link-up replays the vendor
  sequence (0x14=0x6 speed code, 0x18=0x0, 0x1c 0->1, 0x40=0x10c0008 unchanged; ctrl 0x0 reads 0
  and is not the control word). Heartbeats HB 37..107 through traffic, no Oops; still no frames/RX.
  Next: IFC default-classification table decode (needs vendor table-manager ID sequence), then
  L2/VLAN/CFE; W9 corrected write still untested with heartbeat. Evidence 2026-11-20-macconf.log.

- **W10 IFC classifier programmed and verified on silicon; full W3-W10 chain armed; box stable via
  heartbeat; traffic still dead (2026-11-20).** Image 24794d64: W10 logged 8 entries (command
  engine acknowledged, tab128 readback exact); connectivity-armed line now lists R1/R3/R5, qid
  maps, EPS, EQM, PFE and IFC; GEMAC netdevs/eth2 1Gbps/br-lan forwarding; heartbeat HB 48..103
  through traffic, no Oops. But still no frames/RX: host sniff sees only its own ARP. (The first
  W10 attempt used wrong token luofu_lsw.ifc - patch 044 fixes the spellings to luofu_switch.*.)
  Remaining: L2/VLAN/CFE-rootif contract, PIE per-port queue handle/egress mapping, LSW port/MAC
  enable; QM lane reopened for patch 045. Box stable, running W10 image (heartbeat, no network).

- **W11 stock-vs-ours LSW diff produced the missing state list (2026-11-20).** Our post-W3-W10 dump
  (248 lines/61 windows) was compared against the same stock addresses read with devmem: 35
  differences. Key: IFC tab128 word0 entries 1-7 differ - stock 0x0/0x100800/0x1d01 vs our
  0x100800/0x1d00 (our W10 classifier values are wrong at runtime, the likely reason frames are
  not classified); 16 EPS words at eps+0xb20..0xb3c and eps+0xba0..0xbbc that W6 never wrote
  (0xa0/0x810a0/0x820a0/0x830a0, 0xb0/0x810b0/..., 0x8004ffff/0x8105ffff/...); dp+0x1c ours
  0x10000 vs stock 0x18000; eqm 0x48/0x4c/0x50..0x70 are indirect/data mirrors. Patch 046 will
  correct W10 tab128 + add the missing EPS writes, then traffic-test. Evidence: lsw-dump-ours.txt
  b80d8f2a, stock-lsw.txt 859c3346, lsw-diff.txt ea815b0c.

- **W12 verified: corrected W10 classifier + stock EPS/DP words; full W3-W12 armed; heartbeat
  stable; traffic still dead (2026-11-20).** Image 0a6849ed: in-run W11 dump shows tab128 now
  exactly as stock (0x00100800 at +0x50020, 0x1d01 at +0x50030..70); W12 programmed/verified 16
  EPS words + dp+0x1c=0x18000; connectivity-armed covers all stages through W12; GEMAC/eth2/
  br-lan up; HB 35..110 through traffic, no Oops. Still no frames or RX traces. The dumped-window
  differences are exhausted; remaining candidates are outside them (PIE/MAC RX-enable state - no
  RX interrupt has ever fired - or L2/VLAN runtime tables not in the W11 dump). QM lane reopened.

- **W13 dump found the RX smoking gun: pie 0x3404 ours 0x0 vs stock 0x1b04 (2026-11-20).** Image
  a24ba64e (001-047, heartbeat, W3-W12 chain + read-only PIE/GMAC dumps): the whole PIE state matches
  the stored stock inventory (0x1000 0x000a01c8, 0x2200 0x0045e000, 0x3200 0x00002001, 0x3700
  0xffff, per-channel 0x0180/0x0200/0x0380=1, RX IRQ status 0) EXCEPT pie 0x3404 = 0x0 vs stock
  0x00001b04 - the rx_init_chan per-channel RX-config word our driver never writes; this explains
  why no PIE RX interrupt has ever fired. gmac.dump printed nothing (needs fix) and the GEMAC window
  stock comparison is still pending. Next: patch 048 W13 gated write of the 0x3400 RX-config block
  (stock values; 0x3400/0x340c still to be measured) + traffic test. Box stable running the dump
  image with heartbeat (HB 82+); recovery needed for the next install.

- **W13 RXCFG written+verified (pie+0x3404 0->0x1b04); RX still never fires (2026-11-20).** Image
  28034919: W13_RXCFG programmed/verified the stock value, PIE armed, gmac.dump fix works, full
  W3-W13 chain armed, GEMAC/eth2/br-lan up, heartbeat HB 38..113 through traffic with no Oops.
  But no PIE RX polls and no frames: the 0x3404 value alone does not open RX. Every state we have
  compared now matches stock (PIE except no-writer 0x3400/0x340c, LSW W3-W12 incl corrected
  classifier, MAC link words, W13). Remaining: LSW flow/port state and CFE/rootif runtime tables
  outside the dump windows, plus the pending GEMAC-window stock comparison (ours captured).
  Evidence 2026-11-20-w13.log + gmac-dump-ours.txt; lane reopened.

- **W14 page scan found the missing runtime table pages (2026-11-20).** Image 603fcded (full
  W3-W13 + switch/pie scan + heartbeat) vs a stock devmem page scan: stock has non-zero 4 KiB pages
  at pe+0x1000/0x41000, eqm+0x2000/0x6000/0x42000/0x46000, eps+0x6000, ifc+0x1000 (two windows)
  and ifc+0x40000, opp+0x1000 (x2), mcc+0x1000/0x6000 that our armed image leaves zero; fam+0x1000
  and fam+0x41000 values differ (stock 0x2f9/0x2fa vs ours 0x11). Values like 0x1b6/0x1d1/0x1f1/
  0x3958/0x1110 are [U] (table bases vs counters) and must be classified against the vendor modules
  before replay. These are the CFE-installed runtime tables absent because the vendor modules cannot
  load on 6.18. Next: patch 050 W15 replay/instrumentation for the classified pages. Evidence
  stock-pages/our-pages (SHA256SUMS-pages); box stable on the scan image with heartbeat.

- **GEMAC stock-vs-ours diff: 4 un-decoded MAC config words differ + max-frame 1536 vs our 1518
  (2026-11-20).** Comparing our gmac.dump (eth2/port 11) with a stock devmem read of 0x14480000
  (144 words): 0x1c ours 0 vs stock 1 (macconf was off this image); 0xa4 0x40000 vs 0x30000;
  0xac 0x5800002 vs 0x1c00002; 0xb0 0xc043006 vs 0x1608006; 0xb8 0x210021 vs 0x690069;
  0x100 0x334005ee (limit 1518) vs 0x33400600 (1536). The four config words are MAC data-path
  settings our front end never writes - prime candidates for the dead wire direction. QM lane
  reopened for patch 051 (gated W16 MAC config write). Our gmac dump covered 0x0..0x2fc vs stock
  0x0..0x23c; remaining stock words can be read. Evidence gmac-dump-ours.txt + stock gemac raw.

- **RX path functionally alive after W16: PIE RX completions arrive (first ever), but decoder drops
  them (status 0x25, port 0) and host frames are still not forwarded to the CPU (2026-11-20).**
  Image 437a0766 (001-052, full W3-W16 + rxtrace): W16 verified (0x1c=1, gmac+0x100=0x33400600),
  heartbeat stable; after traffic the PIE RX ch0 polled and completed 60-byte frames every ~1 s
  with desc 6000003c 824600c2 0100b125 00000380 00000000, ret=-EIO because status=0x25 nonzero and
  port=0 has no netdev. These look like switch control/management frames (CPU port 0), not the host
  ARPs; host ping still fails. So RX works for CPU-generated frames; the remaining gap is
  forwarding host ingress frames to the CPU - L2/VLAN/port state (CFE runtime tables) or completion
  status/port semantics. QM lane reopened to decode and plan the next stage. Evidence
  2026-11-20-rxtrace.log.

- **FIRST REAL TRAFFIC (2026-11-20): the box accepted a punted ARP exception on eth2 and sent an ARP
  reply on the wire.** Image e924f8a6 (001-053, full W3-W16 + rxdiag/accepterr + heartbeat): one
  RX exception completion (len=60 status=37 port=11) was accepted and delivered; the host sniff
  saw the box's ARP reply (d4:0d:ab:xx:xx:xx -> 00:e0:4c:63:17:58, len 60). So the full
  wire->PIE RX->CPU->kernel->PIE TX->wire loop works for punted frames. The host's follow-up
  unicast ICMP (98 B, seen on the wire) produced zero further RX completions and ping still fails:
  normal unicast frames are not punted/forwarded to the CPU - the missing CFE L2/VLAN/CPU-port
  forwarding state. Heartbeat stable. Next: QM lane to decode hi_kcara/hi_swa L2/VLAN/CPU-port init
  for a gated W17 stage or a copy-to-CPU experiment. Evidence 2026-11-20-first-traffic.log.

- **PARTIAL SUCCESS: first ICMP echo replies (4/18) during W17 mirror sweep; sweep covered only
  dst 4-8, 40-43 missing (2026-11-20).** Image e9de3f80 (001-054, full W3-W16 + rxdiag/accepterr
  + mirror/sweep + heartbeat): mirror dst 4,5,6,7,8 at 2 s intervals then "sweep complete" (40..43
  not tried - bug); host ping got seq4 reply 1024 ms and seq5-7 at 0.15 ms (4/18, 77.8% loss) and
  the sniff shows the box (MAC 96:18:f3:8b:d8:71) sending ARP + ICMP echo replies during the sweep.
  No RXDIAG/RXERR lines this run (normal RX path delivered; instrumentation gap). Heartbeat stable,
  no Oops. So the mirror/copy path can make traffic work; next: fix sweep (40-43) + correlate dst
  with replies, then make the CPU-port mirror/config stable. Evidence mirror-sweep.log,
  ping-mirror.txt, sniff-mirror.txt.

- **Static CPU-copy dst 8 alone fails (50/50 ping loss) though ARP is answered; mirror was written
  before eth2 link-up and is likely reset (2026-11-20).** Image 851b3721 (001-055, W18 static
  cpu_mirror=1 dst=8 + rxdiag/accepterr/rxstroke): W18 line at 3.2 s, eth2 link 7.7/35.0 s, br-lan
  35.2 s. 60 s ping: 50 sent 0 received; sniff shows box ARP reply + host ICMP frames; RXSTROKE
  shows only one ch0 completion (the ARP), no ICMP deliveries. Heartbeat stable. The earlier sweep
  run got 4/18 replies because its writes landed after link-up; next: re-apply the mirror after
  link-up (or dwell 20 s per destination while pinging). Evidence cpumirror-static.log,
  ping-cpumirror.txt, sniff-cpumirror.txt.

- **W19 post-link mirror verified mechanically but dst 8 is not the CPU port (2026-11-20).** Image
  4e7cab94 (001-056, static cpu_mirror dst=8 + post-link reapply every 2 s + rxdiag/accepterr/
  rxstroke): W19 reapply lines show pre==post stable (d8=0x800 dc=0x6800000 c0=0x40); ping 0/50
  and 0/28 on retry after userspace up; box answers ARP but RXDIAG shows only len=60 status=37
  ARP exceptions - the host's 98-byte ICMP frames never reach the CPU. Heartbeat stable. So dst 8
  is wrong; the W17 burst caught the right destination briefly. Next: W19 dwell sweep 20 s per
  destination 0..15 with the host pinging, one boot identifies the true CPU port. Evidence
  w19-postlink.log/ping-w19b/sniff-w19b.

- **DWELL SWEEP FINDS THE CPU PORT: mirror dst 4; host ICMP then reaches the PIE RX ring as
  normal completions (status=0, port=0) but our driver drops port 0 (2026-11-20).** Image 4a38b497
  (001-056 + W19 dwell 20 s/dst 0..15 + rxdiag/accepterr/rxstroke): dwell steps logged for all
  destinations; 7 len=60 status=37 ARP exceptions (port 11) and 13 len=98 status=0 err=0 port=0
  completions whose timestamps are ALL inside the dst=4 window (69.1-87.5 s); later steps show no
  len=98. Ping: 220 sent, 0 received - because normal-path port=0 has no netdev so the CPU copies
  are dropped. Heartbeat stable through the 6-minute run. Last missing piece is our delivery
  mapping, not the switch: patch 057/W20 = static mirror dst=4 + deliver port-0 CPU copies to the
  mirror source netdev (eth2/11), then sustained ping should work. Evidence dwell-cpuport4.log,
  ping-dwell.txt.

- **WORKING DATA PATH + SSH (2026-11-20): our OpenWrt 6.18 image passes ping at 0% loss and SSH,
  with a persistent UBIFS overlay.** Image 39424b94 (001-057): static CPU-copy mirror dst=4
  (post-link reapply + re-latch) plus port-0 CPU-copy delivery to eth2. Host ping -c50: 50/50
  received, 0% loss; second run 25/25, avg 0.68 ms; sniff shows bidirectional ICMP. SSH:
  OpenWrt 6.18.60 SMP, br-lan 192.168.1.1/24 UP, 112 MB RAM; /dev/ubi0_1 on /overlay ubifs rw
  (14 MB) - persistent overlay works. /proc/cpuinfo: 1 CPU online (SMP bring-up still open).
  This is the first fully working LAN on our own kernel/rootfs; the working path is the attended
  CPU-copy workaround (mirror dst 4 + port-0 delivery), native CFE L2/VLAN forwarding remains the
  clean long-term fix. Evidence w20-working.log, ping-w20.txt, sniff-w20.txt, w20-ssh.txt.

- **Canonical 001-058 image verified working (2026-11-20).** Image af777742 (patches 001-058,
  canonical attended cmdline: full W3-W20 chain incl. cpu_mirror dst=4 + cpucopy_deliver port 11,
  heartbeat): ping 30/30 received 0% loss, SSH to OpenWrt 6.18.60 SMP, br-lan 192.168.1.1/24,
  /dev/ubi0_1 on /overlay ubifs rw; W19 link-up reapply logged; heartbeat stable. (dmesg Oops
  count 1 is the benign "panic=0" string in the kernel cmdline, not a crash.)
- **KNOWN LIMITATION: reboot from our image falls back to the vendor slot A (2026-11-20).**
  Reboot from working image 39424b94 brought the box back on the vendor 5.10 stack (stock reachable
  at 192.168.10.1), i.e. our userspace does not maintain the bootloader selector/env the vendor
  userspace writes; loader failover picked A. Overlay persistence across reboot is therefore
  untestable until boot-selector handover is implemented in our userspace (follow-up task). The
  image itself is fine and reinstall from stock needs no recovery. Evidence reboot-fallback.log.

- **Live-MMIO round 2: native-forwarding closed (mirror stays), CPU1 late-trigger tried, all
  consumed=no (2026-11-20).** Acceleration image 9da53b52 = patches 001-059 + DEVMEM +
  HOTPLUG_CPU + static devmem + boot-pair recorder; SSH live register access, reboot/overlay
  persistence verified. Phase A stock-vs-ours (4309 words) found only the NAPT block + known EQM
  mirrors; NAPT is persistent config pointing at the vendor DDR carveout 0x80400000 that does not
  exist on our image -> do not write 0x130-0x13c; safe non-DDR words were proven harmless and
  restored. Native host forwarding is CFE-software/DDR-carveout state, not MMIO-replayable: the
  CPU-copy mirror + port-0 delivery remains the bench solution. SMP: patch 059 adds a repeatable
  late-time add_cpu(1) sysfs trigger (cpu1 sysfs online is gated by missing .cpu_die); all live
  variants (late add_cpu, IPI storm targeted/broadcast, CRG resume clear, raw pen/IPI, SCU bit5)
  leave consumed=no and 1 CPU -> CPU1 is not polling the pen; next is loader-side decode per lane.
  Automated installer hung once in stock-wait (experimental); manual path used.

- **Stock SMP reference captured; CRG deltas = PCIe (no CPU1 effect); SCU CONFIG bit5 = CPU1-ran
  monitor; next is pre-decompressor handoff probe (2026-11-20).** Stock (2 CPUs) reads saved as
  2026-11-20-stock-smp-dump.txt: SCU 0x3/0x531/0x03030000 vs ours 0x3/0x511/0x03030000; CRG
  +0x20/+0x28 and +0x34 differences decoded as PCIe clock gates/resets (vendor WiFi), not CPU1.
  Live no-op control applying those exact stock values + GICD ISENABLER1 |= 0x5 then add_cpu(1)
  left consumed=no (restored, box healthy). ITARGETSR0 difference is banked-view (stock read ran on
  CPU1), not routing. All release-path variants (late add_cpu, IPI storms, CRG resume clear, raw
  pen) leave consumed=no -> CPU1 never polls the pen on our zImage boot path; patch 060 requested:
  marker stubs before/after decompression (compressed head.S entry + kernel stext) read at
  early_param, plus parallel uncompressed-Image experiment. Next stock boot (for install) will also
  capture DT/interrupts/iomem/flashinfo/low-mem/loader-signature reads per lane.

- **SMP HANDOFF BREAKTHROUGH: CPU1 consumed the kernel-stext stub (B=0x66cc66cc) but not the
  decompressor-entry stub (A=0) (2026-11-20).** Image 202832a2 with patch 060 printed
  'handoff A=00000000 B=66cc66cc pen=80600080 scu_cfg=00000511' and 'verdict decompressor-entry=no
  kernel-stext=CONSUMED'. So CPU1 is alive and responsive during the decompressor window and
  executes our head.S stub; our normal release path simply misses it. Next: patch 061 re-polling
  trampoline at stext (loop on pen) so platsmp/__cpu_up can later hand CPU1 to the real
  secondary_startup with secondary_data set - likely the SMP unlock. Also captured stock DT/handoff
  facts: cpus enable-method 'hisilicon,hsan_smp'; sysctrl smp-offset 0xc00; CRG core-info
  0x16,0x18,0x17,0x19 / resume-offset 0x38; reserved-memory flashinfo reg 0x80600000+0x4000
  atag-offset 0x1000; kernel slot 0x00840000=8,650,752 bytes (uncompressed Image ~12MiB will not
  fit); ITARGETSR8=0x01010101; risky loader reads 0/0xE2066007. Evidence handoff-probe.log,
  stock-reads-{1,2}.txt.

- **Sentinel probe 061: CPU1 never entered either stub -> definitively not polling the pen; loader-side
  root cause (2026-11-20).** Image 83a7ad08 (001-061, handoff_probe=1 trampoline=1): sentinels stayed
  0x600d1a88 at early_param/prep/post-release/late, jump=no, SCU bit5 clear; our flashinfo window shows
  the probe A stub at 0x80600040 and the 17-word trampoline at 0x80600080 installed correctly, while
  stock has loader data + the 66CC66CC pattern. The earlier 060 "B consumed" reading was that pattern,
  now corrected. CPU1 does not execute any kernel-side stub, so the release path cannot fix SMP from
  the kernel side; root cause is loader-side (U-Boot/hboot CPU1 start trigger and its inputs). Next:
  locate U-Boot runtime base (0x80040000 reads 0, it relocates), decode the secondary-core start
  condition, compare flashinfo windows (done), and decode image-type/header/boot-flag inputs.

- **SMP SOLVED: 2 CPUs online and persistent (2026-11-20).** Root cause: the stock U-Boot bootfip
  handoff staging was aborted because our DTB lacked the vendor base DTB's aliases/console and
  reserved-memory/flashinfo node; CPU1 was therefore never set up to poll the pen, and no kernel-side
  release variant could work (sentinel probe 061 proved CPU1 never entered the stubs even though
  U-Boot's in-place poll loop at 0x80040000 is intact). Adding aliases/console and the
  reserved-memory/flashinfo@80600000 node (reg 0x80600000+0x4000, atag-offset 0x1000) to the DTS
  fixed it: U-Boot now prints the stock handoff lines (alias console, serialnr, atag_addr), the
  kernel reports SCU bit5 set, smp: Brought up 1 node, 2 CPUs, CPU1 mpidr 80000001, 2 processors in
  /proc/cpuinfo, CPU0/CPU1 in /proc/interrupts. Reboot persists (pair recorder, 2 CPUs again, ping
  0% loss). Image d61c09e6 is the first 2-CPU image; the canonical post-fix image is being built
  next. Evidence smp-2cpu.log, smp-reboot.log.

- **2-CPU image hung silently after ~23 min; stability debugging next (2026-11-20).** Post-DT-fix
  image d61c09e6 ran ~1395 s with 2 CPUs, 0% loss ping/SSH, then went completely silent (last UART:
  link up 1379.9 s, HB 1394; no Oops/panic output; both IPs down). With oops=panic panic=0 the
  no-output signature points at a hard SMP deadlock (likely our driver concurrency: the W19 mirror
  2 s re-latch workqueue and/or switch/PIE paths racing with CPU1). Physical recovery needed. A
  clean canonical post-fix image was built: 974e6ca6 (DT handoff fix + canonical cmdline + DEVMEM/
  devmem/recorder; no probe tokens). Stability plan: reinstall, soak maxcpus=1 vs 2, then bisect the
  2-CPU hang via existing driver gates; fix locking and re-verify. Evidence smp-hang.log.

- **RETRACTION + 2-CPU stability: the "hang" was a host bench-link outage, not a kernel hang
  (2026-11-21).** Overnight the USB-Ethernet adapter lost carrier/IPs (both pings failed, UART
  capture had ended), which looked like a dead box; after power-cycle it booted normally with
  heartbeat running, and tools/bench-link.sh --apply restored the host link. No Oops/panic/BUG/
  WARNING in the log (only the literal panic=0 cmdline). Canonical image 974e6ca6 installed from
  stock and verified: 2 CPUs (online 0-1, Brought up 2 CPUs, 4000.97 BogoMIPS, CPU1 mpidr
  80000001), br-lan 192.168.1.1/24, ping 20/20 0% loss, SSH, /overlay ubifs rw, clean boot log.
  15-minute soak running. Lesson: check bench-link.sh/box-side vs host-side before declaring a hang.
  maxcpus=1/lockdep images retained as diagnostics only.

- **FINAL SMP VERIFIED: canonical image 974e6ca6 stable with 2 CPUs, network, SSH, rw overlay;
  15-min soak 0 failures, reboot persistent (2026-11-21).** Root cause (closed): U-Boot bootfip
  handoff staging is gated by the DTB's aliases/console and reserved-memory/flashinfo nodes; adding
  them (DTS-only) makes U-Boot complete staging, SCU bit5 sets, CPU1 comes online (mpidr 80000001,
  Brought up 2 CPUs, 4000.97 BogoMIPS). Canonical image verified: /proc/cpuinfo 2, online 0-1, br-lan
  up, ping 20/20 0% loss, SSH, ubifs rw, clean dmesg; 15-min soak 0 failures; reboot returns with 2
  CPUs and pair b recorded. The earlier "2-CPU hang" is retracted (host bench-link carrier/IP loss
  overnight; UART proved the box alive). 060/061 probes are bench diagnostics only; the release SMP
  fix is the DTS change. Evidence 2026-11-21-soak-2cpu.log, -final-reboot-2cpu.log.

- **6.18 release line consolidated + independently validated (2026-11-21).** Submodule commit adds
  upstream/series-6.18/05-release-line.md, release-line/manifest.tsv (62 patches: 51 include,
  11 bench diagnostics excluded, sha256 checked) and opensource/upstream/series-6.18/tools/check-release-line.sh. The loader hand-off
  DTS contract is recorded as THE SMP fix; canonical 2-CPU baseline is image 974e6ca6. Independent
  validator run: patch(1) 51/51 RC=0, 0 rejects; DTS cpp+dtc RC=0, DTB 12296 B sha256 50daf3d0...,
  console/flashinfo/enable-method contract present. 0018 regenerated to state the DTS dependency;
  RELEASE-NOTES + TARGET-DESIGN/ROADMAP/SKELETON docs updated; curated repos untouched. Remaining:
  052/053 pair regeneration, duplicate 042 renumber, upstream DTS series with the two nodes,
  install path on a device, Wi-Fi, native CFE forwarding, upstream review.

- **Release-line cleanup complete and independently validated (2026-11-21).** Submodule c7ffeeb:
  053 regenerated as the post-052 diff (final luofu-pie.c byte-identical; 0 fuzz, strict git apply
  clean); duplicate 042 resolved (042-net stays, 042-arm -> 062; 059/060/061 -> 063/064/065);
  L0 = 62 files 001-058 + 062-065. New DTS-0001 companion
  (dts-series/0001-arm-dts-hisilicon-luofu-r116-loader-handoff.patch sha256 73d93769...) carries
  the board DTS with the measured loader hand-off nodes, byte-identical to the target DTS, and is
  documented/generated/validated (06-dts-series-dependency.md; 0018 names the dependency). Lead
  validator run: 51/51 patch(1), 3 offsets, 0 fuzz, 0 rejects, strict git-apply clean, DTB 12296 B
  sha256 50daf3d0..., DTS-0001 contract checked. Caveat: DTS-0001 is a draft TODO-heavy board DTS,
  only the loader hand-off nodes are final - ships with 0018 after bindings cleanup. Next: curated
  publish sync; install path on device; Wi-Fi; native CFE forwarding; upstream review.

The published half is **NOT READY** for publication (`opensource/docs/PUBLISH-READINESS.md`:
vendor `.o` files remain in git history; history purge pending). Do not present it as
submission-ready.

## 3b. Wi-Fi bring-up state (2026-11-23, post-swarm)

**Proven on hardware:** PCIe RC link + endpoint iATU six-viewport map; contiguous 928,920 B
firmware upload (diffs=0); CPU release 0x5a5a; D2H announce 0xcece; ETE SR/DR rings armed.
On a true cold boot the firmware boot chain runs: pcie_msg_init (g CA 0x172130 = BAR0 0x82A130
= 0x0010C0F4, object sanity 0x40039014), destination registry CA 0x171B6C (BAR0 0x829B6C) is
populated (core-0 record BAR0 0x829FB4 = 0,0x00103FB8,0x00171B70,0x00171E1C,0x00171F54,
0x00171FA8,0,0), boot-task prelude runs (slot CA 0x17D42C = 0xC19D1, state 0x118B60 = 1),
firmware entry A (0x46970) and entry B (0xC742C) both ran (live product reads). The mask at
BAR0 0x6F8008 is an exception-seen bitmap (1<<r1: abort/svc/prefetch/undef) - we have seen svc
and data-abort handlers run (mask 0x0A).

**Current blocker (firmware-internal):** the firmware takes a data abort in its per-core HCC/DR
descriptor-record bring-up path (stage S10 in wifi-rom-flow REPORT; callers 0x651xx never
observed; abort site 0x87D64 descriptor writer). Host-side levers are exhausted and closed:
ACP gate correct (0x10100174 = 0x06210321), no vendor SoC CRG enable for the chip IO block,
the image PHY table at CPU 0x1059C0 is fully applied, PHY/table writes from the host stick but
are not the fault, boot-task re-entry is impossible by construction (one-shot dispatcher slot
overwritten with BUG stub), and the H2D mailbox dispatch is not alive in our reachable state.

**Swarm corrections to prior beliefs (2026-11-23):** the loaded vendor D2H handler table is
{1,2,3,4,5,6,7}, so bench bitmap 0x4 is an EXCP_PANIC announce, NOT "DEVICE READY" (corrects
wifi-hcc-re); the vendor never writes 0xcece (all 60+ vendor modules scanned) - the host-side
counterpart to the firmware vector handler is an event-driven ack (ack/drain/re-arm on observed
out[1] bit2, then 0xcece); real ready = HCC group-4 id1 (<=2.0 s) then id2 (<=20 s). Transport
bug fixed: pciet_msg_wait_for_clr now polls out[0] (CA 0x40039010) per the vendor, publishes the
pending mask in out[0], kicks out[2] bit0, and never writes out[5].

**Next bench action (needs a fresh power-cycle):** corrected H2D Session A - module + ringinit
(the base module's equivalent of B3 P0) + prepare/upload/verify + h2d_arm + release + event-
driven ack gate service + boot check (mask 0x08 / valid g / state 1) THEN inject the safe
probes (HCC group 0 / id 0 and mailbox id 1) with out[0]/out[2]/out[5] readbacks. H2D id 5 is
hard-refused everywhere (firmware BUG() trap). Tooling: opensource/docs/incoming/wifi-h2d-inject/.

## 3c. GP1: endpoint reset pulse (2026-11-24, HARDWARE-VALIDATED)

The missing host action was identified and implemented: our RC driver (luofu-pcie, patch 013 +
new 013a) now performs the vendor's endpoint reset pulse at RC0 probe, before the RC clock is
enabled: SoC GPIO0 pins 20/21/28 are driven LOW (assert) 20 ms then HIGH (release) 100 ms (RMW
on 0x10106000 DATA/+0x04 DDR; the DTS hog keeps the released level). With this pulse the chip's
mask-ROM runs S0/S1 and the ROM<->image handshake completes with the exact vendor values:
CA 0x1BF000 page = 0x86807FEF / 2 / 0xABCD, engine global 0x4003A000 = 0x10A, door CA 0x4003A7C0
becomes nonzero. Verified on every boot (dmesg "endpoint reset pulse", both links train LTSSM
0x11). The firmware still takes svc/abort (mask 0x0A) and the ETE engine stays idle
(status 0x4003A874 = 0, send words 0, DR fills 0x10), so GP1 was necessary but not sufficient;
the next difference vs the vendor boot is the host-side HCC service stack. The GP1 kernel is
installed on pair B (kernelb; rootfsb untouched, stock pair A untouched); recovery door was
armed during the flash.

## 3h. Clean driver baseline (2026-11-24)

The clean-room driver (opensource/docs/incoming/wifi-driver-clean) is now the bench baseline:
golden boot (handshake 0x86807FEF/7/2/0xABCD, state 1, mask 0), latched boot gate, direct
group-A D2H reader primary, ready pair decoded (id1+id2 payload 0x01060850), core phase
READY_TXQ_SYNC, and the F4 region-3 translation fix verified on hardware (the firmware's
deferred-notify flush retires: g+0xB4/+0xB8 = 0; they had been stuck at 0x40 before). One H2D
liveness announce posts correctly but the firmware mailbox consumer still does not ack
(event 0x4C is not raised) - the PD3 firmware patch (init-guarded boot-task poll loop in a
verified-dead cave) is the open target. The user-space interface scope (nl80211/cfg80211,
~39-op full-MAC) and the first post-ready message builder (g0 id1 TXQ config sync) are ready.

## 3i. FULL DUPLEX HCC PROTOCOL (2026-11-24)

The last firmware-internal blocker is solved. The PD3 firmware patch (stub relocated to the
image-header exception-record area CPU 0x4000C, entered from the boot-task epilogue, guarded by
an out[0] poll) lets the firmware's own H2D dispatcher run without breaking the golden boot. On
the clean driver the full duplex protocol now works end to end: golden boot (0x86807FEF/7/2/0xABCD,
state 1, mask 0), device->host ready handshake (g4 id1 + g4 id2 payload 0x01060850), host->device
SR frame posted and CONSUMED by the firmware (out[0] 0x8->0 in 0 polls, h2d_complete, h2d
done=1), core phase READY_TXQ_SYNC. The next protocol step is the vendor's first post-ready H2D
message (group-0 id-1 TXQ config sync; byte-exact builder exists) followed by the vendor startup
sequence toward a real Wi-Fi interface.

## 3j. FULL DUPLEX OPERATIONAL LOOP (2026-11-24/25)

The clean-room host now runs the vendor Wi-Fi protocol as a working duplex loop. Ordered lap on the
PD4-patched firmware: golden boot (0x86807FEF/7/2/0xABCD, state 1, mask 0) -> ready handshake ->
ONE context-create H2D (g0 id1 key 0x64, type 1) -> the firmware allocates the context
(ctx+0x190 = 0x01011448, ctx+0x434, table entry verified) -> ONE TXQ config sync H2D (g0 id1,
cmd 0xd8) -> both messages consumed in 0 polls, NO exceptions (mask stays 0, no staging frame),
and the firmware RESPONDS with new device->host frames (g1 id3 36 B, g1 id0x12 40 B) decoded by the
direct group-A reader. h2d ok=2 timeout=0, phase ACTIVE, page/state golden, safety clean. Next: the
remaining vendor startup sequence (calibration alg set_* -> g0 id2, then VAP/AP/scan flows) toward a
live link and the cfg80211 interface plan.

## 3k. FIRST REAL WiFi INTERFACE ON OUR IMAGE (2026-11-25)

The cfg80211 image (kernel slice 13e81214..., flashed to kernelb via stock, slot hash 1794a531...)
boots on the box with the clean-room driver. Loading cfg80211.ko + hi5622_wifi.ko and running the
corrected boot sequence (golden page 0x86807FEF/7/2/0xABCD, state 1, mask 0; ready pair id1+id2)
registers the wiphy through the ready-handshake gate: both endpoints get wiphys (2.4GHz 13
channels; 5GHz 19 LU-plan channels), and /sys/class/ieee80211/phy0 exists. With the stock iw
binary pushed to /tmp, 'iw phy' enumerates Wiphy phy0, and 'iw phy phy0 interface add wlan0 type
managed' creates a real netdev (ifindex 7, addr 02:00:68:69:35:01, type managed) that can be
deleted again - the M0 wiphy + M1 VAP lifecycle are HARDWARE-VALIDATED on our own image with the
vendor firmware running golden. Next: HCC user/vap add (g0 id7/8) and scan (g0 id0xC) payload
builders to make the VAP/scan real firmware operations, then the MAC data-plane bring-up.

## 3l. Automation matrix + first real firmware management message (2026-11-26)

The wifi-bench-tooling phase matrix runs the bring-up per phase with fail-closed gates:
**C2 (six-calibration boot) PASS 54/54 checks**, **D1 (cfg80211 VAP add/del via iw)
PASS 21/21**, **E1 (MAC data-plane setup + TXQ-table address sync) PASS 37/37**, **D2
(scan) BLOCKED-DRIVER as designed** (the fail-closed provider returns -EOPNOTSUPP until
the scan caps are wired). Evidence: build/evidence-bench-gates/wifi-bench-phase-matrix/.
The one-command `--phase all --reboot-between` orchestration still hangs in its
reboot-after wait (bounded-wait fix pending with the bench-tooling lane).

Real-VAP session (cfg80211 image + integrated vapscan provider module acd069e4): the
driver posted the **first REAL firmware management frame** - `g0 id7 user_add` 180 B in
SR0 slot 2, coalesced announce consumed in 0 polls - and the firmware VAP was committed
(`VAP 'wlan0' firmware user_add committed (g0 id7, user_id=0 vap_id=0)`). Gaps: the
`g0 id8` notify was refused while the announce was inflight (announce-clear wait / gap
needed), and scan needs provider caps `0x3` while the provider registers `0x1d`.

Also answered: the PD4 stub is **consume-only** (H1) - the static handler-table pointer
is present but the live handler table is empty, so the mailbox dispatcher handlers never
run; the working duplex and the firmware answers come through the non-mailbox
ETE/polled direct path. PD4 remains a research artifact.

## 3m. Wi-Fi close-out: live AP on a self-contained image (2026-11-27)

The Wi-Fi research line reached its documented ceiling. Hardware-validated, in order:

- **one-command bring-up matrix ALL PASS** - boot, C2 (six calibration, 54/54 checks), D1
  (cfg80211 VAP add/del, 21/21), D2 (scan with real firmware results), E1 (MAC data-plane
  setup + TXQ address sync, 37/37); re-run ALL PASS on the flashed image (local evidence
  build/wifi-bench-phase-matrix/20261124T114034Z/).
- **real firmware scan results decoded into cfg80211 BSS** - mode-1 VAP base -> vap_add/
  vap_start (g0 id1 48/40 B) + scan_req (g0 id0xC 520 B) consumed in 0 polls; g1 id17
  channel results + g1 id15 beacon frames; first full BSS decode 12 entries.
- **first live Wi-Fi AP on our clean-room stack** - hostapd wlan0: AP-ENABLED, SSID
  cudy-ap-test; the four AP-start frames vap_add 48 B -> vap_start 40 B -> ap_ssid 64 B ->
  ap_cfg 184 B consumed in 0 polls; VAP pointer ctx0+0x190 = 0x01010F18; page 0x86807FEF
  golden, mask 0; AP persists for minutes with new g1 id0x23 (24 B) firmware events.
- **first MAC data-plane frame published to the TX ring** - POST-ONLY (completion needs the
  vendor MAC consumer; the host publish path is proven).
- **ABI image flashed + AP re-run on it** - container df6a78c3 (kernel slice 13e81214 /
  slot 1794a531 + rootfs UBI 62344e80); apk query kernel = 6.18.60~6f995278 (kmod ABI
  closed); native modprobe cfg80211 + hi5622_wifi from /lib/modules/6.18.60.
- **self-contained final image FLASHED AND VALIDATED** - container ae5e28bf (kernel slice
  13e81214 unchanged + rootfs UBI ff9f3e1c, 83 packages: iw 6.17, hostapd-mini v2.12,
  wifi-scripts ucode, wireless-regdb, cfg80211.ko + combined dp-air+AP-start v7 driver
  231,132 B sha 51608fd5). Post-flash validation with **ZERO /tmp deployment**: insmod the
  rootfs driver with fw_path=hi_wifi/FIRMWARE.PD4.bin -> golden boot -> C2 clean -> hostapd
  from /usr/sbin -> **AP-ENABLED, ssid cudy-ap-test, 4 hostapd processes**; all four AP-start
  frames consumed 0 polls; page golden, mask 0.
- **honest ceiling**: the Wi-Fi path needs the PD4-patched research firmware (vendor mailbox
  dispatch not host-programmable; the patch is consume-only and never ships); no upstreamable
  Wi-Fi driver; vendor GPL request unanswered; the AP is host-side AP-ENABLED - no on-air
  beacon/association/WPA2 proof (needs an external client); MAC TX frame POST-ONLY.
  Publication deliverables: RE report v4 (2421 lines, T1-T31, EV-001..281, verify 172/172),
  upstream-final (75c8ed4, v2 = 30 + DTS-0001 specified), closeout (77f0157, lane index,
  evidence refresh, host suite 48 PASS/4 FAIL explained).

## 3n. Current state (2026-11-28): the Wi-Fi 6 research stack - 2.4 GHz + 802.11ax live, the 5 GHz RF programmed, two gates left

**Hardware-proven on our 6.18 image (pair B), in order of establishment:**

- **2.4 GHz AP on air.** AP-ENABLED, beaconing, clients hear it (-32 dBm with the antennas);
  the AP persists across a session and survives a host-side stop/start in one boot (E2).
- **802.11ax (Wi-Fi 6) live on air** (2026-11-27 04:00, re-verified 09:00): the HE AP
  `cudy-ap-test-he` beacons with the **HE Capabilities IE** (HE MAC 0x00011a081044 / HE PHY
  0x00200e926f09ef08110c00) and the **HE Operation IE** (params 0x003FF4, **BSS Color 25**);
  hostapd rebuilt with `CONFIG_DRIVER_11AX_SUPPORT`. AX-1 DONE.
- **5 GHz chain: 13 links proven.** the wiphy/regdomain (country US, 5 GHz IR); the vendor
  message order; the channel worker; the sync wait; the VAP object; the per-band gates; the
  vap_start band fix; the 0xF7 descriptor table (pool "US"+02, rec1 valid bit armed); the P/O/R
  RF chain; the 0x01F7 frame/field-B dispatch; **the RF programmed** (F2: mode 3 on the band-1
  context + the exact ch36-64 image: R+0x3A8 = 0x01800060, R+0x3AC = 0x03E6138A); and **the
  beacon state present** (per-link +0x6C4 = 16 / +0x6C6 = 1, the band-1 MAC block 0x6101, the
  TRX triple 0x4010E150/54/58 = 0x33/0xFF/0xFF). **No 5 GHz beacon on air yet.**
- **The last 5 GHz gap = the band-1 MAC start (CA 0x4AF0C).** fw-band1-start (2026-11-28 04:30)
  proved the stock arms it by **direct calls**, not through the NULL G+0x370 hook, and that the
  missing host message is **g0-id1 key 0x0242 "set_green_ap"** (worker CA 0x4C524; subcmd
  `body[0]` = 1 sync start / 2 forced start / 3 stop) posted with **field B = a fresh
  band-1-bound module context** (key 0x0064: `body[4]`=N, `body[0x12]`=1) and body
  `{01,00,01,00,00}`; our F-ladder never posts it. Caveat: the earlier R3 "band-1 start
  unarmed" read targeted a **mis-computed phys** (0x404C8220); the correct phys for CA
  0x4010C220 is **0x404C4220** - the R3b fire must re-probe it. Implementation lane:
  **band1-start-send (task-206)**.
- **The RX gate (the live-client blocker).** The stock H2D trace SUCCEEDED (2026-11-28 03:00):
  **586 vendor messages / 18 families / 210.1 s** (1,716 M-records; the top records: g0 id29
  x381, g2 id29 x328, g4 id0 x153 (438-B frames), g2 id0/key 0xD8 x136, **g4 id4 = the ASCII
  "HEARTBEAT" x83 (our driver has the heartbeat off)**, g2 id9 x60, g1 id37 x28, g12 id1 x21,
  g1 id3 x12, ...; the vendor sends 0xF7/0x01F7 x1 each - validating our implementations). The
  diff: **our driver 108 matched / 0 drift**; the unmatched families are the RX candidates. The
  MAC receives but writes **host frames=0** => no client associates with our AP. The v2 mmap
  sampler + the stock EP1 window are proven (`opensource/docs/incoming/wifi-rx-h2d-window/`;
  the access rules are BENCH-FACTS section 7); **fw-f1-capture (task-198)** decodes the missing
  pre-RX/delivery message from the captured families and the fire.
- **Decoded, fail-closed / parked behind the RX gate:** BA A-MPDU (skeleton `ba_enable=0`;
  B1/B2 fired inert/safe, end-to-end needs a peer); rate control (SET rate_mode auto = a 39-B
  g0 id2 key 0x0101 frame; the earlier fire used the wrong C2 type - **rc-impl (task-200)**
  retries with type 1 + the ctx190!=0 readback); the AX advanced machinery (ten config-event
  keys + the ALG text plane; TWT is the one host-testable path - **ax-twt-impl (task-199)**;
  BSS color is firmware-side); 5 GHz 160 MHz/DFS (**dfs-160, task-205**).
- **Images.** #1 = the **self-contained final image `ae5e28bf`** (flashed + validated
  2026-11-27, AP-ENABLED with ZERO /tmp deployment; this is the current pair-B image - per-fire
  modules are loaded by hand and the PD4 research firmware is pushed by hand, never packaged).
  #2 = `8ba1ad22` (host-verified 84/84, not flashed). **#3 = `4cd85b5d`, 7,843,840 B**
  (host-verified 129/129, selftest 102/102, three byte-identical bakes; kernel slice
  UNCHANGED; rootfs-only install; **not flashed** - the next image deliverable; flash prep:
  **image-flash-prep, task-201**).
- **Bench state:** pair B = our image (page golden when healthy; a power cycle is needed after
  an exception), pair A = stock 2.5.24; recovery is physical (RESET-hold + TFTP); the TFTP door
  only while a man is at the bench; box link `enp103s0u1u3` (192.168.1.88 + 192.168.10.44; the
  internet is the USB-C tether). The 2026-11-23 W27b recovery record in section 1 is history.

## 4. Next action

**CURRENT (2026-12-02 21:25): PHASE 3 (host-only) is complete - the bench finding is decoded
(the class-object tail gate at 0x9148C-0x9149C), the TrackA interlock is relaxed, and the
read-only class-state probe is built. NOTHING was fired. The next action is the staged fire
queue `next/FIRE-QUEUE.md`, in this order:**

1. **Q1 - the stock identity rung fire** (the highest-value host-side experiment): the one
   capture-proven stock path - **RAN 2026-12-02 18:53, CLOSED as a valid negative: with
   `SET_MAC_TWICE=0 STOCK_SETMAC_ONCE=0` the AP started and BOTH chain pairs programmed correctly
   (`0x00000200/0x68693501`), yet the client's 3 auths timed out and `auth30=0`; the identity path
   is exonerated (lane §277.2).** Do NOT re-run as Q1. The same boot's decisive read is the
   `rx_attrib` last-auth snapshot (entry witness of the CPU0 auth block); the T2 census and the
   AP_MLME=0 control remain useful in any future fire. Current artifacts: module `1b347abf...`
   (deploy `19936416...`), patches 0002 `74eae4e8...` + 0003 `3792f1e3...` + 0004 `d15adc9a...`
   + 0005 `673096c6...`.
2. **Q3 - the read-only attribution pass** (one attended boot, no writes): **one read** -
   `cat /sys/bus/pci/devices/0000:00:00.0/rx_attrib` (plus `cfg80211_status`) supplies the B2
   last-auth snapshot + gate, the B1 filter/mode/RX-mode pack, the C1 counter ladder, the C2
   registration words, and (new, `0003-authuser-probe.patch`) the CPU0 auth block's **user
   table/state** rows (`authuser`: count/stride/base, bitmap, and per-id
   `b29/b204/w240/w244/b25f`) - the before/after of those fields pins whether the block's
   attack/rate/duplicate exit ran; and (new, `0005-authclass-probe.patch`) the **class-state
   probe** (`cat /sys/bus/pci/devices/0000:00:00.0/authclass`: `chip+0x51C/+0x4F2/+0x6DC` + one
   line per class object with `idx/type/state/bmp/f470/f472/b832/b833/band`) - the class whose
   `bmp==0x2810` reading `type=2 state=0` confirms the Phase-3 tail-gate answer (R1); a `state`
   of 1/2 falsifies it. Only Q3.4 (the firmware log ring `0xA6A/0x984/0x49F/0x6FC`) stays UART,
   and the documented L-ring addresses did not decode on this image. This one boot separates the
   MAC intake / the CPU0 forwarding / the builder.
3. **Q4 - the 0x014D regwrite instrument** (validation only; the lead was closed - debug-only
   carrier) and **Q5/Q6 demoted** (the 0x02C2 auth-gate rung is withdrawn by verification: the
   gate key is `0x0FDC`, and the block is a pass-through filter; the class-register pre-release
   write stays read-only-first).
4. **PHASE-3 STAGING - the next attended fire** (lane REPORT SS278.5): **L1** one
   `cat authclass` in the same boot as an auth burst (read-only, zero risk, built) to confirm or
   falsify R1; **L2** if R1 holds, find and post the host config message that starts the
   management class (CPU0 has 1->2 and 2->1 transitions but no 0->1 writer; target `id13
   auth30=1`); **L3** decisive but requires a firmware-patch decision: file offset `0x51497:
   0x00 -> 0xFF` (`cmp r7,#0` -> `#0xFF` at CA 0x91496) makes the tail-gate drop unreachable
   (`id13 auth30=1` expected on the next valid boot); alt file `0x5149C` retarget `0x8FA16 ->
   0x8F9B6`; **L4** file `0x5148F: 0x02 -> 0xFF` only if the probe shows `type==2` but
   `state!=0`. L1 is read-only; **L3 is STAGED, NOT authorized**. Every fire stays attended with
   the recovery door armed.

**What is now settled (do not re-litigate):** the vendor H2D config surface is covered (no missing
message); the vendor host writes no MAC accept/filter register; pair A/B are written and exonerated
(the "pair B=0" datum was a probe bug); `info[+6]` is the CPU0 builder's destination index
(downstream of the delivery decision); the SMAC ACK gate is permanently blocked (explains the
client's timeouts, not the host non-delivery); the old-era "the auth was delivered then" premise
is retracted (the 86-B post is a 26-B deauth; the unicast auth was never delivered in any recorded
era). The surviving frontier is the MAC-stamped **SPLIT** route / MAC RX admission, with the
read-only attribution pass as the decisive next measurement.

**The corrected exonerations (do not repeat):** the stock-parity plan, the `0x02EA` mgmt filter
(on/off identical; the message IS vendor-authentic), the pair-B write, the phantom (fixed), the
old-era regression premise (retracted).

The historical round-217/215 context (the sustain arm's first emission-continuity result) follows.

Last measured emission-continuity result (round 217): the combined arm (`keepalive_ms=5000` +
`vap_fix_auto=1`, module `e1a9f99c…`) kept the AP on air for **39 consecutive scans (~54 s)**
versus the round-212 ~11 s; the window is still bounded (~57 s). Lane §241.

Round 215 completed the arm host-only: the round-82 driver TX keepalive (`keepalive_ms`) **plus**
the g0-id6 handler VAP-array fix (`vap_fix_auto`, ported from the association line - the handler
otherwise drops the keepalive frames and the auth/assoc responses). Built (`CC=62 warnings=0`,
91 params, KAT 116/116 PASS; deploy artifact `e1a9f99c…`), staged with fail-closed parameter
preflights, and the wrapper now runs the client phase after the scan window. Run
`CLIENT=1 bash build/assoc-final-fire-lineA.sh` + cold power-cycle; expected observables:
`frame post 'keepalive'` every ~5 s, `start_ap vap-array fix: ... (readback ...)`, sightings
persisting past the ~11 s window, then the client result.

Round 212 proved the start (`AP_START=OK`, class C, a bounded ~11 s on-air burst). Round 213 built
the continuity arm host-only: the driver TX keep-alive (`keepalive_ms`, one benign mgmt frame every
5 s through the proven g0/id6 carrier; wiring in `wifi-emission-control/sustain-arm/`), rebuilt
into the stockparity module (`bffce0c5…`, 519,512 B, 90 params, KAT PASS), with the rung/wrapper
staged (`KEEPALIVE_MS=5000 ALLOW_FRAMES=4096`, ~1.5 s filtered ch-6 scan loop).

```
# human at the bench; the wrapper arms/verifies the recovery door itself
bash build/assoc-final-fire-lineA.sh      # then cold power-cycle the box while it waits
```

Read the RUN VERDICT + `build/linux-kbuild/waves/roundXXXX-*/scan.log`:
* the verdict now carries the sighting window (first/last scan@epoch), the keepalive post count
  and - with `CLIENT=1` - the client result; `CLIENT=1` runs the host supplicant **after** the
  emission scan window (same attended boot, both milestones);
* `frame post 'keepalive'` posts + sightings persisting **beyond ~11 s** = **sustained
  emission** (the TX-event/deadline model holds; next: tune the interval, then the client
  association);
* keepalive posts appear but the air still stops at ~11 s = the model is falsified; the residual
  moves to the firmware-internal SMAC beacon-update/TRX/descriptor gates (EV-382);
* `AP_START=FAILED` / `RUN INVALID` = a rung defect, not a negative.

`KEEPALIVE_MS=0 bash build/assoc-final-fire-lineA.sh` reproduces the round-212 baseline exactly.

**Last hardware result (round 212, 2026-12-01 16:48).** Fresh cold boot, fixed rung:
`AP_START=OK`, `CLASS C`, `cudy-ap-test` ch 6 at -29..-35 dBm on 5 consecutive host scans, a
bounded ~11 s start burst then silence - the round-210 "silent on both firmware images" false
negative is refuted on hardware. Evidence:
`build/linux-kbuild/waves/round211-lineA-fixed-fire/` (ROUND.md + logs + MANIFEST); lane §236.

**Earlier (history):** the round-211 correction (§235) and the association-line three-fixes fire
(2026-11-30) remain in the lane/ledger record.

## 5. Reading the console (read-only)

```sh
tools/uart-capture.sh start --label <label> --timeout 900   # detached, absolute log path
tools/uart-capture.sh check
```

The script opens the tty read-only and never sends bytes. Do not use a read-write open of the tty
(the `3<>` form), `screen`, `minicom`, or a typed key: host-to-router TX is dead and must not be
attempted. A capture is evidence only when the log line that identifies the image is quoted
(uImage `Data Size`/`Image Name`, or `Uncompressing Linux` for stock).

## 6. Evidence

[`EVIDENCE-INDEX.md`](EVIDENCE-INDEX.md) maps claims to artifacts and regeneration commands.
[`CURRENT-TRUTHS.md`](CURRENT-TRUTHS.md) is the curated summary; the ledger
(`mem-entries.md`, index in `mem-entries-INDEX.md`) is the long form. The newest dated
entry wins over any older claim.

## 7. History

[`docs/archive/README.md`](docs/archive/README.md). Retired pages include
`STATE-2026-10-30.md`, `STATUS-2026-11-12.md`, `START-HERE-2026-11-15.md`, and
`PROGRESS-2026-10-15.md`.

## Next action (2026-12-01, post-campaign) — SUPERSEDED by §0/§4 (2026-12-01 14:00)

> This block's premise ("the host side is complete and matches the stock; the documented block is
> the firmware-internal TRX arming") was measured on boots on which the LINE A rung's `start_ap`
> was refused - no AP existed, so the comparison was not a valid emission test. The corrected
> state and the armed next fire are §0 and §4. Kept as history.

**The host side is complete and matches the stock; the documented block is the firmware-internal
TRX arming.** The next concrete step is the **pair-A stock observation**: boot the stock (pair A),
bring up its AP, and read the same words our diagnostic module reads -
`0x40101208` (suspend), `0x40101220` (run), `0x40050000` (live interrupt status) and the TRX pair
`0x4010820C`/`0x40108214` - through the stock's own devmem/alias windows. If the stock's TRX field
is live while ours is not, the difference is a firmware-state path the host cannot reach (the §142
conclusion); if the stock's TRX also reads 0x20C, the difference is timing/lifecycle and a further
host experiment is justified. Then decide: ROM/JTAG prep or the remaining host levers.
