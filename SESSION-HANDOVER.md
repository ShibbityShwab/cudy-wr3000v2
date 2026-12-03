# SESSION-HANDOVER - Cudy WR3000 v2.0 (2026-12-02 18:10 +07: THE MASS-ULTRAWORK HOST-ONLY

**Orientation:** read [`WHERE-WE-ARE.md`](WHERE-WE-ARE.md) first - the one-page
plain-language status. The top of this file is the latest session; older sections are chronology.

# DECODE IS COMPLETE - the three Mode-B tracks are answered, nothing was fired, the stock identity
# rung is staged; the next fire queue is `opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md`.
# Lane REPORT §269-§275; ledger 2026-12-02 ~18:00; EV-433..EV-443.)

**What this is.** A one-page, dated snapshot for the next session. It is **not** the live page:
[`STATUS.md`](STATUS.md) wins (sections 0/4), the physical invariants are
[`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is [`RUNBOOK.md`](RUNBOOK.md), the rules that
cost fires are [`LESSONS.md`](LESSONS.md), and the newest ledger evidence wins over any older
claim. Refresh this file instead of appending to it.

## THE CURRENT STATE (2026-12-02 18:10): the decode is done host-only; the bench is untouched

**The operation.** `next/MASS-ULTRAWORK-OPERATION.md` launched 7 parallel track agents, 7
adversarial verifier agents and 1 driver implementer over the three Mode-B tracks; every report was
independently re-derived and every surviving claim is graded + has a regeneration command. **No
router contact of any kind happened** (no rsh/rscp, no UART, no TFTP, no firmware flash, no fire):
the bench state is unchanged from round 247.

**The answers.**
* **Track A - negative for the "missing H2D message" hypothesis** [V]: the vendor module's H2D
  config surface is covered by our stock-parity line; the stock's own 1,129-record capture has no
  unexplained message; the vendor host writes no MAC accept/filter register. The H2D key-`0x014D`
  generic register-write is debug-only (optional `wifi_debug.ko` "regwrite", factory mode) and
  withdrawn as the lever. The one capture-proven stock path never validly fired - a **single
  key-`0x0000` set_mac with mode byte 0** (chain-A branch; the accepted line posts twice and
  RMW-writes firmware RAM `u8[mctx+0x3E9]=2`) - is implemented as the fail-closed
  `stock_setmac_once` module param.
* **Track B**: pair A/B are written and **exonerated** as the drop cause (the "pair B=0" datum was
  a probe-arithmetic bug); the host/local decision is the MAC-stamped **SPLIT** at `0xB9D1E`
  (descriptor route bits, CPU0 never authors them); the CPU0 auth block `0x8F77C/0x8F874` is a
  pass-through additive filter (duplicate/rate only), so it cannot consume a first auth. A
  **read-only attribution pass** (band-0 counter ladder + the band-object auth snapshot
  `0x408164CC/D0/D2/D8` + `0x40829329`) is the decisive next measurement.
* **Track C**: the `info[+6]` byte is the **CPU0 CRX builder's destination index**
  (`0xB9BDA/0xB9F8C`, downstream of the delivery decision) - not a hardware forward flag. The SMAC
  ACK/response builder is permanently gated (`u8[per-link+0x115]==1` with no writer of 0;
  `u32[per-link+0x40]` never written) - explains the client's auth timeouts, not the missing host
  delivery. The CPU0 interrupt/vector/registration path is decoded and qemu-verified (ROM vector ->
  `0xC2EFC` -> ids `0x31/0x37` -> the RX producer `0xB53A4`).

**The retraction (read this before citing older docs).** The old-era "the earlier association era
delivered the client's auth" premise (REPORT §44.2/§69.1, EV-413) is FALSE: the `86 B` g0-id6 post
is a **26-B deauth**, the `252 B` post is the probe response; the only delivered frame was the
client's probe request (0x04). The unicast auth was **never** delivered in any recorded era. The
corrected old-era record is `build/evidence-bench-gates/2026-11-29-r1-mgmt.txt`; the fire wrapper's
comment is corrected in place.

**The staged driver artifact (built, host-tested, NOT fired; PHASE 2).** The phase-2 build
(`c7ca788a...`, 1,866,360 B, 93 params; deploy strip-debug `f854311c...`, 536,000 B) superposes on
the A5 rung (`stock_setmac_once`; patch `0001-stock-setmac-once.patch` `78c85ecc...`) the
additive read-only phase-2 instrumentation (patch
`wifi-emission-control/next/trackA/patches/0002-rx-attrib-instrument.patch` `74eae4e8...`):
(1) the corrected pair-B readback constants; (2) the read-only `rx_attrib` sysfs attribute - one
`cat` supplies the whole Track B/C attribution pass; (3) the g1-id13 size census
(`id13_events/auth30/...` on the `mgmt:` line), counted at the top of `hi5622_hcc_deliver()` so it
is dispatch-independent on the `AP_MLME=1` line. Builds identical (CC=63, 0 warnings, ALL GATES
PASS), KAT 116/116 + 75/75 + 85/85, address audit `next/verification/V-ADDR.md` and implementation
verification `next/verification/V-I1.md`. The fire queue is `next/FIRE-QUEUE.md`.

**THE BENCH SESSION RAN (2026-12-02 18:35-21:05, attended).** Five fires (one INVALID, three
VALID negatives, one aborted) with the owner at the router and the recovery door READY. Result:
**the client's UNICAST AUTH reaches the CPU0 auth block (`0x8F77C`/`0x8F874`) and is consumed
there.** On the valid identity run, BOTH chain address pairs read `0x00000200/0x68693501` and the
last-auth snapshot = the client's own MAC (`[client-mac-redacted]`, seq 1) - the snapshot is written
only on block entry - yet the T2 census stays `auth30=0` and the client times out. Track A and
Track B are EXONERATED. Three levers CLOSED as valid negatives: the stock identity path (Q1), the
auth-block gate bypass (new AUTHGATE instrument cleared `chip+0x501` bit1 with a verified RMW;
`auth30` stayed 0 with only action frames), and the host `0x02EA` filter removal
(`MGMT_FILTER=0`: nothing is delivered at all). The new read-only `authuser` probe
(module `66a46cb7...`, deploy `8002c046...`, patch
`wifi-emission-control/next/trackA/patches/0003-authuser-probe.patch` `3792f1e3...`) showed the
block's attack/rate/duplicate exits did NOT run (user record byte-identical; only user id 0). Next
is host-only decode of the post-snapshot tail (`0x8FEBC` forward), not another bench lever. Full
record: lane REPORT §277, `next/trackA/A8-bench-session.md`, EVIDENCE-INDEX EV-446/EV-447.

**PHASE 3 (2026-12-02 21:05-21:25, host-only) - the decode answer and the next-fire staging.** The
post-snapshot tail is decoded: the unicast auth is dropped at the forward block's **final
class-object tail gate** (`0x9148C-0x9149C`: `class_obj[+4]==2 && class_obj[+0xE]==0` -> flag
cleared at `0x8FA18`, node freed at `0x91246`, so the caller append at `0x9196A` -
`return==0 && flag==1`, flag initialised 1 at `0x914EE` - is skipped). The failing state is a
per-class/interface object (`type==2 && state==0`; object = `u32[chip+0x630+4*class] +
u16[chip+0x6DC]`; it carries the driver 0x02EA bitmap at +0x188), NOT the band object holding the
snapshot; every earlier gate passes (the explicit `flag=1` store at `0x906C8`). Report:
`next/trackA/A9-post-snapshot-decode.md`. The TrackA `stock_setmac_once` interlock is relaxed to
**log-only** on the per-link role byte, with the observer defect behind round258's `0x4B` fixed
(it was the per-link pointer's bits 8..15; the observer now dereferences and reads the true
`u8[perlink+1]`); refusals remain for unreadable/zero mctx, PRE_POST VAP-zero and
`u8[mctx+0x3E9]!=0` - `patches/0004-interlock-rolebyte-logonly.patch`, KAT 87/87. The next-fire
instrument is built: the read-only `authclass` class-state probe
(`patches/0005-authclass-probe.patch`) printing each class object's
`idx/type/state/bmp/f470/f472/b832/b833/band`; the `0x2810`-bitmap class reading `type=2 state=0`
confirms the answer. Final pins: module `1b347abf...` (1,872,628 B, 93 params), deploy
`19936416...` (539,380 B), patches 0002/0003/0004/0005, KAT 116/87/85, rung `ce7fc871...`. Staged
for the next attended fire (human decision): **L1** `cat authclass` in an auth-burst boot; **L2**
the host config message that starts the management class (no 0->1 writer in CPU0); **L3** the
decisive one-byte firmware patch file `0x51497: 0x00 -> 0xFF` (`cmp r7,#0` -> `#0xFF`); **L4** the
sibling type-byte patch `0x5148F: 0x02 -> 0xFF`. L3 is STAGED, NOT authorized. Record: lane
REPORT §278, `next/trackA/A9/A10/A11`, EVIDENCE-INDEX EV-448/EV-449/EV-450, ledger 2026-12-02
21:25.

**PHASE 4 (2026-12-02 22:30-23:35, host-only) - the forwarder is exonerated; the loss is downstream of the
append.** The Phase-4 decode ("A12-post-snapshot-lost-path.md", 885 lines) shows the peer-lookup miss at
`0x908E4` is not a drop: it goes to the flag re-evaluation block `0x911FC` (the `0x911F6` clear belongs
to action/control/beacon branches), the flag stays 1, the flow reaches `0x914A0 -> 0x9148C`, the tail
predicate is false for every live class object, `0x8F77C` returns 0 with flag 1, and the caller appends at
`0x91966/0x9196A`; the builder `0xBA0A0-0xBA17A` builds the g1 id13 and posts it via `0x102760`. So the
loss is in hcc queue0 / its drainer or the D2H deposit/notify/host-read stage; the round268 datum is
confounded (that boot's G18 config_syn timed out and D2H DIRECT saw only id1/id2 - the g1 channel was
already dead at AP start). The new read-only **`poststate`** probe (`patches/0006-poststate-probe.patch`
`c1906708...`) reads the hcc instance/dest0/queue0 state, the `g1 id13` accepted-post counter
(`[group1+4]+13*16+8`) with the mandatory g1 id3 liveness counter, the class00 dest nibble + type/state,
the D2H notify latch/shadow and `out1 0x40039014`, the band counters and the last-auth snapshot. One
attended fire + one `cat poststate` decides R1 (enqueued-not-delivered), R2 (undrained queue) or R3 (post
rejected at 0xBA17A). Final Phase-4 pins: module `b4505cc6...` (1,879,068 B, 93 params), deploy
`0a8fc835...` (543,224 B), patches 0002-0006, KAT 116/87/85. Record: lane REPORT §280, A12/A13,
EVIDENCE-INDEX EV-453/EV-454, ledger 2026-12-02 23:35.

**PHASE 5 (2026-12-03, host-only) - the intake-to-dispatch gap: decoded, instrumented, and narrowed to W1-vs-W3.** The
Phase-5 decode ([A14](opensource/docs/incoming/wifi-emission-control/next/trackA/A14-intake-to-dispatch-gap.md),
1,458 lines) mapped the received-mgmt path from the MAC/CRX intake to the dispatcher: SMAC producer
`0xB53A4` -> consumer `0xBBC9C` -> descriptor decoder `0xBA1C8` (band+0xCC1) -> CRX builder
`FUN_B9780` -> gates Gclass/G4/S4/S5/class-resolve/FC-0x40-bypass/Gmgmt#1/**SPLIT
(`0xB9D16-0xB9D20`)**/fan-out -> `FUN_914CC` -> `FUN_8F77C`. The SPLIT route nibble
(`rxinfo[0x15]&0xC==8` -> the firmware-local g1 id 0x14/0x15 report path) is the only routing
decision. Bench reconciliation (read-only on the still-up no-entry boot): **W4 excluded** (gate
0x02 + lastauth ZERO), **W2 in report form excluded** (fmt_stamp 0, item20/21 0, user0+0x3D=4),
**identity/address-filter hypothesis refuted** (band0 pair A and pair B both programmed), and the
**log-store witness is dead** (store empty, RX log filter off at `0x407C4120=0x00`; A14 §12,
EV-459). The read-only instrument family was extended twice: `poststate` now carries g1 item
13/20/21, the gate byte, both VAP counts, band1 lastauth, **fmt_stamp (0x171FFC)**, **user0+0x3D**
and the full **cc block** per band (patches 0007/0008; A15/A16 reports). **W1 vs W3 - never decoded
vs dropped at a pre-SPLIT gate - is not separable read-only on this image**; the deterministic
separator is the **FC-keyed per-gate counter cave** (a firmware patch experiment, staged, NOT
authorized). Final pins: module `241d3c95...` (1,884,088 B, 93 params), deploy `01f1cc6a...`
(546,660 B), patches 0002-0008, KAT 116/87/85, two identical clean builds. Record: lane REPORT
§281, A14/A15/A16, EVIDENCE-INDEX EV-456…EV-460, ledger 2026-12-03 14:20/14:40/15:10/15:30/15:50.
Next fire (any boot) uses the final artifact; the Phase-4 post-append decision remains a one-read
test on the next entry-witness boot. No writes, no firmware patch; the bench was only read
read-only in this phase.

**PHASE 6 (2026-12-03, host-only) - the route/class/D2 stamp is MAC-owned, the SMAC mode word is a
per-band task-state signature, and two decisive bench techniques are staged.** The decode (A17,
1,137 lines) shows the SPLIT/route/D2 stamp is written by the MAC (D2 = bits 4-6 of the raw route
word `u16[slotbase+0x2A]`; the CPU0 builder only reads it at `0xB9A04`, copies it to `rxinfo[0x15]`
and tests it once at `0xB9D4E` on the route==8 branch; no CPU store, no driver bit - **no host lever
for D2**). The classgate3 RC words are not the per-frame class (delivered frames measure class=1,
route word `0x0040`, D2 `0x40`), and the RX-complete mask at band+`0xE8` is written only by band
start/completion/stop save-restores (ISRs read-only). The follow-up (A18-mode, 424 lines) resolved
the SMAC band mode word `+0x50` into a **per-band task-state signature**: IDLE `0xF3BF037B` / WORK-
normal `0xF3BF027B` / WORK-type2 `0xF3BD027B` / SCAN `0xF3B5037B`, selected by the band task state
byte `u8[rxctx+0x1C8]` plus the work list inside WORK. **Live confirmation on the no-entry boot:**
state byte `0x01` = WORK and band0 mode = WORK-type2 `0xF3BD027B`, band1 = IDLE `0xF3BF037B`. Host
leverage: `mode_words` refuted; the only decoded message touching `+0x50` is the Table B user/
station key-`0x000F` worker (ORs bit17, side effects, cannot restore bit8). The read-only
`poststate` probe was extended three times to cover the whole surface (patches 0007-0010: g1 items
13/20/21, gate, VAP counts, band1 lastauth, fmt_stamp, user0+0x3D, cc block, SMAC ptr/mode words,
mask/+0xE4/+0xE0, saved-state corrected rows, state byte, work list, signature naming). Final pins:
module `6dfda93d...` (1,890,620 B, 93 params), deploy `b1f4790d...` (550,692 B), patches 0002-0010,
KAT 116/87/85, output bounded 3,988 B < PAGE_SIZE. **STAGED / NOT AUTHORIZED:** (a) the post-start
band0+0x50 RMW to the IDLE signature (`write 0xF3BF037B` at phys 0x403FA050 after AP-ENABLED,
readback-verified, one write/boot; PASS = band0 lastauth updates) - same writer class as the
accepted PD18 pair-B write; (b) the FC-keyed per-gate counter cave (cave CA 0x108280, counters CA
0x1083C0..0x1083FF / phys 0x407C03C0, CORE+EXT hooks, fw_patch_builder, attended fire) - the
deterministic W1/W3 separator. Record: lane REPORT §282, A17/A18/A18-mode/A19, EVIDENCE-INDEX
EV-461…EV-464, ledger 2026-12-03 16:05/16:20/16:45/17:00.

## THE NEXT FIRE QUEUE (attended; human at the bench; recovery door armed)

Full recipes/PASS-FAIL/stop rules: `opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md`.
1. **Q1 - CLOSED 2026-12-02 (valid negative): the stock identity path is exonerated** (both
   chain pairs programmed correctly, the auth still not delivered). Do NOT re-run. The bench
   artifact (`66a46cb7...`, deploy `8002c046...`, patch 0003 `3792f1e3...`) adds the read-only
   `authuser` rows; any future fire reads them before/after the client window.
2. **Q3 - the read-only attribution pass** (one boot, no writes): **one read** -
   `cat /sys/bus/pci/devices/0000:00:00.0/rx_attrib` (+ `cfg80211_status`) supplies the B2 auth
   snapshot + gate, the B1 filter/mode/RX-mode pack, the C1 counter ladder and the C2 words; only
   the firmware log ring (`0xA6A/0x984/0x49F/0x6FC`) stays UART.
3. **Q4** the 0x014D regwrite instrument (validation only) and **Q5/Q6 demoted** (the 0x02C2
   auth-gate rung is withdrawn by verification; the class-register pre-release write stays
   read-only-first).
Standing precondition for every fire: a captured on-air client auth (`DA=02:00:68:69:35:01`,
subtype `0x0b`) - without it the run is INVALID, not negative.

## THE FIRE TOOLS AND PINS (current state, all tracked)

* wrapper `build/assoc-final-fire-lineA.sh` (tracked copy `wifi-emission-control/tools/`,
  sha `b6e412cd...`) + rung `build/lineA-box.sh` (`82b639cc...`): recovery-door gate, fresh-boot
  wait (`WAIT_MIN`), FS preflight (exit 8), rung hash gate (exit 7), shape preflight (exit 9), the
  BSSID-pinned client, the D2H readouts, the RUN VERDICT; **NEW**: the `STOCK_SETMAC_ONCE`
  plumbing (default 0; stale-artifact preflight exit 10; the `STOCK_ONCE GATE` evidence line; the
  read-only admission readback).
* The module: `/home/shibbityshwab/stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko`
  (`138553e8...`); the tree `/home/shibbityshwab/stockparity/tree`; build
  `bash /home/shibbityshwab/stockparity/tools/build.sh` (now EXPECT_CC=63, EXPECT_PARAMS=93).
* Env set: `KEEPALIVE_MS ALLOW_FRAMES FRAME_GAP_MS VAP_FIX_AUTO D2H_KICK_S CLIENT_EARLY AP_MLME
  PAIRB STOCK_PARITY VAP_TWO_CYCLE KEEPALIVE_SHAPE SET_MAC_TWICE MGMT_FILTER STOCK_SETMAC_ONCE
  WAIT_MIN CLIENT_BSSID EMISSION CLIENT W`.

## THE HARD RULES (unchanged - they cost fires)

- **UART is READ-ONLY**; the bench link is the adapter with MAC `00:e0:4c:68:02:14`
  (`enp103s0u1u3`), NM-unmanaged, 192.168.1.88/24 + 192.168.10.44/24; the phone tether is a
  different adapter. `tools/bench-link.sh` must PASS (run it and record it).
- **Recovery is physical** (power-off + RESET held + TFTP); every fire is human-attended with the
  door armed (`tools/recovery-card.sh`). No human at the bench = no fire.
- Never write CA `0x400392f0`; never read the RC misc window `0x10161000`; never `rmmod` the
  vendor modules; no secrets/vendor binaries in tracked text; the ledger is append-only.
- The wrapper fails closed on a full box FS (exit 8) and on a stale rung deploy (exit 7).
- `tools/check-init-shadow.sh` must PASS before any fire (manual gate - run and record it).
- The box after round 247: on the round-247 boot (class A), the module loaded, no rmmod; the
  recovery door READY. Nothing in this decode operation touched it.

## WHERE THINGS ARE

| what | where |
| --- | --- |
| live state | [`STATUS.md`](STATUS.md) §0/§4 |
| the operation brief | `opensource/docs/incoming/wifi-emission-control/next/MASS-ULTRAWORK-OPERATION.md` |
| Track A (H2D/capture/regwrite/rung) | `.../next/trackA/` (A1, A2, A3, A4, A5, A6 + claims + patch) |
| Track B (address/route/auth block) | `.../next/trackB/` (B1, B2 + probes) |
| Track C (writer/SMAC/intc) | `.../next/trackC/` (C1, C2) |
| the adversarial verifications | `.../next/verification/` (V-A1, V-A2, V-A5, V-B1, V-B2, V-C1, V-C2 + verdicts) |
| **the next fire queue** | `.../next/FIRE-QUEUE.md` |
| the (now-executed) decode plan | `.../next/DECODE-PLAN.md` (its RESULT banner points at the answers) |
| the lane record | `opensource/docs/incoming/wifi-emission-control/REPORT.md` §269-§275 (and §266-§268 for the fires) |
| the fire evidence | `build/linux-kbuild/waves/round242-stockparity` .. `round247-setmaconce` |
| the firmware image | `/home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin` (928,920 B, `7fc87e20...`, CA = file offset + 0x40000) |
| the vendor modules | `rootfs-2.5.24/lib/modules/5.10.201/hi5622v100_{wifi,plat}.ko` (the bench stock; wifi = `de78ec07...`) |
| the ledger | `mem-entries.md` / `mem-entries-INDEX.md` (newest wins) |
| the evidence index | `EVIDENCE-INDEX.md` (EV-433..EV-443 are this operation) |
