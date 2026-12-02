# HANDOFF (DeepSeek Harness) — Cudy WR3000 v2.0 / Hi5622v100 bench campaign

**UPDATED 2026-12-02 15:40 host clock - READ [`SESSION-HANDOVER.md`](SESSION-HANDOVER.md) FIRST:** the current snapshot (round 251: the association frontier; the firmware RX chain decoded end-to-end; the stock-parity fire armed; the F2 shape arm built). Everything below this line is the 2026-11-29/12-01 history.

**Written:** 2026-11-29 19:00 host clock (rounds 189-209: the DSH pickup, the attended fires, the pair-A expeditions, the G18/staged-chain decode, the band-config rung, the recovered emission-era module, the capture-validity correction and **THE CONFIRMED EMISSION**; root HEAD + this handoff)
**UPDATED 2026-12-01 14:00 host clock — READ THIS FIRST:** the emission-era A/B (rounds 183-210)
**never started an AP.** The LINE A rung omitted `vap_start_g0=1`, the stockparity module's
two-cycle validator refused every `start_ap` (-EINVAL), hostapd failed, and no AP existed on those
boots — so "the complete emission-era configuration is silent on both firmware images" is a
**false negative** and is withdrawn. The fix is applied and tracked (`build/lineA-box.sh` now runs
the full emission-proven 89-param line, asserts `AP_START=OK/FAILED`, and records the boot class by
read-only devmem; `build/assoc-final-fire-lineA.sh` prints a `RUN VERDICT`). The corrected A/B is
**armed and awaits one human-attended cold boot**. Evidence:
`build/linux-kbuild/waves/round210-lineA-aprefused/`; tracked record: lane
`wifi-emission-control` REPORT.md §235, `STATUS.md` §0, ledger 1,570.
**UPDATED AGAIN 2026-12-01 17:00 host clock - THE CORRECTION IS HARDWARE-CONFIRMED AND THE A/B'S
FIRST VALID A-SIDE IS POSITIVE (round 212):** the round-211 fixed rung fired on a fresh cold boot
(`AP_START=OK`, boot **CLASS C**) and the AP was **ON AIR** - `cudy-ap-test` ch 6 at -29..-35 dBm
on 5 consecutive host scans, a bounded **~11 s start burst**, then silence. The round-210 "silent
on both firmware images" false negative is refuted on hardware; the residual is **emission
continuity**. Evidence `build/linux-kbuild/waves/round211-lineA-fixed-fire/` (ROUND.md); lane
REPORT §236; ledger 1,571.
**Role of this file:** the pickup brief for a fresh DSH session in this workspace. Say **"resume the
campaign"** and read this file, then `STATUS.md` §0/§4 → `SESSION-HANDOVER.md` top → the newest
appended ledger entries. Everything below is established by committed ledger entries and tool results.
The previous goal object (`goal-4e045beb-…`) does **not** carry into a fresh session; if you want a
persisted goal, create one with the §1 objective as its text.

---

## 1. The goal (updated 2026-12-01 18:40; milestone 1 reached in round 212)

**Persisted goal object:** created 2026-12-01 (this session) - the agent's continuation objective
is: drive the bench campaign from the round-212 milestone to **sustained emission and a real
client association from OUR stack**, host-side first, every claim tied to evidence, notebook
current and published, fires human-attended.

**Long-term goal:** finish the reversal **and** drive the bench chain to a working client
association from OUR stack (our OpenWrt image + clean-room driver + research firmware), on the
Cudy WR3000 v2.0 (Hi5671YV200, Hi5622v100; PCB = luofu v2, **not** the MediaTek WR3000 v1).

**Milestones:**
1. **[DONE 2026-12-01, round 212]** The corrected LINE A rung starts a real AP on a class-C cold
   boot and it **radiates** (`AP_START=OK`, CLASS C, `cudy-ap-test` ch 6 at -29..-35 dBm on 5
   consecutive scans) - the round-210 false negative is refuted on hardware. Lane §236.
2. **[NEXT]** Emission **continuity**: why the burst stops after ~11 s; stage and fire the sustain
   arm (the bounded driver mgmt-TX burst, `allow_frames`/`frame_gap_ms` + a periodic keep-alive;
   the SMAC beacon-update/TRX/descriptor gates as the firmware-side candidates), and pin the burst
   stop with a finer measurement (UART OAM ids / monitor-mode capture).
3. Then a real **client association** on an emitting boot (the client stack is already validated;
   it was gated on the AP being reliably on air).
4. Record every step in `STATUS.md` + the lane + the ledger; publish (push) each session.

## 2. Live bench state (2026-11-29 12:27 host clock, after the attended fires)

