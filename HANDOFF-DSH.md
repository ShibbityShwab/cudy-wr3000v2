# HANDOFF (DeepSeek Harness) — Cudy WR3000 v2.0 / Hi5622v100 bench campaign

**Written:** 2026-11-29 (host clock; round 189 — the DSH pickup of the round-187 handoff; root `0ff32e5` + this pickup)
**Role of this file:** the pickup brief for a fresh DSH session in this workspace. Say **"resume the
campaign"** and read this file, then `STATUS.md` §4 → `SESSION-HANDOVER.md` §1/§1c/§2 → the newest
appended ledger entries. Everything below is established by committed ledger entries and tool results.
The previous goal object (`goal-4e045beb-…`) does **not** carry into a fresh session; if you want a
persisted goal, create one with the §1 objective as its text.

---

## 1. The goal (unchanged)

Finish the reversal **and** drive the bench chain to a working client association from OUR stack
(our OpenWrt image + clean-room driver + research firmware), on the Cudy WR3000 v2.0 (Hi5671YV200,
Hi5622v100; PCB = luofu v2, **not** the MediaTek WR3000 v1).

## 2. Live bench state (verified 2026-11-29 12:20 host clock, read-only)

- Box on **pair B** with our 6.18.60 research image, **PD26 clean boot** (AP up, one module load,
  no flash/rmmod); the resident UART capture was running at pickup (console heartbeats in the log) and reached its end ~11:52 - it is stopped now, restart it with `tools/uart-capture.sh start` before any attended boot. TFTP recovery
  armed (`recovery.bin` = 2.5.24, md5 `bc40580943e8a9865bb8288d3294f687`), bench link PASS.
- Pair A = stock 2.4.15; root access to the stock is the MQTT channel
  (`tools/box-provision.sh --bdinfo dumps/router-20261108/full/mtd6-bdinfo.bin --host 192.168.10.1
  --cmd '<cmd>'`; the fleet secret is decrypted from the archived dump — never commit it).
- Box `/lib/firmware` overlay is small (≤2-3 variants at once; a PD26 deploy once hit ENOSPC).
- **No device write was made by round 189.** SSH to the stock LAN (192.168.10.1) is unreachable as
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

## 4. Next steps (ranked, fresh context)

0. **(control fire, needs a human)** — the validity control, not a new patch: the armparity line
   **minus the DP block** (`mode_words` D2 + `wheel_arm` F2c, no `timing_word` F2r, no
   `dp_probe/dp_setup/dp_txq_sync`) on PD26/PD21, capture-first, with the
   `wifi-beacon-variance/PROBE-PACK.md` one-boot classifier on the same boot. If it emits, re-add
   the DP block to bisect; if not, the boot-variance/firmware-side model stands. Stage the box
   script from `build/clean-box.sh` (the delta is in the emission-control lane REPORT §4).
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
> on pair B with the PD26 clean boot (AP up, recovery armed, UART capturing); no fire is possible
> without a human at the bench. Round 189 corrected the driver-tree premise (the campaign driver is
> `stockparity/tree`, not the old transport port), closed step (b) (the stock's beacons are
> firmware-generated), and established that the recent 0-frame fires are not a controlled
> reproduction of the on-air boots. Continue with host-only step (c) (the wheel's fire-bitmap
> source) and stage the §4 item-0 control fire; update the notebook after every step.
