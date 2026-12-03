# WHERE WE ARE — plain-language status (read this first if you feel lost)

**Updated:** 2026-12-03 17:45 +07 (docs refresh + adversarial-audit corrections; see section 11)
**Status note:** an independent adversarial audit (2026-12-03) found one central claim in the earlier draft to be **wrong** and several summary claims over-stated. The corrections are applied below and listed in section 11. Read this file as the corrected version.
**Audience:** the owner / any human or agent joining after a long session.
**This file is the one-page answer to "what are we doing, how far along are we, what is left".**
The exhaustive history is elsewhere (Doc map below); do not start with it.

---

## 1. The project in one paragraph

This is a bench reversal of a Cudy WR3000 v2.0 router (HiSilicon luofu v2 board: Hi5671YV200 SoC,
Hi5622v100 Wi-Fi). The goal of the current work is to run our own clean-room Linux 6.18 kernel and
clean-room Wi-Fi driver on the real unit and get the Wi-Fi AP side working — specifically, to
understand why a real WPA2 client cannot complete the handshake. The client does scan and select our
AP, but its unicast authentication frame (802.11 management subtype 0x0B) is never answered. Probe
requests (broadcast, subtype 0x04) ARE received and delivered. This asymmetry was called Mode B.
Everything since has been about finding where the unicast auth is lost.

## 2. What works today (verified on hardware, repeatedly)

* Our kernel boots on the unit; the Wi-Fi driver loads; two wiphys are created.
* The AP starts on 2.4 GHz, channel 6, BSSID 02:00:68:69:35:01, and it truly radiates: a real client
  sees it, scans it and selects it.
* The driver posts the full stock-parity AP-start message sequence (17 steps) and the AP identity
  (MAC address-filter pairs) is programmed correctly in the firmware.
* Probe requests from a client ARE delivered to the host (the response path was observed on the boots we checked; the Mode-B asymmetry is not identical on every boot - see section 11).
* The in-driver AP MLME (auth/assoc answering) is up; it would answer an auth frame if the frame
  arrived.
* The bench tooling is turnkey: attended fire wrapper, recovery door, read-only instrumentation,
  ledger/evidence discipline.

## 3. What does not work (the open problem)