- Box on **pair B** with our 6.18.60 research image, round-218 PD29 boot (the PD16+PD28 firmware
  sha `b2805d36`, the DP/TXQ block + the slot-zero write, module `hi5622_wifi_mask.ko` sha
  b3c5d423, AP up with the per-AC queues loaded, nothing on air); pair A = stock 2.4.15. TFTP
  recovery armed (`recovery.bin` = 2.5.24, md5 `bc40580943e8a9865bb8288d3294f687`), bench link
  PASS. **The host monitor capture is blind** (EV-362) - air evidence is the wrapper's managed-mode
  scan loop. **The emission chain is complete up to the MAC hard-MAC TBTT fetch (EV-380/381/382);
  the goal is BLOCKED on that silicon-internal path.**
- Pair A = stock 2.4.15; root access to the stock is the MQTT channel
  (`tools/box-provision.sh --bdinfo dumps/router-20261108/full/mtd6-bdinfo.bin --host 192.168.10.1
  --cmd '<cmd>'`; the fleet secret is decrypted from the archived dump — never commit it).
- Box `/lib/firmware` overlay is small (≤2-3 variants at once; a PD26 deploy once hit ENOSPC).
- **Rounds 190/190b were attended fires:** one soft cycle + one module load each, no flash, no
  rmmod; the box is left on the 190b boot. SSH to the stock LAN (192.168.10.1) is unreachable as
  recorded; the box itself is up on our image at 192.168.1.1 (br-lan).

## 3. What round 189 (the pickup) corrected or closed

1. **The driver-tree premise is corrected.** The campaign driver that is actually deployed is the
   **`stockparity/tree` lineage**: the box's `hi5622_wifi_mask.ko` (sha prefix `a47a4745`) is
   byte-identical to `stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko` (full sha256
   `a47a4745…3b5f5c`, 507,140 B), built by `stockparity/tools/build.sh` from `stockparity/tree`
   (61 CC, 89 params). That tree **has** the cfg80211 AP-start / beacon-template path. Rounds
   185/186's tree (`wifi-driver-port-work/driver/`) is the Nov-22 **transport-only** port
   (`hi5622_hdpp_drv.ko`, no `start_ap`), so "our driver has no beacon code" is true only of the
   wrong tree. EV-346/EV-347 → superseded by **EV-350**.
2. **Handoff step (b) is closed: the stock's beacons are firmware-generated.** The unstripped
   vendor 5.10 driver's AP start is
   `wal_cfg80211_start_ap` → `wal_cfg80211_start_ap_write_msg`: `memcpy_s(..., 156)` (the key-0x0127
   AP-config body: interval/DTIM/template, built from the cfg80211 head/tail IEs by
   `wal_cfg80211_fill_beacon_param`) → `wal_send_cfg_event(...,1,160,...)` (an H2D g0-id1 config
   event) → `wal_start_vap` (0x0065). It has **no host beacon TX path** (no `*beacon*_get/_xmit/_tx`
   symbols; the xmit symbols are the data-plane family). The stock H2D census carries the same
   0x0127 156-B body, and our own on-air proof (rounds 63-65: sub-3 ran, 15/15 captured frames with
   our BSSID, driver had no beacon TX; host-posted probe responses did not radiate) confirms the
   firmware transmits. **EV-351.** => the firmware-wheel-only model is the right target.
3. **The recent 0-frame fires are not a controlled reproduction of the on-air boots.** The
   emission-proven line (rounds 63-65 / the round-89 burst) = apmlme 89-param line +
   `vap_two_cycle=1` + `D2` (`mode_words`) + `F2c` (`wheel_arm`), `FIRMWARE.PD13R` (= PD4), with **no
   `F2r`** and **no DP block**. The tracked `clean-box.sh` line dropped `D2`/`F2c`, adds the
   `dp_probe/dp_setup/dp_txq_sync` block, and runs PD21/PD26 firmware; module `a47a4745` vs the lost
   emission-era `8a3afdcd`. Round 113 re-ran the emission-proven line (old module + PD13R + D2 + F2c,
   no F2r) and got 0 frames, so the drift is a **confound to exclude**, not a proven cause — the DP
   block is the one never-A/B'd difference. **Do not add `stock_parity=1` to the two-cycle line**
   (the validator refuses the combination by design; the two-cycle rung is the route with the on-air
   proof). **EV-352.** Full evidence + repro commands: `opensource/docs/incoming/wifi-emission-control/`.
4. (Unchanged from the previous session, for context) PD21-MACSTAY works (band-0 MAC stays enabled
   at rest, stock state) but does not restore emission; F2r was corrupting the TBTT word; the
   round-89 emitting module artifact is gone; the delivered pair-A/stock differential corrected the
   F1/F2 SMAC-lever theory; the tracked `fw_macstay_patch.py` re-builds PD21/PD26 (`--selftest` PASS).
