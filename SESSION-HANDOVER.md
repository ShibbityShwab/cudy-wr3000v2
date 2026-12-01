# SESSION-HANDOVER - Cudy WR3000 v2.0 (2026-12-01 17:00: ROUND 212 - THE FIRST VALID EMISSION A/B A-SIDE IS POSITIVE. The round-211 fixed rung on a fresh cold boot: AP_START=OK, CLASS C, ON AIR - cudy-ap-test ch6, -29..-35 dBm, 5 consecutive scans, a bounded ~11 s start burst, then silence. The round-210 false negative is refuted on hardware; the residual is EMISSION CONTINUITY - lane §236, ledger 1,571)

**What this is.** A one-page, dated snapshot for the next session or agent. It is **not** the
live page: [`STATUS.md`](STATUS.md) wins (section 0/4 is the current state), the physical
invariants are [`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is [`RUNBOOK.md`](RUNBOOK.md),
the rules that cost fires are [`LESSONS.md`](LESSONS.md), and the newest ledger evidence wins
over any older claim. Refresh this file instead of appending to it.

## THE CURRENT STATE (2026-12-01 17:00): round 212 - the A/B's first valid A-side is POSITIVE

**The run.** The round-211 fixed rung (`build/lineA-box.sh` + `build/assoc-final-fire-lineA.sh`,
stockparity module `d7a310ec`, PD13R firmware) was fired on a fresh **cold** boot (user
power-cycled while the wrapper waited). No flash, no rmmod, one module load.

**The verdict** (`build/linux-kbuild/waves/round211-lineA-fixed-fire/ROUND.md`):

```
AP_START      : AP_START=OK
BOOT CLASS    : CLASS C
AP SIGHTINGS  : max 1 per scan
RESULT        : VALID RUN - AP EXISTS AND IS ON AIR (max 1 sightings/scan)
```

**The chain.** Loaded params `vap_two_cycle=1 beacon_static=1 vap_start_g0=1 band_start=1`;
`hostapd=0` + `wlan0: AP-ENABLED`; driver posted the AP config, G18 (6 config_syn), G15c
(`band+0xdb8=0x64 == 100`), `vap_start_g0` (0x0065), `band_start` (0x0242), arm evidence
(band0 en 0xF / start 5 / trx 0x40 / self 0xF00 / run 0xB), `AP VAP 'wlan0' UP`, `start_ap
committed`. The read-only devmem classifier said **CLASS C** (F1 EXISTS +0x6C6=1, F2 state[4]=0,
F3 state[1]=2, F4 0xF, F5 bit1=1, F6 0x40, interval mirror +0xDB8=0x64). The host scan loop saw
`cudy-ap-test` on ch 6 at -35/-29 dBm on 5 consecutive scans (16:52:50-16:53:25), a bounded
**~11 s start burst** after `start_ap committed`, then silence (cached entries aging out, 0
sightings from 16:53:34).

**What it means.** (1) The §235 correction is hardware-confirmed. (2) The emission-era A/B is
**not** a negative - its first valid A-side radiates. (3) The residual is **emission continuity**
(why the burst stops after ~11 s); the round-210 residual candidates (boot class; pre-release
block content) are superseded for this boot. The visible lever: the driver's bounded mgmt-TX
burst (`frame post 'mgmt_tx' ... posted 21..24+/64` at `allow_frames=64 frame_gap_ms=100`,
handler risk `PTR_DEREF`).

**NEXT (host-side analysis first, then one fire):** pin the burst stop time/trigger with the UART
OAM ids + a monitor-mode capture; test `allow_frames`/`frame_gap_ms` and a periodic mgmt-TX
keep-alive as the sustain arm on the fixed rung; the SMAC beacon-update/TRX/descriptor gates
(macair / EV-382) remain the firmware-side candidates. Optional: repeat round 212 on a second
cold boot to confirm class-C emission repeatability. Run:
`bash build/assoc-final-fire-lineA.sh` then cold power-cycle; read the `RUN VERDICT`.

**Post-run state:** box on OUR image (pair B), healthy, `cudy-ap-test` configured (hostapd up) but
not radiating beyond the burst; module loaded; no rmmod/reboot; TFTP door stopped after the run;
recovery image unchanged.

## THE ROUND-211 CORRECTION (2026-12-01 14:00, history - superseded by round 212 above): the A/B was a false negative; the fix is armed

**What happened.** Rounds 183-210's LINE A rung (`build/lineA-box.sh`, deployed by
`build/assoc-final-fire-lineA.sh` with the stockparity module) set `vap_two_cycle=1` but omitted
`vap_start_g0=1`. The module's two-cycle validator (`hi5622_bind_cycle_check`) refuses `start_ap`
with `-EINVAL` in that combination, so **hostapd failed and no AP existed on any of those boots**.
A stack with no AP cannot emit: the A/B's "the COMPLETE emission-era configuration is silent on
BOTH firmware images" (§226/§229/§234) is a **false negative**; the §230 residual candidates (boot
class; pre-release block content) were never tested. Evidence:
`build/linux-kbuild/waves/round210-lineA-aprefused/` (round-210 box log with hostapd=1 and no
AP-ENABLED; the loaded instance's `vap_two_cycle=1 beacon_static=1 vap_start_g0=0`; the boot-time
`start_ap REFUSED` at t=35 s; the live re-reproduction; the host validator proof
`(1,1,0)->-EINVAL`, `(1,1,1)->0`; the devmem classifier showing the per-link ABSENT). Tracked
record: lane `wifi-emission-control` REPORT.md §235, STATUS.md §0.

**The fix (applied, tracked in the lane's `tools/`):**
* `build/lineA-box.sh` = the **full emission-proven 89-param insmod line** (the `apmlme-box.sh`
  line: `vap_start_g0=1`, `band_start=1`, ...; all names exist on the stockparity module), the
  D2/F2c lever order, the minimal DP phase, an **AP-start assertion**
  (`AP_START=OK` / `AP_START=FAILED - RUN INVALID`) and the variance lane's **read-only devmem
  boot classifier** (the §234 devmem fix; `CA -> PA = +0x3B8000`) run after the AP start;
* `build/assoc-final-fire-lineA.sh` deploys module + PD13R firmware + fixtures + probe/reader, runs
  the raw host scan loop as the primary instrument (host supplicant opt-in), and prints a
  `RUN VERDICT` (AP_START, boot class, scans, max sightings, VALID/INVALID).

**NEXT (needs a human at the bench; recovery card READY):**

    bash build/assoc-final-fire-lineA.sh      # then cold power-cycle the box while it waits

Read the verdict: `AP_START=FAILED` = a new defect, run INVALID, never record it as silent;
`AP_START=OK` + class C + zero sightings = the campaign's first VALID complete-config negative;
`AP_START=OK` + any sighting = the A/B positive (move to sustained-emission work). Record the
AP_START / CLASS / sightings triple in the ledger + lane §236. The box was left on the round-210
boot (AP-less, module loaded, heartbeat only) after the 2026-12-01 read-only diagnosis.

## The end state (2026-12-01, final) - SUPERSEDED by the round-211 correction above

> The "documented hard block" described in this and the following dated sections was measured on
> AP-less boots (see the correction above). The blocks are kept as history, not as current state.

The campaign reached its documented hard block. Everything host-visible and host-writable that the
decode knows is exercised and matches the working stock:
* the per-unit RF calibration (both factory .kv files) delivered through g0/0x18, rc=0, all chunks;
* the RF params (WLAN_CFGID_SET_CUS_RF_CALI=1) and the RUN trigger (WLAN_CFGID_SET_RF_CALI_RUN=5)
  through g0/0x23, rc=0;
* the double-bind band-VAP list repaired to the vendor single-entry form, readback-verified;
* the 0x0065 posted in vendor order; the per-link descriptor staged; the band-init table finals in
  place (0x548/54C=0x101, 0x500/51C/520=0xFF);
* the MAC enable words identical to the stock (suspend 0x40101208=0, run 0x40101220=0xB).
The only remaining difference is the band-0 TRX registers' 0x4C0000 field, whose writer (the
enable-TRX worker CA 0xE8520) has NO host-influenceable trigger (the committed decode: "there is no
known H2D key that calls" it) and whose register the device re-derives - the firmware-internal
arming boundary, the same "outside the host-writable machine" conclusion the campaign's §22.3
reached, confirmed here with its own comparison method.

The full record: lane `wifi-emission-control` §42-§142, ledger 1,476, evidence under
`build/linux-kbuild/waves/`, the recovery door READY, the repo green. The next external moves are
the pair-A stock-boot + client observation (the §22.3 prescription) and ROM/JTAG-level access -
both outside the host-only scope of this bench.

## The current state (2026-12-01, latest)

The host-side campaign is COMPLETE to the documented edge. Module `dfb7e023` (and its line) has:
the per-unit RF calibration delivered (both .kv files, rc=0, all chunks), the RF params + the
execution trigger (WLAN_CFGID_SET_CUS_RF_CALI=1 / SET_RF_CALI_RUN=5, rc=0), the band-0 TRX
RX-enable words, the double-bind list repair with readback proof (count 2->1, entry0 4->0), the
0x0065 posted in vendor order, the per-link descriptor staged, the driver keep-alive, the
autonomous RX consumer, the 8-byte rings and the matched BSSID.

THE DECISIVE COMPARISON (round 120): the MAC's host-readable enable/run/suspend words are
BYTE-IDENTICAL to the working stock (`suspend 0x40101208 = 0`, `run 0x40101220 = 0xB`), and yet the
live MAC interrupt status word (CA 0x40050000) stays 0 and the receiver never registers
(rx frames=0). Every host-readable axis the decode knows now matches the stock on a failing boot;
the residual is the MAC's INTERNAL receive path (the §22.3 "outside the host-writable machine"
conclusion, now confirmed for the RX path with the campaign's own method).

REMAINING MOVES (documented): (1) the stock-boot + client session on pair A - read the same
0x40101208/0x40101220/0x40050000 words on the stock under a live association; (2) the band0
mode/TRX words (0x40110548/0x4011054C/0x40110594) on our boot vs the stock; (3) if those match, the
block is genuinely external (firmware-internal / ROM/JTAG). Lane `wifi-emission-control` §42-§139,
ledger 1,473, check-repo PASS, recovery READY.

## The current state (2026-11-30, latest)

The per-unit RF calibration is DELIVERED: both factory files (2336 B + 8912 B) are accepted by
the firmware via HCC g0/0x18 (CALI_HMAC2DMAC) - `cali: ... done rc=0 sent=...` (module `671d3441`,
which also carries the driver keep-alive, the autonomous RX consumer, the 8-byte rings, the BSSID
match and the mgmt escalation). The receiver is STILL DEAF (rx frames=0): the calibration DATA
alone does not wake the RX.
**NEXT: the INI calibration configuration** - the vendor INI (`cfg_hi5622v100_hisi.ini`) carries
`cali_mask_2g/5g = 0x00080` + the per-band target-power/Vref/PA-DC-ref tables; the plat's
`hwifi_get_ini_customize_param` -> the driver's `g_cust_cap` applies them (the cali enable bits +
the RF parameters) - decode how the vendor emits that config to the device (the custom-cali path's
config messages) and implement it; then re-read the RX completion wptr during a client auth.
Fallback arms staged: `BVS=0` (the double-0x0065 beacon fix).
Lane `wifi-emission-control` §42-§110, ledger 1,444, check-repo PASS, recovery READY.

## The current state (2026-11-30, latest)

The campaign now has all three reviewed fixes in one module (`b501a877`, 69 params, persisted):
1. the per-unit RF calibration sent as g0 id 0x18 (the vendor CALI_HMAC2DMAC path; hi5622_cali.c,
   the `cali_send` attr; the .kv files extracted from the live stock);
2. the driver TX keep-alive (hi5622_keepalive.c, 15 s, from the start_ap commit);
3. the RX path (8-byte ring entries + the background drain + the mgmt escalation) with the host
   MAC matching the on-air BSSID (base_mac).
The fire (build/assoc-final-fire.sh) is armed; the readout: RX completion wptr moving + rx
frames>0 + the client's auth/assoc. Fallback arms staged: `BVS=0` (the double-0x0065 beacon fix);
the NAPI-analog consumer.
Lane `wifi-emission-control` §42-§101, ledger 1,435, check-repo PASS, recovery READY.

## The current state (2026-11-30)

The host-visible decode is complete and the bench is one attended command from the next evidence:
* fired 1-4 evidence: the probes work; the SMAC command table + per-link + gates are healthy;
  the `start_ap` auto-fix lands before any client can auth; **no `0x01F3`** => the residual is the
  hard MAC TXQ/descriptor fetch (EV-382), and both gaps converge on the same TX scheduler (EV-393).
* staged A/B: module `67ef2374` with `start_ap_resp_ms` (`RESP_MS=50`) - the vendor's synchronous
  response-release hypothesis.
* bench: box on **pair A = stock 2.4.15**, MQTT 1883 OPEN, `box-provision --dry-run` = `code:0`,
  **pair B = our image**. The return (attended) = `tools/box-provision.sh --stage base --telnetd`
  then `fw_setenv bootflag b` + `echo 0x11 > /sys/devices/platform/sysenv/boot_reg; sync; reboot -f`
  in one command. Recovery card READY.
* lane `wifi-emission-control` §42-§74, EV-382..395, ledger ~1,408.

> **Reading the ledger (the tail rule).** `mem-entries.md` is append-only and its dates are
> clock-skewed; read the **last-appended** block for state. Never reorder or edit the ledger.

## 1. State (verified; last ledger block 2026-11-29 17:30; ledger 1,337)

- **Bench box (2026-11-29 16:30).** pair B = our 6.18.60 image, running the round-207 control-config
  boot (`rd_ab_write=1` module `hi5622_wifi_mask.ko` sha 28a22b79, PD26, module loaded, AP started;
  the ~35-40 s beacon burst is over); pair A = stock 2.4.15. Recovery door READY (TFTP, 2.5.24).
  **The host monitor capture is blind** (EV-362): air evidence is the wrapper's managed-mode scan
  loop (the AP seen at -37 dBm for ~35-40 s - EV-363/366). The D2H stream stalls at the 64-frame
  boot burst (EV-367); the ETE engine must be started to drain it.
  The AP line fires to a **golden boot** (page `0x86807fef`, `+8==2`) with the full 89-param
  line + `fw_path=hi_wifi/FIRMWARE.PD13R.bin` + the PCIe prepare/upload/verify/seed/hcc_arm/
  hcc_loop/release sequence + `wlan0 __ap` + `h2d_ctx_create` + `/root/apstart-guard.sh` +
  `wheel_arm` (F2c). The module must be loaded AFTER `modprobe cfg80211` (a boot race otherwise
  gives `Unknown symbol wiphy_register`), and the `fw_path` argument is REQUIRED (the module's
  default `hi_wifi/FIRMWARE.PD4.bin` **does not exist** on the box).
- **The emission is the blocker.** The round-89 start burst (89 beacons) is **not reproducible**
  with the current image/module artifacts. Every host-reachable lever has been exercised
  together and is NOT sufficient: wheel re-arm (PD10, staged firmware b9642722), the arm bit
  (F2b), the **real** TBTT timing word at `0x4004C8C4` = `0x46526400` (F2r, low16 `0x6400`), the
  D2 mode words (`0xf3ff03ff/0x1ff`), the SMAC event-mask bit 31 cleared (F2m `0x46000002`),
  the data plane + TXQ table (`dp_probe/dp_setup/dp_txq_sync`: `setup_done=1 txq_sent=1
  mac_regs=14 table_entries=8`), a golden firmware and the beacon descriptor staged (`+0x48`).
  With all of that, the sub-3 handler ran **~460 beacon build/submit passes** in 60 s and the
  capture-first monitor still saw **0 frames on ch 6** - and the same holds on a **TRUE COLD
  BOOT** (wall-power-cycled chip, uptime 0, no module): golden page, C2=0, D2/F2r/F2m/F2c, ~531
  sub-3 passes, still 0 frames (round 128). So the failure is not chip state. The gate is in the MAC TX enable/RF
  state or the frame descriptor/rate programming - the campaign's "staged frames do not
  radiate" asymmetry.
- **The admission decode (unchanged).** The "second chain" (`ctx+0x2A4` = `0x40044000`) is the
  RX-context block; the 16-slot PKTRAM admission table is nominal (`bucket[0x109] = 0x01067260`,
  entry0 `{VALID=1, band=0, bit3=1, role=0, MAC 02:00:68:69:35:01}`, bitmap `0x40865A40=3`):
  **M1 exonerated, M2 stands**. The gate provenance is settled (set_mac_twice pokes
  `[mctx+0x3E9]=2` and restores 0; the 0x0065 copy is at `mctx+0x494` = `0x407D1BEC`).
- **The client-side blocker.** The host radio (MT7922, `wlan0`) hears the AP on ch6 but the box
  never receives its frames (no probes, no auth) while receiving neighbours' probes; the phy
  allows 2.4 GHz TX; the card delivered probes at -32..-39 dBm on 2026-11-29. Client-side variants
  (legacy rates, pre-armed timing, wpa/iw, D2, a PCI reset) all failed; the admission test needs
  a different known-good client (phone/second laptop).
- **Instruments (this session).** Driver attributes in the deployed modules:
  `timing_word` (F2r, BAR0 0x4C8C4), `smac_mask` (F2m, BAR0 0x3FA0E8), plus the earlier
  `mac_timing`/`tbtt_arm`/`wheel_arm`/`mode_words`/`chain2`. Lane tools:
  `wifi-class-route/tools/{auth-sniff.py (-t), auth-inject.py, client-test.sh}`. Fire scripts
  (gitignored scratch in `build/`): `bench-f2m-fire.sh` + `f2m-box.sh` (the current full line),
  `bench-burst-ab.sh`, `bench-f2r-now.sh`.
- **Modules on the box.** `/lib/modules/6.18.60/hi5622_wifi.ko` (old, sha `8a3afdcd`),
  `hi5622_wifi_word.ko` (timing_word, `155842d8`), `hi5622_wifi_mask.ko` (timing_word+smac_mask,
  `a47a4745`, ALL GATES PASS).
- **Recovery.** Door READY: TFTP UDP 69, `tftp/recovery.bin` = the 2.5.24 image (md5
  `bc405809…`, 22,024,351 B). Trigger is physical (power-off + RESET hold + TFTP). A soft reboot
  does not reset the Wi-Fi chip; the driver itself says a power-cycle is the only reset.
- **Repo.** root and `opensource` at the round-130 commits; tree clean; `tools/check-repo.sh` PASS.
- **The arm parity (round 130, host-only + a read-only live probe).** The wheel's halves are
  self-cancelling on the base firmware: the sub-3 handler arms the per-slot beacon
  (`[slot+0x14] |= 0x20`, `[slot+0x8c4] low16 = state[0x34]`, CA `0x4C2B8/0x4C2CE`) and then
  disables the band MAC (CA `0xBE294`), while the sub-2 MAC start (CA `0x4AF0C`) re-enables the
  MAC and **clears exactly those two words** (CA `0x4B028/0x4B03E`, verified in the Ghidra
  decompile). A base-firmware boot therefore never has armed+enabled at a TBTT. The candidate
  patch **PD20-ARMKEEP** (PD4 + 6 bytes: nop those two stores; sha `6e9c544c…536b53`) is built,
  KAT-verified (58/58) and staged in `tftp/`; the attended fire is `build/bench-armparity-fire.sh
  --attended` with the arm/enable sampler **and the per-AC queue sampler** (round 131: the submit
  chain's deeper callees decoded - CA 0xB0C50 dispatch, CA 0xA3C4C per-slot update, CA 0xB9450 the
  10-queue flush; the flush's per-AC pending bytes at `bandobj+0xDFD+0x14*i` are the new probe). The live post-fire read also found the probe gap:
  band-0 MAC enable `0x404C0214 = 0` (the AP is band 0) while every fire sampled the band-1 word
  `0x404C4220 = 0x1039`. Lane: `opensource/docs/incoming/wifi-fw-arm-parity/`.

## 1b. The stock reference (2026-11-30, the pair-A expedition)

- The stock 2.4.15 was booted (selector `next_pair=a`), accessed as **root over its MQTT
  channel** (the campaign's CVE chain, output via `/www` + HTTP), read with the campaign's
  CI-built `barsnap.ko` (md5 `c5229f0b...`) and the stock's own `/sbin/devmem`, and restored
  to pair B (`bootflag=b` + `0x11`, verified).
- **CORRECTION (round 173, the pair-A re-read): NOT every comparable word matches.** The stock
  beacons with `band0 MAC enable 0x404C0214 = 0xF` and `start 0x404C880C = 0x5` AT REST; ours is
  disabled at rest (0 / 0x4). Its SMAC entry has `ctx[0x29]=0`, `+0x115=1`, `+0x116=0`, `+0x48`
  staged - so the F1/F2 SMAC-DTCM levers do NOT match the stock's beaconing state and are removed
  from the fire line. The stock's timing word is 0x4652D013 (not our 0x46526400). The old note:
  **every comparable MAC register matches ours** (the stock beacons with these values):
  mask `0x403FA0E8 = 0xC6000002` (bit31 SET - the mask is not the gate), mode words
  `0xF3BD027B/0x00000002`, MAC enable `0x404C4220 = 0x1039`, RX-mode `0x403FC054 = 0x14000809`,
  rxctx `0x403FC004 = 0x01066A60`, the real timing `0x4004C8C4 = 0x4652D013`; the chain pairs
  differ only by BSSID. The one difference (the arm word `0x4C0014`: stock 0, ours
  `0x10290D5C`) is NOT an enable (the stock beacons with 0).
- The stock's firmware is the vendor base `7fc87e20...` (the campaign's PD4). Our line + that
  base firmware reaches a golden page but **C2 times out** - the vendor firmware does not
  complete our clean-room driver's boot ladder (the research PD patches are required for our
  stack), so the base firmware cannot A/B the emission with our driver.
- **The differential is therefore in our stack's firmware/driver interaction, not the compared
  registers.** CAVEAT: the round-89 module artifact (which DID emit) was overwritten by later
  builds in `~/stockparity/artifacts`; it is not preserved, so an artifact bisect is not
  possible without reconstructing that driver source.

## 1c. The DSH pickup (2026-11-29, round 189; host-only, no fire)

- **The driver tree is the `stockparity` lineage, not the Nov-22 transport port.** The box module
  recorded as `hi5622_wifi_mask.ko` (sha prefix `a47a4745`) is byte-identical to
  `stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko` (full sha256 `a47a4745…3b5f5c`,
  507,140 B), built by `stockparity/tools/build.sh` from `stockparity/tree` (61 CC, 89 params). That
  tree carries the cfg80211 AP-start / beacon-template path. The round-185/186 tree
  (`wifi-driver-port-work/driver/`) is the transport-only port (`hi5622_hdpp_drv.ko`, no
  `start_ap`), so round 186's "our driver has no beacon code" is true only of the wrong tree;
  **EV-346/EV-347 are superseded by EV-350.**
- **Step (b) is closed:** the stock's beacons are firmware-generated. The unstripped vendor driver's
  AP start only stages the 156-B key-0x0127 body (beacon interval/DTIM/template) as an H2D g0-id1
  config event (`wal_cfg80211_start_ap_write_msg`: `memcpy_s(...,156)` -> `wal_send_cfg_event` ->
  `wal_start_vap`) and has no host beacon TX path (`*beacon*_get/_xmit/_tx` absent; the stock H2D
  census carries the same 0x0127 body). **EV-351.**
- **The recent 0-frame fires are not a controlled reproduction of the on-air boots.** Emission-proven
  line (rounds 63-65/89) = apmlme 89-param line + `vap_two_cycle=1` + `D2`(`mode_words`) + `F2c`
  (`wheel_arm`), `FIRMWARE.PD13R` (= PD4), no `F2r`, no DP block. The tracked `clean-box.sh` line
  dropped `D2`/`F2c` and runs the `dp_probe/dp_setup/dp_txq_sync` block on PD21/PD26 firmware; round
  113's control re-run gave 0 frames, so the drift is a confound to exclude - the DP block is the one
  never-A/B'd difference. **Do not add `stock_parity=1` to the two-cycle line** (the validator
  refuses the combination by design; the two-cycle rung is the route with the on-air proof).
  **EV-352.** Lane: `opensource/docs/incoming/wifi-emission-control/`.
- **The stock H2D key census (round 189b):** the stock's AP bring-up never sends `0x0242` or
  `0x0006` (our green_ap / bcn-interval workaround extras). The stock-exact AP start is `0x0000`
  36/8, `0x0005` 64/36, `0x0069` 32/4 (`0a0002c3`), `0x0073`, `0x0124` 32/4 (`00010600`), `0x0127`
  184/156, `0x015d` 32/4, `0x0065` 40/12 (`010a0002 740c06c0 00000000`), plus
  `0x003c`/`0x03e4`/`0x01cf`/`0x0052`/`0x000b`/`0x07e8`. So the variance lane's M1 "stock AP start
  ends with green_ap (0x0242)" is corrected and the `0x0242` sub-command 7/8 wheel-count path
  (`state[5]/state[6]`) is closed as a dead end. **EV-353.**

- **The attended control fires (rounds 190/190b, both VALID captures):** the emission-proven line
  minus the DP block (D2+F2c, no F2r, PD26) gives class C, 0 frames; adding the corrected stock SMAC
  word `0x00000100` (`+0x116=0x00`) also gives 0 frames, and the firmware re-stamps `+0x116=0x19`
  (so it is not a host lever). Round 183's `--ack1` wrote `0x00010100` = `+0x116=0x01`, i.e. the
  "+0x115" hypothesis was never actually tested; round 190b tested the stock's `0x00000100`.
  Every stock-comparable host-visible axis now matches on a failing class-C boot; the residual is
  firmware-internal. Evidence: `build/linux-kbuild/waves/round190*-fire/`, EV-354/355, lane §7.

- **The pair-A expedition + stock-route fires (round 191, ATTENDED):** the beaconing stock's CPU0
  sub-3 builder never ran (s60=0, state1=0, state4=0xFF, state8=0) - beacons are MAC hardware
  descriptor/TBTT repeats; our stack **reproduces the stock's exact device + idle CPU0 state**
  (`stock_parity=1`, no two-cycle, `band_start=0`: enable 0xF, start 0x5, timing 0x4652D013,
  state1=0, state4=0xFF, s60=0) and still radiates 0 frames on a valid capture. The residual is now
  the **payload contents** (key-0x0127 156-B body) and/or the vendor keys our ladder never sends.
  Evidence: `build/stock-diff/20261129-pairA-fpack-reads.txt`, `build/linux-kbuild/waves/round191*-fire/`,
  EV-356/357, lane §8.

## 2. Open items (ranked)

0. **OVERNIGHT (rounds 26-35, host-only): the mgmt-TX last mile decoded and a host-side fix
   staged.** The g0-id6 handler (firmware CA 0x601FC) resolves the AP VAP by `hdr[3]` through
   `FUN_000fe578(0, id)` -> the runtime global `DAT_000943c8` (= `0x00170E28` on the round-248
   boot) -> its id-0 VAP array, which reads ZERO (the `0x972` drop path) - matching the client's
   AUTH_TIMED_OUT. The `vap_array_fix` attribute (the accepted firmware-RAM write class) now reads
   that global and writes the id-0 entry (the VAP pointer `0x01010F18`); the module is built
   (`/tmp/assoc-build/hi5622_wifi.ko`, 1,444,920 B, sha `9fe5cba6...`) with an added
   `config_syn 0x01F3` D2H observation (the proof the frame reached the DMAC). **THE MORNING
   PACKAGE:** `opensource/docs/incoming/wifi-emission-control/MORNING-CHECKLIST.md` - Fire 1
   (`nohup bash build/assoc-final-fire.sh > /tmp/assoc-vaf1.out 2>&1 &` + a cold cycle), Fire 2
   (the direct entry form), the beaconvar2g/m4b_gate variants. The box is on the round-248 boot;
   recovery door READY. The 0x8B/PD29 corrections are in the lane §43.5.

## 3. Exact next commands

**Every fire is attended: human at the bench, recovery READY, read-only UART capture running.**

```sh
tools/session-brief.sh && tools/bench-link.sh && tools/recovery-card.sh && tools/uart-capture.sh start
# the staged validity control (see §2 item 0; needs its box script to be produced first -
# the emission-control lane's REPORT section 4 has the exact delta from build/clean-box.sh):
#   build/bench-armparity-fire.sh --attended --fw PD26-BASEMACSTAY.bin   (then: no dp_* writes,
#   add `echo 1 > $P/mode_words` and `echo 1 > $P/wheel_arm`, skip $P/timing_word)
# the retired lines (kept for the record; the clean line's F2r is wrong - F2r corrupts the TBDS word):
#   bash build/bench-f2m-fire.sh ; bash build/bench-armparity-fire.sh --attended --clean
# a client test once a beacon is on air:
opensource/docs/incoming/wifi-class-route/tools/client-test.sh <client-mac> 90
```

## 4. Safety (see BENCH-FACTS.md / LESSONS.md)

UART read-only (never transmit); no rmmod; one module load per boot; never flash blind; a stuck
Wi-Fi chip needs a WALL power-off (not a reboot); never write CA `0x400392f0` or read
`0x10161000`; snapshot calibration before experiments; no secrets or vendor binaries in tracked
text.