* The client sends its auth request; nothing answers it. It times out.
* On most boots the auth frame never reaches the host at all (we can see this directly: the
  firmware's "last auth" witness stays zero).
* Only rarely does a boot deliver the auth far enough into the firmware that the host-forwarding
  path processes it — and even then it is not delivered to the host.

## 4. What we have proven (the causal map) — the value of the last three days

1. The tested host-side configuration levers are closed. The vendor driver's host steps for AP start
   are covered and the stock identity path was exonerated on real hardware (both MAC address pairs
   programmed); the bench tested and closed the stock identity rung, the auth-block gate bypass and
   the management-filter removal. This is NOT the same as "the host side is exhausted": the lane's
   own queue still lists open host-side hypotheses (Q4 H2D regwrite closed only by decode, Q6 the
   class-register pre-release timing - "the only timing not tried", L2 a possible missing start
   message, the host-D2H-drain/host-read candidate, and a demonstrated earlier-era host ACK-gate
   clear that the current line dropped without reconciliation). Treat "no remaining host lever" as
   a hypothesis, not a result.
2. The route/class/D2 stamp itself is MAC-written. The routing of received frames to the host is a
   MAC-stamped route nibble (the "SPLIT"); no CPU store to that word exists in the RX intake and no
   driver bit sets it. The MAC decides; probes are let through, unicast auth usually is not. Host
   influence is indirect only (whether the MAC admits/stamps at all - per-address admission and
   start ordering), and that remains an open host-side lead (see item 1 and section 6). **The
   strongest untested host-side lever found by the technical audit is the pre-stamp unicast
   admission surface**: it is a host-writable PKTRAM table (class-route lane M1/M2 recipe), and the
   current module already contains three admission mechanisms that were NEVER armed on the accepted
   line - set_mac_twice=1 (the full chain-A pair + record branch + admission readback),
   role_temp_write=1 (NOTE: the probe audit found this is NOT a role write - the firmware copy is
   the band byte u8[perlink+1]=0x4082CBF1 into admission band bits and the real role field has a dead
   writer; role_temp_write is mispremised and must NOT be armed until re-scoped) and vap_wait_valid=1
   (ordering wait + admission probe). Every accepted-line fire ran set_mac_twice=0. This is testable in one attended fire with
   no firmware patch (Option P2 below).
3. The loss is LOCALISED to two layers, but the map is a decode hypothesis, not a measured result:
   * Intake / dispatch (the common case): the auth never reaches the CPU0 host-forward block. We
     decoded the entire received-frame path and its gates. **The earlier claim that entry boots run
     the band in IDLE and no-entry boots in WORK is WRONG (audit finding F1, 2026-12-03): both
     entry boots (round259, round268) and the no-entry boots read the WORK-type2 mode word
     0xF3BD027B; the IDLE value 0xF3BF037B appears only on the invalid round258 boot (AP never
     started) and on band1 (never started). The mode word is a "band started" indicator, NOT an
     entry/no-entry discriminator, and the staged mode-word RMW experiment (old Option B) is
     WITHDRAWN.** The per-boot variance remains UNEXPLAINED — it is the limiting open question.
     Whether the auth dies before the SPLIT, at the SPLIT (routed to the firmware-local path), or
     was never decoded ("W1 vs W3") still needs the cave or a new witness.
   * Post-append / transport (the rare case): when the auth does enter the forwarding block it is
     not dropped there — the caller appends it to the host-bound message list. That the loss is
     downstream is a static inference with no unconfounded live datum yet (the one "confounded"
     boot's confound is now questioned by the audit); one read on an "entry" boot decides
     ("R1 / R2 / R3"). Caveat: the decisive runs never captured the client's auth on air (the
     lane's own standing precondition was not met; client-side supplicant logs show the auth
     attempts were requested, but a radio capture was not possible on the single-radio host).
     Treat the intake-layer verdict as "strong" rather than "proven". **Also corrected: the
     Phase-5 "the RX log filter is OFF, store unavailable" conclusion used the WRONG address
     (0x407C4120). The correct filter-enable byte is 0x407C40F0 and it reads 0x01 (ENABLED); the
     post-hoc store read was taken long after the fire, and an IN-WINDOW log-store poll during the
     auth burst was never tried. So a cheap read-only W1/W3 witness may still exist** (see P1).
4. We built the instruments to see all of this read-only on the real unit: rx_attrib (band object,
   last-auth witness, address pairs, mode words), authuser (firmware user table), authclass
   (per-class state objects), and poststate (queue/D2H state, SMAC state, work list, counters). They
   are read-only, bounded, and part of the driver's attribution family.

## 5. So how far along are we, honestly?

* Diagnosis: the project's earlier self-estimate was "about 95%". An independent adversarial audit
  (2026-12-03, section 11) judged that unmeasured and over-confident, and found one central claim
  wrong. Honest version: the decode is extensive, the artifact layer is strong (all pins verify,
  instruments are genuinely read-only), and the tested host levers are closed - but the causal map
  is a hypothesis, the per-boot variance is unexplained, and the decisive runs lack on-air capture.
* The technical audit also found the menu had omitted the untested host-side admission mechanisms
  and the cheap in-window log-store witness; both are now in section 6 (P1/P2).
* Fix: 0%. No unicast auth is delivered yet.
* The remaining work splits into (a) closed-firmware experiments and (b) a small set of still-open
  host-side leads that the summary had wrongly declared exhausted. Both are listed in section 6.

## 6. What could finish it — the menu (all bench work is attended; recovery door armed)

Option P1 — one read-only fire, zero writes, highest information (recommended first): stock-parity
config; read the CORRECTED filter bytes (0x407C40F0 and 0x407C4120), poll the log-store
head/tail/chunk DURING the auth burst and parse it (A14 section 12.6 recipe), read the PKTRAM
admission pack (0x4023F260 / 0x4023EE84 / 0x40865A40), read poststate/rx_attrib pre/during/post
(also tests whether +0x50 changes after auth — reverse causality), and (if a phone client + host
monitor path can be validated) capture the client's auth on air. One boot answers: real filter
state, W1 vs W3 (gate log id), M1 vs M2, W4/W2, and the mode-word direction. No write risk.
Precondition: the lane's standing on-air precondition (or an equally strong client-TX proof) must be
met/recorded — the decisive runs so far never had on-air capture. Note: the Phase-6 probe artifact
(b1f4790d) has never been deployed; the last fired module is 0a8fc835 (round274), so even this
"read-only" fire needs a deploy + first hardware use of the new rows.

Option P2 — one attended fire, host-only, possible finish with no firmware patch: arm **set_mac_twice=1
alone** (the probe audit's GO verdict) and run the same read pack. role_temp_write=1 is NO-GO until
re-scoped (mispremise: band byte, not role) and vap_wait_valid stays off. If the client's auth is
delivered, this is a finished result with no firmware patch; if not, the admission-record branch axis
is closed. (It changes the start composition, so it needs your go-ahead.)

Option B — WITHDRAWN (audit finding F1, 2026-12-03). The staged band0+0x50 RMW was based on the
claim that entry boots read the IDLE signature and no-entry boots read WORK. The project's own wave
files contradict it: both entry boots read WORK-type2 (0xF3BD027B), just like the no-entry boots;
IDLE (0xF3BF037B) is the not-started value (invalid round258 boot, band1). Writing the IDLE
signature onto a working band would force it toward the non-started state and is not a valid
experiment. The per-boot variance remains the open question; there is currently NO decoded
per-boot lever, benign or otherwise.

Option C — decisive firmware-patch experiment (staged, needs your go-ahead):
the "FC-keyed per-gate counter cave" — a small, documented firmware patch (code cave at 0x108280,
counters at 0x1083C0..0x1083FF) that counts received frames per gate, keyed by frame subtype. It
deterministically answers "where exactly does the auth die" (W1 vs W3). Effort: 2-4 h offline build +
one attended boot; deployed only as a new firmware blob, reverted by redeploy. Full recipe is written
but NOT authorized or executed — and the technical audit says the design is NOT implementation-ready:
the S9/E5 hook as written destroys the route register before the comparison, and a correct build
needs a BL-based trampoline plus a lint/qualification boot; budget >=2 attended boots, not one.

Option D — host-only, no bench: work the still-open host-side leads the summary had wrongly closed:
(i) the real per-boot variance driver (what differs between entry and no-entry boots at the MAC/SMAC
start; the mode-word correlation is dead, so this needs a new line of attack), (ii) the FIRE-QUEUE
open items Q4 (H2D regwrite), Q6 (class-register pre-release timing — "the only timing not tried"),
L2 (a possible missing host start message), (iii) the host-D2H read/drain/credit side (R1),
(iv) the unreconciled earlier-era SMAC ACK-gate host write. Moderate decode effort, uncertain
payoff, but this is real remaining work.

Option E — product-level alternative (not this research line): use the stock firmware / vendor
userspace for Wi-Fi AP functionality instead of the clean-room driver. That is a different project
(and the clean-room driver was the point of this one).

## 7. The documents — reading order and what is historical

Read in this order; everything else is reference/history.

1. This file (WHERE-WE-ARE.md) — the plain status.
2. STATUS.md top — the short current block (it still carries a long history below; skim, don't read
   it all).
3. opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md — what to run at the bench and
   the staged experiments (the operational queue).
4. Lane REPORT, newest sections only — opensource/docs/incoming/wifi-emission-control/REPORT.md:
   sections 276-283 cover the Phase-2/3/4/5/6 work and the audit corrections (283). Sections 1-275 are earlier history (still valid
   as evidence, just older).
5. TrackA reports — .../next/trackA/A1..A19*.md: A1-A7 = vendor decode + instruments; A8 = bench
   session; A9 = post-snapshot decode (falsified later); A10 = interlock relax; A11 = class probe;
   A12 = lost-path decode; A13-A19 = the growing read-only probe family and the SMAC state machine.
   Read A17/A18-mode/A19 for the current firmware picture.
6. Verification — .../next/verification/V-*.md — independent audits of the instruments (good for
   trust; skip unless reviewing a specific claim).
7. Reference: BENCH-FACTS.md (hardware invariants), RUNBOOK.md (procedures), EVIDENCE-INDEX.md
   (claim -> artifact -> regeneration command), mem-entries.md (append-only day-by-day ledger,
   newest at the END), LESSONS.md (rules that cost fires).
8. Historical / not current — old STATUS sections marked "SUPERSEDED", REPORT sections 1-275, and
   opensource/docs/incoming/<other lane dirs> (hundreds of earlier research lanes; each was
   self-contained and is not needed to understand the current problem).

Why the docs feel confusing: this repo is an append-only research notebook, not a manual. STATUS.md
alone is >1,500 lines; the ledger is about 3.4 MB; the lane REPORT is about 8,900 lines. Each phase
appends its own status line, so the top of STATUS.md is a wall of giant paragraphs. That is the
"research log" style; it is good for provenance and bad for orienting. This file is the antidote —
if a phase gets recorded, its one-paragraph summary must land here too.

## 8. Key terms (short glossary)

* Mode B — the bench finding: probes (broadcast) are delivered to the host, unicast auth is not.
* entry witness — the firmware's "last auth" snapshot (in rx_attrib) becoming non-zero: proof the
  auth reached the CPU0 auth-forward block.
* SPLIT — the firmware's route decision for a received frame (MAC-stamped route nibble); host route
  vs firmware-local report path.
* R1/R2/R3 — the three post-append loss classes: enqueued-but-not-delivered (transport stall),
  undrained queue, post rejected. Decided by one poststate read on an entry boot.
* W1..W4 — intake-level states: never decoded / routed local / dropped at a pre-SPLIT gate /
  dispatched (entry witness). The cave decides W1 vs W3.
* cave — the staged firmware-patch experiment that counts per-gate received frames, keyed by
  subtype.
* mode word / state signature — band-level SMAC task-state signature: IDLE 0xF3BF037B, WORK-normal
  0xF3BF027B, WORK-type2 0xF3BD027B, SCAN 0xF3B5037B.
* rx_attrib / authuser / authclass / poststate — the driver's read-only sysfs attribution probes
  (built by us).
* the patches 0001-0010 — tracked changes to the clean-room driver tree; the current build includes
  all of them.
* fire — one attended experiment: cold-boot the router, deploy, start the AP, run the client
  stimulus, read state.

## 9. Current build / pins (for reference)

Module 6dfda93d... (1,890,620 B, 93 parameters), strip-debug deploy b1f4790d... (550,692 B), driver
patches 0002-0010 (latest 0010 5c06fe53...), two identical clean builds, KATs 116/87/85. Bench:
untouched since the last session; recovery door READY; no fire in Phase 6. **Deployment caveat:** the
Phase-6 module (b1f4790d) has never been fired; the last module actually fired was 0a8fc835 (round274).

## 10. Note on timestamps

The internal ledger stamps for the late Phase-2..Phase-6 entries ran slightly ahead of the real host
clock (they were written from relative ordering during long autonomous runs). New entries continue
the sequence so the append-only invariant and tooling checks stay consistent; treat the phase order
as authoritative, not the exact minutes.

---

## 11. Audit corrections (2026-12-03)

An independent adversarial audit of the claims/evidence (see the audit report) found one central
claim wrong and several summary statements over-stated. Applied corrections:

1. **F1 (blocker) - the per-boot mode-word correlation is wrong.** Both entry boots (round259,
   round268) read the WORK-type2 mode word 0xF3BD027B, exactly like the no-entry boots. The IDLE
   value 0xF3BF037B belongs to the invalid round258 boot (AP never started) and to band1 (never
   started). The mode word indicates "band started", not entry-vs-no-entry. **Old Option B
   (mode-word RMW) is withdrawn**; the per-boot variance remains unexplained.
2. **"Host side is exhausted" over-stated** -> "the tested host-side configuration levers are
   closed"; several host-side hypotheses remain open and are listed as Option D.
3. **"Two-layer causal map" over-stated** -> "localised to two layers by decode + read-only
   witnesses, with the post-append layer still a static inference".
4. **"~95%" self-estimate withdrawn** -> replaced by the honest version in section 5.
5. **On-air precondition** - the decisive no-entry/entry runs never captured the client's auth on
   air; client-side supplicant logs show the SME requested auth, but the lane's standing
   precondition was not met. Recorded as a caveat, not a blocker for the intake verdict.
6. **"Probes delivered and answered"** -> "delivered (response path observed on some boots)".
7. **Timestamp caveat** - see section 10 (internal stamps ran ahead of the real host clock).

**Round-2 corrections from the technical audit (same date):**

8. **F-tech1 - the strongest untested host-side lever was missing from the menu.** The pre-stamp
   unicast admission surface is a host-writable PKTRAM table (M1/M2 recipe), and three admission
   mechanisms already in the module (set_mac_twice, role_temp_write, vap_wait_valid) were never
   armed on the accepted line. Added as P2.
9. **F-tech2 - the cave (Option C) is NOT implementation-ready.** The S9/E5 hook destroys the route
   register before its comparison, and the branch-trampoline/replay needs a BL-based fix; budget
   >=2 attended boots plus a lint/qualification boot.
10. **F-tech3 - the "log filter OFF" conclusion is unsupported.** It used 0x407C4120; the correct
   enable byte 0x407C40F0 reads 0x01 (enabled), and the in-window store poll was never tried. Added
   as P1.
11. **F-tech4 - the artifact deployed on the bench is stale.** The Phase-6 probe module (b1f4790d)
   has never been fired; the last fired module is 0a8fc835 (round274).
12. **Probe-audit verdict (independent, 2026-12-03):** patches 0002-0010 are read-only / no-new-param and patch 0010's addresses (smacother 0x1758A8/0x1766D0, saved 0x1470A8+0x7C family, state 0x174DB8/0x175BE0, worklist 0x174DDC/175C04, mode 0x40042050 family, mask +0xE8 bit2) were re-derived from the pinned firmware and are correct - but the rows are first-look (never fired). Fire A must add the other three log-filter gate bytes (0x4082A000/1/3B), the hash-bucket read (0x4023EE84), and read the admission pool as **16 slots x 12 B** (0x4023F260..0x4023F31F; the firmware says 16, not the driver's 128). role_temp_write is mispremised (band byte). rx_attrib can exceed PAGE_SIZE with >=4-5 allocated user rows (truncation only).
13. **F-tech5 - the Option B safety case cited a write that never ran.** The "accepted PD18 pair-B
   write" never executed (both PAIRB fires logged PAIRB=SKIP; PD18 was a firmware-patch effect).
   Option B is withdrawn anyway (F1).

*If you only have two minutes: read section 4 (what we proved) and section 6 (the menu). The
question now is not "what else can the host try" — it is "do we authorize one of the staged bench
experiments, and which one".*