5. **The stock's own H2D key census (round 189b): the stock AP bring-up never sends `0x0242` or
   `0x0006`** (our green_ap / bcn-interval workaround extras). The stock-exact AP start is `0x0000`
   36/8, `0x0005` 64/36, `0x0069` 32/4 (`0a0002c3`), `0x0073`, `0x0124` 32/4 (`00010600`), `0x0127`
   184/156, `0x015d` 32/4, `0x0065` 40/12 (`010a0002 740c06c0 00000000`) plus
   `0x003c`/`0x03e4`/`0x01cf`/`0x0052`/`0x000b`/`0x07e8`. So the variance lane's M1 "stock AP start
   ends with green_ap (0x0242)" is corrected, and the `0x0242` sub-command 7/8 wheel-count path
   (`state[5]/state[6]`) is closed as a dead end — the counts come from the boot/default path.
   **EV-353**, lane §6 (parser in §6.3).
6. **The attended control fires (rounds 190/190b, both VALID captures): the control line and the
   corrected stock SMAC word do NOT emit.** Round 190 = the emission-proven line minus the DP block
   (89 params + `vap_two_cycle=1` + `D2`+`F2c`, no `F2r`, no `dp_*`, `FW=PD26-BASEMACSTAY`): AP VAP
   UP FSM 3->1, band0 arm en=0xF start=0x5 trx=0x40, F2c applied (state[0xb]->0x00); 90 s ch6
   capture VALID (journal-verified monitor), **0 frames**; classifier **CLASS C** (per-link state
   EXISTS, bound VAP, MAC start 2, band0 enable 0xF, run bit1, TRX 0x40); arm sampler slot_arm
   0.4%, BOTH=0, s60=300; per-AC queue 0.1%. Round 190b adds the corrected stock SMAC `+0x114` word
   `0x00000100` (`+0x116=0x00`) at `0x401D6594` after AP start: VALID capture, 0 frames, class C,
   s60=326; the post-run entry re-reads `0x00190100` => **the CPU0 beacon staging re-stamps
   `+0x116=0x19`; it is not a host-settable gate**. **Correction:** round 183's `--ack1` wrote
   `0x00010100` (sets `+0x116=0x01`, leaves the boot-default `+0x115=1`), so the "+0x115" hypothesis
   was never actually tested; the stock's word is `0x00000100` and 190b tested it. **EV-354/355**,
   lane §7, `build/linux-kbuild/waves/round190*-fire/`.
7. **The pair-A expedition + the stock-route fires (round 191, ATTENDED): the beaconing stock's CPU0
   sub-3 builder NEVER RAN (s60=0, state1=0, state4=0xFF, state8=0) - its beacons are MAC hardware
   descriptor/TBTT repeats; its device state (band0 enable 0xF, start 0x5, timing 0x4652D013, arm
   0x10290D5C) and per-link `+0x6C4/+0x6C6=16/1` match ours, and its SMAC `+0x116` is stamped live
   (0x00 then 0x1F). Our stack **reproduces the stock's exact device + idle CPU0 state** with
   `stock_parity=1` (no two-cycle, no host levers) and `band_start=0`, and still radiates **0
   frames** on a valid capture; the non-stock `0x0242` band_start (which the stock census never
   sends) flips the state machine active (state1=2/state4=0). => **the residual is the payload
   CONTENTS (the key-0x0127 156-B AP-config/beacon-template body) and/or the vendor keys our ladder
   never sends** (0x003c/0x03e4/0x01cf/0x0052/0x000b/0x07e8/0x07d9/0x00f7/0x0078/0x011e). **EV-356/357**,
   lane §8, `build/stock-diff/20261129-pairA-fpack-reads.txt`, `build/linux-kbuild/waves/round191*-fire/`.
8. **The key-0x0127 156-B body byte-diff (round 192, host-only): NO emission delta.** The stock's
   five captured bodies and our builder's body match in layout/interval/DTIM/mode/start/MDID; the
   byte differences are the AP security config (stock WPA2 `privacy=1`+RSN vs our open AP
   `privacy=0`, both IE slots empty) and the `0x89/0x8B/0x8C/0x8D` flags the stock capture itself
   varies on - and our on-air proofs used the same open AP. The one field-rule delta is `[0x8B]`
   (stock copies HT bit6 for 2.4; our builder gates on `band!=0`) whose value depends on our HT IE.
   **Correction to `wifi-stock-diff` T4:** the only interval-100 body is the **5G** AP config, not
   the 2.4 start. The missing keys (0x01CF/0x03E4/0x000B/0x0052/0x003C) are already decoded as
   channel/BW/MIB glue ("not activation candidates"); the 0x0006 interval re-stage is already in
   our ladder. **The sharpest remaining difference: the 0x0127 G18 D2H wait times out (`out0=0`) -
   the firmware never acks the AP-config message.** **EV-358**, lane §9.
