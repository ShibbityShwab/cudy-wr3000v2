# HANDOFF (DeepSeek Harness) — Cudy WR3000 v2.0 / Hi5622v100 bench campaign

**Written:** 2026-11-29 (session close, ledger 1,335, root `a5e17f9` + this handoff)
**To resume:** start a fresh DSH session in this workspace and say **"resume the goal"** (the goal object
is `goal-4e045beb-a678-4da5-8192-7abec956f7f5`; it was last marked `blocked` on context exhaustion —
`update_goal action=resume` re-arms it).
**Read after this file:** `STATUS.md` §4 → `SESSION-HANDOVER.md` §1/§1b → ledger rounds 173-186 in
`mem-entries.md`. Everything below is established by committed ledger entries and tool results.

---

## 1. The goal (unchanged)

Finish the reversal **and** drive the bench chain to a working client association from OUR stack
(our OpenWrt image + clean-room driver + research firmware), on the Cudy WR3000 v2.0 (Hi5671YV200,
Hi5622v100; PCB = luofu v2, **not** the MediaTek WR3000 v1).

## 2. Live bench state (verified at close)

- Box on **pair B** = our 6.18.60 image, **PD26 clean boot** (AP up, one module load, no flash/rmmod),
  UART capture running (read-only), TFTP recovery armed (2.5.24, md5 `bc40580943e8a9865bb8288d3294f687`).
- Pair A = stock 2.4.15; the attended pair-A flip/restore procedure is in `SESSION-HANDOVER.md` §1b and
  the ledger; **root access to the stock is the MQTT channel** (`tools/box-provision.sh --bdinfo
  dumps/router-20261108/full/mtd6-bdinfo.bin --host 192.168.10.1 --cmd '<cmd>'`, output via stdout;
  the fleet secret is decrypted from the archived dump by `tools/decrypt_bdinfo.py` — never commit it).
- Box's `/lib/firmware` overlay is small (4.5 MB free after cleanup); do not stage more than 2-3
  firmware variants at once (the round-183 PD26 deploy failed with "No space left on device").

## 3. What this session solved (all committed)

1. **The pair-A stock differential** (EV-334): the working stock beacons with SMAC entry `ctx[0x29]=0`,
   `+0x115=1`, `+0x116=0`, `+0x48` staged; **band-0 MAC enabled at rest** `0x404C0214=0xF`,
   `0x404C880C=0x5`; timing `0x4004C8C4=0x4652D013`; arm `0x4004C014=0x10290D5C`. This corrected
   SESSION-HANDOVER §1b ("every register matches" was wrong) and killed the F1/F2 lever theory.
2. **PD21-MACSTAY works** (EV-336): the band-0 MAC now stays enabled at rest (98.4 % of samples) —
   the first patch reproducing a stock resting state. Built from PD10 + five nop.w at file
   `0x7E30C/0x7E316/0x7E320/0x7E32A/0x7E2FC` (sha `7b3025c2…9b57`).
3. **F2r was corrupting the TBTT word** (EV-343): without it the firmware's own `0x4004C8C4` is the
   stock's `0x4652D013`; all old `0x46526400` readings were F2r's own write-back. The host-lever line
   (D2/F2r/F2c) is removed from the fire line; the **clean line** is `build/clean-box.sh`
   (`--clean` / `--ack1` flags in `build/bench-armparity-fire.sh`).
4. **The clean line matches the stock on every comparable axis** (MAC enable/start, timing, arm, SMAC
   entry except `+0x115` — which was tested with `=1` and did not help) and even the vendor's own wheel
   code (**PD26 = vendor PD4 + MAC-stay only**), **yet no beacons radiate** (EV-344).
5. **PD22/PD23/PD25 negative** (EV-337/338/339/341): the wheel's start-burst-only cadence is not the
   drive block, the countdown clamp, or the TRX-worker enable store. The wheel chain is narrowed to
   hardware fire-bitmap → SMAC timer ISR → callback CA 0x4C6DC → drive block → insert CA 0x4B120 →
   channel arm CA 0x405C8; the SMAC timer fires ~10/s but no callback is dispatched after the window.
6. **The round-89 emitting module artifact is gone from disk** (EV-345, hash-searched all builds).
7. **Our driver has zero beacon-frame code** (EV-347): beaconing is entirely delegated to the firmware's
   event-0x1F sub-3 wheel. So the next differential is not a missing driver command.

## 4. Next steps (ranked, fresh context)

