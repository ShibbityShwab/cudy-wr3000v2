# SESSION-HANDOVER - Cudy WR3000 v2.0 (snapshot refreshed 2026-11-28, after the PD campaign close)

**What this is.** A one-page, dated snapshot for the next session or agent: the verified state,
the open items, the exact next commands and the lane pointer. It is **not** the live page:
[`STATUS.md`](STATUS.md) wins (section 4 is the current state and the next action), the physical
invariants are in [`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is
[`RUNBOOK.md`](RUNBOOK.md), the rules that cost fires are [`LESSONS.md`](LESSONS.md), and the
newest ledger evidence wins over any older claim. Refresh this file instead of appending to it.

> **Reading the ledger first (the tail rule).** `mem-entries.md` is append-only but its tail
> dates are clock-skewed: the **last-appended** block is dated **2026-11-28 11:45-16:40** (the
> pair-B SMAC fire, the 2.4 RX-mode/table probes, the 5G staging via the two-cycle fix and the
> full-arm fire) while the **newest-dated** entry is **2026-11-29 20:00** and appears earlier in
> the file. Read the tail by **append order for state** (the last block wins - the one exception
> to "newest dated entry wins", made because the tail dates are clock-corrupted); read by date
> only for the campaign narrative. Never reorder or edit the ledger. The campaign record is
> [`opensource/docs/incoming/campaign-summary/README.md`](opensource/docs/incoming/campaign-summary/README.md);
> the independent claim audit is
> [`opensource/docs/incoming/audit/AUDIT.md`](opensource/docs/incoming/audit/AUDIT.md).

## 1. State (verified; latest appended ledger block 2026-11-28 16:40; newest date 2026-11-29 20:00)

- **Bench box.** pair B = our 6.18 image (bench image, not a release); pair A = stock 2.5.24.
  Page golden `0x86807FEF` / state 1 / mask 0 when healthy; a firmware exception needs a
  power-cycle (the SoC reboot does not reset a stuck Wi-Fi chip). The exact pair-B image identity
  is **unreconciled** - candidates are `ae5e28bf` (#1, flashed+validated 2026-11-27),
  `0efcd1f1` (the 2026-11-29 final bake, 6,922,559 B) and "Image B" (SAE hostapd + wpa3 module
  `c7124bb9`, flashed+verified 2026-11-29) - read the flash receipt before the next fire.
  Recovery is physical (RESET-hold + TFTP); the TFTP door is armed only while a man is at the
  bench.
- **The soft cycle (proven 2026-11-28).** `tools/rsh.sh 'sync; sync; reboot -f'` takes the box
  down and it returns to a fresh boot in ~30 s (the forced syscall is needed; the double `sync`
  protects the overlay). It replaces the physical power-cycle for **routine firmware-variant
  test cycles** - not for a failed boot (that recovery is still physical) and not for a stuck
  Wi-Fi chip exception. If the box does not ping back in ~3 minutes, treat it as needing the
  physical recovery. References: `BENCH-FACTS.md` "The soft cycle"; `RUNBOOK.md` "The soft cycle".
- **The F1 is CLOSED (2026-11-29 02:20).** Client frames received by the MAC reach the host as
  D2H `g1 id13` full-frame messages (four in one boot: `len=375`, `total=0x177`, tag `0x5a5a`,
  page `0x86807FEF` golden, mask 0; module `e63ebb62`). Fix chain: the `set_mac_addr` VAP
  identity + the `ctx_create_band` C2 fix + `chan_tx_cali` + the W-PD12C panic-slot zero + the
  mode/state phase.
- **The delivery gate (2026-11-29 17:00/18:30).** The arriving frames died in **our own**
  `rx_parse` channel check (RX-info `+7` = `0x00` on the host-driven AP; the firmware's unset
  per-chip cache). The `rx_chan_check` fix delivers: the parse decodes a real client frame
  (`total=114 ch=6 subtype=0x04`) and hands it to `cfg80211_rx_mgmt` on a boot with the beacon on
  air. **Correction:** the 17:00 reading "`hdr[4]=0xb0` = an AUTH arrived" is **withdrawn** -
  `0xb0` is the transport total-length low byte (176 = 116+60) and the frame control lives at
  payload+`0x30`; the delivered frames are probes (subtype `0x04`) and the unicast auth **never
  arrives** (audit sec. 4).
- **2.4 GHz.** The beacon is real on the beaconing class of boots (the independent host observer
  sees BSS `02:00:68:69:35:01`); the role-0 admission record (`0x02000009`) coexists with it and
  the role-1 record (`0x0200000B`) suppresses it. The client's unicast auth is dropped before the
  host path (Case C; counters `0x00330B11`, producer 17 vs descriptor 11). The pair-B SMAC fire
  (2026-11-28 11:45) wrote both address pairs `0x00000200/0x68693501` + the record + the beacon
  and the auth still timed out. **Correction (2026-11-28 14:00):** the "SMAC hard-MAC comparator"
  reading of the `+0x50` masked write (`0xF3BD027B`; accept-all `0xFFFFFFFF` -> `0xF3FF03FF`) is
  withdrawn - that write is the band-start transient, not an RX gate. The host sets the MAC RX
  mode via the vendor messages g0 id1 key `0x0069` ({mode,band,bw}) and key `0x0073` (state 4;
  our line sent state 1); those post (14:30), the corrected-address RX-mode field reads
  `0x14000809` with bit 26 set (15:45), and the admission hash table is linked+valid (16:20, M1
  exonerated). The remaining 2.4 gate = **M2**: the SMAC-side comparator or the
  create -> band-start -> set_mac ordering.
- **5G - the staging is SOLVED (2026-11-28 16:00, the two-cycle fix).** The original create-first
  order + the key-0x0064 second (bind) cycle, `vap_two_cycle=1` and `ctx_create_band=0`, brings
  `wlan5` AP-ENABLED with G1 = `0x0015E570` (band object bound), G2 = `0x00175A18` (publish word),
  the beacon descriptor staged at `entry1+0x48 = 0x0201D1A8`, the per-link dword `0x00010010`,
  page golden/mask 0. The full-arm fire (16:40) reproduces the staging deterministically and the
  arm registers take the exact armed values by host write (`0x4010C220 = 0x1039`,
  `0x40114548 = 0x6101`, `0x4010E150 = 0x33`, `0x4011480C = 0x5`) - but the 5200 MHz beacon is
  **not observed** on air (the observer NIC reported 0 for both SSIDs, so this is "not observed",
  not a hard negative). The host-reachable 5G emission surface is exhausted: both bands terminate
  at the SMAC (the 2.4 at the unicast admission, the 5G at the descriptor fetch/TBTT).
- **Images.** #1 `ae5e28bf` flashed+validated 2026-11-27; #3 `4cd85b5d` (7,843,840 B)
  host-verified 129/129, **not flashed**; final image `0efcd1f1` (6,922,559 B; rootfs UBI
  `6196232d`, all-patch module `5b587949`) baked 2026-11-29 04:00; Image B (SAE hostapd + wpa3
  module `c7124bb9`) flashed+verified 2026-11-29 08:00. Reconcile pair B before any flash.
- **Upstream (separate track).** Target skeleton/DTS/image recipe and the review-form kernel
  series exist (v1 26 patches / v2 composed 30). **No submission**; the v2 compile gate is
  currently FAIL (the tvsensor insert mis-anchor - `upstream-v4/VERIFY-COMPILE.md`), and the v4
  active-DTS change still owes **one attended boot**. Bench gates are not upstream progress.
- **Docs.** The live page is `STATUS.md` sec. 4, but its "frontier CLOSED" paragraph and its
  SMAC-comparator boundary predate the 2026-11-28 13:30-16:40 block (the cleanup plan P0-2
  replaces them). The lane map is
  [`opensource/docs/incoming/LANE-INDEX.md`](opensource/docs/incoming/LANE-INDEX.md) (navigation
  only). The cleanup register is
  [`opensource/docs/incoming/cleanup/CLEANUP-PLAN.md`](opensource/docs/incoming/cleanup/CLEANUP-PLAN.md);
  the proposed docs patches are in
  [`opensource/docs/incoming/docs-final/DOCS-FIXES.md`](opensource/docs/incoming/docs-final/DOCS-FIXES.md).

## 2. Open items (ranked)

1. **5G last gate.** The staging + arm are proven; the remaining lever is the SMAC's own
   descriptor fetch/TBTT (no host-reachable write left). Re-check with a reliable observer before
   calling the 5200 beacon absent; the staged `entry1+0x48` value is the PASS datum already
   achieved.
2. **2.4 last gate.** M2 - the SMAC-side comparator or the create -> band-start -> set_mac
   ordering. The read-only instrument is `wifi-macadmit-final/PROBES.md` P1-P15 with decision
   rules D1-D5.
3. **The admission/beacon circularity** (role bits) stays the open question if the 2.4 route is
   retried: role `0x0B` admits but suppresses the beacon, role `0x09` keeps the beacon but the
   unicast auth is dropped, and the vendor does both (its ordering is not replicated). Never fire
   the role-1 suppressor variants (H14 / PD14 / PD16). `PD17-ROLERESTORE` is a separate
   arm-gated restore candidate (`wifi-fw-record-apply/`), not a suppressor.
4. **Images.** Reconcile pair B's identity; then the next flash decision (Lead, attended,
   rootfs-only - the kernel slot is unchanged).
5. **Upstream.** Regenerate the v2 0012 fix + re-run the compile gate; the one attended boot of
   the v4 active-DTS change; then the owner decisions (MAINTAINERS/DCO, the curated sync, the
   history purge, the posting).
6. **Docs.** Apply the cleanup plan P0s (STATUS 4, README remnants, EVIDENCE-INDEX EV-285,
   P1-3/P1-6) and this handover; do not edit the append-only ledger.

## 3. Exact next commands

**Every fire is the Lead's, with a human at the bench, the recovery card READY and a read-only
UART capture running. Host-only work needs none of that.**

### A. Session start (every time)