9. **The G18 decode + the staged-chain comparison (round 193).** (a) The 0x0127 G18 D2H timeout is
   a **frame-format artifact**, not a firmware stall: the ack is the vendor's config-syn D2H event
   (`hmac_event_config_syn`), keyed by a 64-bit response-object address from the vendor `hcc_msg`
   allocation (`wal_alloc_cfg_event` -> `hcc_msg_alloc`) that our raw clean-room HCC frames do not
   carry; the AP-config worker still runs (G15c `band+0xDB8=0x64`). Do not chase it. (b) An attended
   pair-A read shows the **staged beacon chain is identical** on the beaconing stock and our failing
   boot: SMAC entry `+0x48` (same role), record `+0x00..+0x1C`, record `+0xB4`/`+0xB8` (descriptor
   dev addr / len 0x10), and the 92-B descriptor content (`0xE4, 0xFFFFFFFF x3, 0`) - the stock
   beacons with the same pattern. **Every readable firmware state now matches a beaconing stock.**
   Next rung: implement the stock's five missing band-config messages (`0x01CF` `{band,bw}`, `0x03E4`
   `{band,bw,ch,0}`, `0x000B` `{01}`, `0x0052` `{ch}`, `0x003C` `{01,0,0,0}`) in the stock order and
   fire. **EV-359/360**, lane §10/§11.
10. **Round 194 (ATTENDED): the band-config rung + the recovered emission-era module + the
   capture-validity correction.** (a) The vendor's five missing AP-start band-config messages
   (`0x01CF`/`0x03E4`/`0x000B`/`0x0052`/`0x003C`) are implemented in the stock-parity plan (build
   61 CC/0 warnings/89 params, KAT 116/0) and fired with the stock bodies; 0 frames. (b) The
   stock-base PD4 firmware on the stock route: 0 frames. (c) **The "lost" emission-era module was
   found on the box** (`/lib/modules/6.18.60/hi5622_wifi.ko` = sha `8a3afdcd…`, 506,144 B, 89
   params, `mode_words`/`wheel_arm`, no `timing_word`/`smac_mask`), preserved to
   `/home/shibbityshwab/stockparity/artifacts/recovered/`; fired with the emission-proven line
   (apmlme 67-param + two-cycle + `D2`+`F2c`, no F2r/DP, PD13R): 0 frames. (d) The stock-calibrated
   chip state (full stock boot, soft switch, no power cycle) + emission config: 0 frames. (e)
   **CAPTURE-VALIDITY CORRECTION: the host monitor capture is blind** - on busy ch1 both the
   sniffer and a raw AF_PACKET socket got 0 packets in 10-12 s while `iw scan` sees the neighbour;
   the recent "0 frames" verdicts are invalid as air evidence; the valid instrument is a
   **managed-mode `iw scan` for the AP's SSID/BSSID**, which shows no bench-ap on the round-198
   boot. **EV-361/362**, lane §12.
11. **Round 195 (ATTENDED): THE AP RADIATES - the start burst is confirmed with the valid scan
   instrument.** The wrapper's air check is rebuilt (busy-ch1 monitor self-test -> managed-mode scan
   loop -> client connect -> box RX log). The control config and the stock route each put
   `bench-ap`/`02:00:68:69:35:01` on ch6 (-37 dBm, 100 TU) for ~40-50 s after AP-up (6/22 scans),
   then the emission stops; the box log shows only 2 probe responses, so the sustained sightings are
   the firmware beacons. **The emission was there; the blind monitor hid it.** Next rung: SUSTAIN the
   beacon - the beaconing stock sends periodic host traffic our driver omits (`g0 id29` EDCA ~2/s,
   `0x00D8` x39, `0x07E8` x9, `0x0073` x11, repeated `0x0127` re-posts over ~55 s); add a periodic
   host keepalive after the AP start, fire, and confirm with the scan. Then the client association.
   **EV-363/364**, lane §13.
12. **Round 196 (ATTENDED): the keepalive rung + the stop characterized.** The `apcfg_repost` sysfs
   keepalive (the driver caches the start_ap key-0x0127 wire and re-posts it in the vendor
   change_beacon shape every 3 s) posted 32 accepted frames but did **not** extend the emission; a
   **minimal-instrumentation** fire (identical line/ladder/AP start/D2+F2c, no samplers/classifier;
   valid boot) still stops at the same **~35-40 s** window. No `stop_ap`/AP-DOWN/teardown in the
   box log, hostapd alive, reposts accepted after the stop => the firmware/MAC beacon engine stops
   repeating. Next leads: (a) boot-variance sample; (b) the stock's periodic `g0 id29` EDCA (72-B
   direct message) / `0x00D8` MIB keepalive; (c) the SMAC descriptor-refresh lifecycle.
   **EV-365/366**, lane §14.