1. **(a) AP-start firmware-state differential** — diff what OUR driver writes at AP start (work tree
   `/home/shibbityshwab/wifi-driver-port-work/driver/`, gitignored) against the vendor driver
   (`hi5622v100_wifi.ko` reference, local): the H2D/register sequence and, specifically, what it sets in
   the firmware's wheel/beacon state (SMAC entry staging, `+0x115`, the slot's `+0x14/+0x8C4`).
2. **(b) Re-check the vendor beacon path** — determine whether the stock actually radiates beacons
   from the host/algo module rather than the firmware wheel. Our driver has no beacon code, so if the
   vendor sends them from the host, the firmware-wheel-only model is the wrong target.
3. **(c) The wheel's fire-bitmap source** — find what arms the SMAC hardware fire bitmap (the slot timer
   vs the channel expiry), and why it never sets a bit after the AP-start window on our stack.

## 5. Instruments (all staged, all validated)

- Fire wrapper: `build/bench-armparity-fire.sh` (attended-only; options `--fw PD10|PD20B|PD20|
  PD20-ARMKEEP|PD21-MACSTAY|PD22-WHEELDRIVE|PD23-WHEELCLAMP|PD24-COMBO|PD25-TRXKEEP|
  PD26-BASEMACSTAY`, `--levers`, `--ctx29`, `--clean`, `--ack1`); sha-pinned, preflights, monitor
  self-check; box line `build/armparity-box.sh`, clean line `build/clean-box.sh`; samplers
  `build/arm-sample.sh` (80 s) and `build/q-sample.sh` (55 s).
- Writer/reader: `tftp/bar0write3min` (no-libc SMAC-DTCM writer, sha `c688b83c`/`0ceeb0e4` variants,
  works on the box; the glibc builds SIGILL) and `tftp/bar0read3`.
- Firmware variants: the **canonical, re-appliable definitions are TRACKED** in
  `opensource/docs/incoming/wifi-fw-arm-parity/tools/fw_macstay_patch.py` (`--selftest` re-verifies the
  bases+sites and rebuilds PD21-MACSTAY sha `7b3025c2…` and PD26-BASEMACSTAY sha `756e697a…`;
  `--build` writes them locally - vendor bytes are never committed). The local binaries in
  `/home/shibbityshwab/fwpatch20/` are build outputs, not the source of truth. The validated clean fire
  line is tracked as `opensource/docs/incoming/wifi-fw-arm-parity/tools/clean-box.sh`.
- The lab image tree `openwrt-lab-upstream-dts` now carries the session's fixes in its `files/` overlay
  (`files/lib/firmware/hi_wifi/FIRMWARE.PD21/PD26`, `files/root/{bar0write3min,bar0read3,clean-box.sh}`)
  - regenerate the two firmware files with the tracked patch tool, never from a stale local copy.
  **NOTE: the image rebuild currently FAILS at `target/linux`** (the tree's kernel compile state is
  broken/incomplete, independent of the overlay; the last built sysupgrade image is from 2026-11-24/25).
  The finish steps are in `build/image-update/IMAGE-UPDATE.md`; the bench is not blocked because the
  fire wrapper deploys the artifacts at fire time.

## 6. Hard rules (unchanged — do not break)

- Every fire is **human-attended** with the **recovery door armed** (`tools/recovery-card.sh --arm`)
  and a **read-only UART capture** (`tools/uart-capture.sh`; UART is never writable). No rmmod, one
  module load per boot, no blind flash.
- Without a human present: host-only work (lane reads, driver/reversal-master comparison, register/lever
  analysis, notebook updates).
- Keep the notebook committed and honest after every step: ledger entry, `STATUS.md` §4,
  `SESSION-HANDOVER.md`, `EVIDENCE-INDEX.md`; `tools/check-repo.sh` PASS, tree clean, no vendor bytes or
  secrets in tracked text (live values from gitignored `.omo-secrets/`).
- Start every round from live checks (`tools/session-brief.sh`, `STATUS.md`, bench-link/recovery state),
  never from memory.

## 7. Resume prompt

> resume the goal
>
> Read `HANDOFF-DSH.md`, `STATUS.md` §4 and ledger rounds 173-186 first. The bench is on pair B with the
> PD26 clean boot (AP up, recovery armed, UART capturing). Start with next step 4(a)/(b): the AP-start
> firmware-state differential against the vendor driver, or the vendor beacon-path question. Keep the
> fire rules (attended only) and update the notebook after every step.