13. **Round 197 (ATTENDED): the D2H ring-full stall + the exception mask.** The variance sample #1
   (per-scan totals: later scans see 9-10 neighbours while bench-ap=0) confirms the ~35-40 s stop is
   real; the EDCA-opt keepalive (9 committed g0 id29 frames) does not extend it. D2H: a stalled boot
   shows `nodes=64 frames=64`, producer stopped, `cons(+0x1c)=0`; the implemented continuous
   consumer advance (`rd_advance_consumer()`, `rd_ab_write=1`) ran 16,499 +0x1C writes, **all
   readbacks 0** -> the +0x1C consumer is engine-authored; the vendor's ETE DMA engine (normal
   writer) is idle in our boot and must be started for the D2H stream to resume. New lead: the boot
   is **not golden** - mask `CA 0x00040008 = 0x04000010` (firmware exception recorded) while the
   handshake page is golden. Next: ETE engine programming (lanes `wifi-d2h-direct`/transport), the
   mask-bit decode vs a stock boot, then the per-message response wait (G18) and the beacon sustain.
   **EV-367/368**, lane §15.
14. **Round 198 (ATTENDED + host-only): the D2H mailbox drain verified; the residual is the ETE
   engine.** `hcc_status`: `d2h[words=35 last=0x4 drop=0 stop=0 need_dr=34]` - the core's
   `hcc_core_d2h_poll()` already implements the vendor contract (ack/drain/rearm/dispatch), so the
   stall is not the mailbox. The DR rings fill at depth 32 (`nodes=64`) and the A-side `+0x1C`
   consumer never advances (engine-authored; host writes ignored - EV-367). Our driver allocates
   the ring node arrays/buffers and programs the A side; the vendor's `pcie_ete_init` also arms the
   **B side** + the channel enable sequence ([U] in the port lane). The vendor 2.4.15 `plat.ko` is
   symbolised locally: `pcie_ete_init` 0x7820, `rings_init` 0x7680, `src_ring` 0x7068, `dst_ring`
   0x727c, `chn_res` 0x7490, `intr_init` 0x7528, `sending_trigger` 0x13f90. Next: disassemble,
   diff vs `ete.c`'s `hi5622_ete_ring_init()`, port the missing writes, fire the engine-start test.
   **EV-369**, lane §16.
15. **Round 199 (ATTENDED + host-only): the vendor ETE engine decoded; the arm matches; the engine
   still idles.** `pcie_ete_chn_enable` = `*(u32*)ch |= 1`; `pcie_ete_dr_reg_init` programs group B
   (`+0x30`/`+0x34`/`+0x38`); `pcie_ete_chn_res` RMWs the ETE global `+0x2E8` (`& 0xfffffc20`);
   `pcie_ete_init` writes no device registers itself; `pcie_ete_sending_trigger` publishes
   `+0x38`. Our arm already programs SR group A + DR group B with readbacks OK (7/7); the firmware
   sets the enable (0x1); the automatic DR free-index republish (32 slots) did not restart the
   engine - the **A consumer `+0x1C` never moves**. Next decode: `pcie_ete_sr_reg_init` 0x14a48
   (`+0x08` ctrl / `+0x48`), `pcie_ete_intr_init` 0x7528 (completion interrupt enable - the vendor
   D2H flow is interrupt-driven), `pcie_ete_chn_res` `+0x2E8` (the engine arm/start?), the exact
   `pcie_ete_init_dst_ring` 0x727c sequence. **EV-370**, lane §17.
16. **Round 200 (ATTENDED): the vendor multi-instance ETE remap enable implemented + verified, still
   not the engine gate.** `shuangta_pcie_enable_remap` = **CA 0x4003A200 = 1** (boot-kick probe
   step 4) is now in `hcc_arm_rings()` in the vendor order; the fire log shows
   `ETE remap enable ... readback=0x00000001` (sticks), but the D2H still stalls at nodes=64 and the
   scan window is unchanged (6/22). `pcie_ete_sr_reg_init` adds the SR `+0x08` ctrl (bits 0..2 =
   the config byte[5]&7) - our last static delta; `pcie_ete_intr_init` only masks interrupts.
   **Next (decisive): the stock-vs-ours ETE register comparison** - add a read-only `ete_dump`
   attr (global +0x00/+0x04/+0x08/+0x200/+0x2E8 + each channel's `+0x00`/`+0x08`/`+0x10..+0x1C`/
   `+0x30..+0x3C`/`+0x48`), read the same on the beaconing stock via the pair-A devmem, diff.
   **EV-371**, lane §18.
17. **Round 201 (ATTENDED): the ETE static delta closed; the emission-era config under the scan.**
   The stock-vs-ours ETE devmem comparison is impossible (0xFFFFFFFF on both; only the driver's
   BAR0 ioremap reaches the block - the new read-only `ete_dump` attr gives our side). The vendor
   `g_st_chn_cfg_arry` has the same seven channel offsets/depth and the group-A **ctrl byte 0** ->
   our arm is byte-identical to the vendor's ring init; no remaining static delta. The recovered
   emission-era module (`8a3afdcd`) + PD13R + the apmlme line + `D2`/`F2c` fired under the scan:
   **5/22 sightings over the same ~35-45 s window** -> every configuration emits the same start
   burst and stops (the "lost emission" question is closed). Next: the **ETE completion/credit
   path** - the engine copied 16 frames (fill `+0x3c=0x10`) then stopped with the A consumer at 0;
   the vendor D2H flow is interrupt-driven (`pcie_ete_transfer_done_handle` 0x8730 ->
   `pcie_ete_d2h_isr_handle(chip,0,0x1f)`, intr block CA 0x40039508). Disassemble the ISR/intr
   helper for the per-transfer ack writes, implement the ack in the direct-reader path, re-test the
   D2H stream. **EV-372/373**, lane §19.
18. **Round 202 (ATTENDED): the first complete ETE register readout - the engine path is not the
   D2H route.** The new `ete_dump` attr (global + every SR/DR channel + the intr block) and the
   `ete_intr_ack` poke show: **SR0 (H2D) alive** (A producer/consumer 0x15/0x15; the firmware
   consumed 21 nodes), **every DR (D2H) channel A producer/consumer = 0** while the direct reader
   sees 64 frames tracked by the firmware shadow -> the firmware's deposits **bypass the ETE
   engine**; the intr status reads 0 (nothing to ack). **The ETE-engine direction is closed**;
   the D2H stall is a firmware-side shadow-ring-full condition. The primary emission lead returns
   to the **SMAC / MAC per-slot descriptor/TTBT path**. **EV-374**, lane §20.
19. **Round 203 (ATTENDED): the SMAC gates read-safe/write-closed; the periodic keep-alives
   negative; the host-writable lever set is exhausted.** The 2.4 gates read via the DTCM window
   (SMAC DTCM = BAR0 0x1C0000..0x1D7FFF): `entry0+0x48 = 0x0201D1A8` (staged; identical to the
   stock's F1 read), `entry0+0x116 = 0x19`, `band0ctx+0xEE = 0` (also 0 on the stock). The SMAC
   DTCM write path is closed by the campaign's own F2 fault (2026-11-28 22:00: the same gate bytes
   faulted the chip). The F2c wheel re-arm (41 writes) and the F2b+F2c+D2 keep-alive (arm bit
   verifiably held 64.8% of samples) both leave the window unchanged (~35-40 s). **Every
   host-writable lever now gives the same start burst.** Next: (a) the **stock-vs-ours MAC-hardware
   counter comparison** during the window; (b) the **physical stock-boot + real-client test** (a
   human's step). **EV-375/376**, lane §21.
20. **Round 204 (ATTENDED): the 20 ms wheel_ka timer is negative; the SMAC beacon-resume path is
   firmware-internal.** A driver timer (`wheel_ka` poke) re-clears state[0xb] every 20 ms: the fire
   ran **1,830 re-clears** (ticks 1/501/1501, stop at 1830) with the wheel live - the emission
   window is unchanged (~30-45 s). The SMAC beacon-resume message cannot be posted by the host (the
   only writers are four SMAC message processors invoked with a firmware-internal message - the 5G
   TX-scheduler T9); the gate words are open on our stack (`0x40101220 = 0xB`, `0x40101208 = 0`)
   and the same on the stock. **Second independent confirmation that the residual is outside the
   host-writable machine.** Next moves are external: a physical stock+client session; ROM/JTAG; or
   a research-firmware change (patch the SMAC init to set its own gate from reset - a blob
   modification). **EV-377/378**, lane §22.
21. **Round 205 (ATTENDED): the PD27 research-firmware SMAC-gate patch - the init-site store is
   overridden.** PD27 = PD26 + one SMAC byte (the SMAC init's `movs r4,#0` -> `#1` so its own
   `strb r4,[bandctx+0xEE]` stores 1 from reset; sha `edefbcd0`), verified and fired: clean boot
   (class C) but the emission window is unchanged (4/22); the post-boot DTCM read shows the `+0xEE`
   byte (0x401D199E) is **0 in both boots** - the init-site store is overridden by the later
   runtime writers (ITCM 0x32C4/0x337A/0x3390/0x3452). **Next in-reach: PD28** - patch the SMAC
   pre-TX handler's **branch condition** (`u8[bandctx+0xEE]==1` at ITCM 0x5022..0x5030, the branch
   to the 0x5346 beacon block) so the beacon branch opens regardless of the byte's writer race
   (host-only design + one attended fire). **EV-379**, lane §23.
22. **Rounds 206-207 (ATTENDED): PD28 activates the SMAC beacon builder; the last gate is the MAC
   TX drain.** PD28 = the SMAC pre-TX gate's expected value `movs r0,#1 -> #0` (ITCM 0x4FCC, file
   0x0DCB90, sha `7a17ff6b`): the SMAC's beacon-build path submits frames into the per-AC queues -
   the occupancy jumps from all-zero to **96.6% (q4=2/q8=1)**, the first queue work any fire has
   shown. The frames are not drained (0/22 on air). The DP/TXQ block (probe_ok=1 setup_done=1
   txq_sent=1 mac_regs=14 table_entries=8) and the full PD29 (PD16 chain-A+record + the PD28 byte
   + the slot-zero write, sha `b2805d36`) leave the queues loaded (89.2%) and the AP 0/22. **The
   single remaining gate is the MAC's hard-MAC TX-engine drain** (the macair lane's TX work path).
   **EV-380/381**, lane §24/§25.
23. **Round 208: the emission chain is complete up to the MAC's hard-MAC TBTT fetch; the goal is
   BLOCKED.** Chain evidence: host AP start -> the CPU0 start burst -> PD28 SMAC build+queue
   (89-96%) -> the DP/TXQ config (setup_done=1) -> the per-slot arm held (64.8%) + the per-link
   state/TRX/run words healthy -> **the hard-MAC TBTT/descriptor fetch never transmits (0/22 on
   air)**. The macair lane: "what makes air is not firmware code". Every host-writable lever
   (rounds 203-207) and the PD27/PD28/PD29 firmware patches are tested; the stock-vs-ours
   host-readable gates are identical. Remaining paths: (a) a physical stock-boot + real-client
   session (a human step), (b) ROM/JTAG-level access, (c) a hard-MAC descriptor-fetch
   breakthrough. **EV-380/381/382**, lane §24-§26.

## 4. Next steps (ranked, fresh context)

0. **THE GOAL IS BLOCKED: the emission chain is complete up to the MAC's hard-MAC TBTT/descriptor
   fetch, which never transmits (0/22 on air) - a silicon-internal path not addressable from the
   host.** Every host-writable lever and the PD27/PD28/PD29 firmware patches are tested; the
   stock-vs-ours host-readable gates are identical; the SMAC beacon builder now builds and queues
   (PD28). Remaining paths are outside the host-writable/software-reachable machine: (a) a physical
   stock-boot + real-client session (a human step at the bench), (b) ROM/JTAG-level access, (c) a
   hard-MAC descriptor-fetch breakthrough. The evidence and reproducible fires are committed (lane
   §24-§26, EV-380/381/382).
1. **(a) the two-route firmware-state differential** — compare the firmware wheel/beacon state left
   by the **two-cycle** AP start (the emitting route) vs the **stock-parity** AP start (the
   stock-exact route; built, fired once per EV-291 without an on-air proof), on the fields rounds
   173-183 already read (SMAC entry `ctx[0x29]`, `+0x115`, `+0x48`; slot `+0x14` arm bit, `+0x8C4`
   TBTT; band-0 enable/start). The two-cycle bind forces `u32[ctx+0x4B0] != 0` as a workaround; a
   wheel-state artifact unique to one route is the differential. **Needs the bench (human).**
2. **(c) the wheel's fire-bitmap / descriptor front** — the primary **host-only** front: what arms the
   SMAC hardware fire bitmap (slot timer vs channel expiry), why no bit is set after the AP-start
   window, and (new) whether the armed per-slot descriptor + `[slot+0x8c4]` TBTT is what actually
   repeats the beacon on the stock (the stock's wheel counts come from the boot/default path; the
   `0x0242` count path is closed). Starting points: `wifi-beacon-driver-id` (common timer → ISR CA
   0xAEB80 → band state machine CA 0x4C6DC → deadline wheel), `wifi-fw-macair`, `wifi-fw-wheel`
   (T4/T5/T7/T9: the budget `state[7] > state[8]`, the drive block, the sub-3 arm/TBTT writes),
   `wifi-5g-tbtt`, and the rounds 177/178/180 decodes of CA 0x405C8 (channel arm), CA 0x4B120
   (insert), CA 0x46938 (expiry walk).
3. **The admission test** with a known-good 2.4 GHz client, once a beacon is on air.
4. Upstream track (separate): the v2 compile gate and the v4 active-DTS attended boot.

## 5. Instruments (all staged, all validated)

- Fire wrapper: `build/bench-armparity-fire.sh` (attended only; `--fw PD10|PD20B|PD20|PD20-ARMKEEP|PD21-MACSTAY|PD22…|PD26-BASEMACSTAY`,
  `--levers`, `--ctx29`, `--clean`, `--ack1`); box lines `build/armparity-box.sh` (has
  D2+F2r+F2c) and `build/clean-box.sh` (no host levers); samplers `build/arm-sample.sh`,
  `build/q-sample.sh`; writer/reader `tftp/bar0write3min`, `tftp/bar0read3` (on the box).
- Firmware definitions: TRACKED `opensource/docs/incoming/wifi-fw-arm-parity/tools/fw_macstay_patch.py`
  (`--selftest` re-verifies the bases+sites and rebuilds PD21-MACSTAY sha `7b3025c2…` and
  PD26-BASEMACSTAY sha `756e697a…`; `--build` writes locally — vendor bytes never committed).
- Driver build: `stockparity/tools/build.sh` (61 CC, 89 params; never plain-strip);
  `stockparity/tree` is the campaign driver. `wifi-driver-port-work` is the obsolete transport port.
- Lanes: `opensource/docs/incoming/wifi-emission-control/` (this pickup), `wifi-beacon-variance/`
  (classifier + beaconvar2g), `wifi-stock-diff/` + `wifi-stock-parity/` (the stock H2D census and
  the `stock_parity` rung), `wifi-fw-arm-parity/`, `wifi-beacon-driver-id/`, `wifi-fw-macair/`.
- Stock H2D census: `build/wifi-stock-h2d-census/h2d-stock.log` (1,129 records); vendor driver
  reference `recovery-extract/lib/hisilicon/ko/hi5622v100_wifi.ko` (unstripped, 3,581,748 B,
  sha256 `22fa789a…c7d2`); pre-made disassembly `build/wifi-f1/hi5622v100_wifi.dis`.
- The image tree `openwrt-lab-upstream-dts` carries the session's fixes in its `files/` overlay;
  its rebuild still fails at `target/linux` (see `build/image-update/IMAGE-UPDATE.md`).

## 6. Hard rules (unchanged — do not break)

- Every fire is **human-attended** with the **recovery door armed** (`tools/recovery-card.sh --arm`)
  and a **read-only UART capture** (`tools/uart-capture.sh`; UART is never writable). No rmmod, one
  module load per boot, no blind flash.
- Without a human present: host-only work (lane reads, driver/vendor-source comparison,
  register/lever analysis, notebook updates). **No human = no fire.**
- Keep the notebook committed and honest after every step: ledger entry, `STATUS.md` §4,
  `SESSION-HANDOVER.md`, `EVIDENCE-INDEX.md`; `tools/check-repo.sh` PASS, tree clean, no vendor bytes
  or secrets in tracked text (live values from gitignored `.omo-secrets/`).
- Start every round from live checks (`tools/session-brief.sh`, `STATUS.md`, bench-link/recovery
  state), never from memory.

## 7. Resume prompt

> resume the campaign
>
> Read `HANDOFF-DSH.md`, `STATUS.md` §4 and the newest appended ledger entries first. The bench is
> on pair B with the round-191b stock-route boot (AP up, recovery armed, UART capture stopped -
> restart it); no fire is possible
> without a human at the bench. Round 189 corrected the driver-tree premise (the campaign driver is
> `stockparity/tree`, not the old transport port), closed step (b) (the stock's beacons are
> firmware-generated), and established that the recent 0-frame fires are not a controlled
> reproduction of the on-air boots. Rounds 190/190b followed: the control line and the corrected
> stock SMAC word both gave valid-capture class-C negatives (the SMAC +0x116 byte is firmware
> re-stamped); the pair-A expedition showed the beaconing stock's CPU0 wheel never runs, and the
> stock-route fires reproduced the stock's exact device + idle CPU0 state yet still radiated
> nothing. The 0x0127 body byte-diff (round 192) shows no emission delta (the bodies match; the
> differences are the AP's security config and the [U] flag bytes), and the missing keys are
> already decoded as channel/BW/MIB glue. The sharpest remaining difference is the 0x0127 G18 D2H
> wait timing out (out0=0). Continue host-only: read our AP's HT IE bit6 and trace the 0x0127
> worker completion / the missing D2H response; update the notebook after every step.

---

## OVERNIGHT 2026-11-29/30 (rounds 26-35, host-only): the mgmt-TX last mile decoded + the morning package

* **The decode chain:** the g0-id6 firmware handler (CA 0x601FC, force-decompiled with the new
  `tools/ghidra/ForceFunc.java`) -> the VAP lookup by `hdr[3]` (`FUN_000fe578(0, id)` over the
  runtime global `DAT_000943c8` = `0x00170E28`; its id-0 VAP array = ZERO) -> the `0x972` drop ->
  the client's AUTH_TIMED_OUT. The completion is the `0x01F3` config-syn event (the DMAC's TX
  status; the vendor's `hmac_mgmt_tx_event_status` relays it as the host-internal g2 id13).
* **The fix staged:** the `vap_array_fix` attribute (the accepted firmware-RAM write class, the
  `m4b_gate`/double-setmac helper) reads the global and writes the id-0 entry (the VAP pointer
  `0x01010F18`); the module `/tmp/assoc-build/hi5622_wifi.ko` (1,444,920 B, sha `9fe5cba6...`)
  also logs the `0x01F3` event as the decision line.
* **The morning:** `opensource/docs/incoming/wifi-emission-control/MORNING-CHECKLIST.md` is the
  package (Fire 1 = the vap_array_fix mode 1 + a cold cycle; Fire 2 = the direct form; the
  beaconvar2g/m4b_gate variants). Expected: the `vap_array_fix` readback (entry -> 0x01010f18) and
  the `0x01F3` line (the frame reached the DMAC); then the client's association.
* **Records:** lane §45-§53, EV-391/392, ledger 1,386, the commits through `fb0d051`/`5586160`.
