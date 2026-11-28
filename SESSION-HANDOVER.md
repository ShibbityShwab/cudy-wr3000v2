# SESSION-HANDOVER - Cudy WR3000 v2.0 (refreshed 2026-11-30 after the client-test round)

**What this is.** A one-page, dated snapshot for the next session or agent: the verified state,
the open items, the exact next commands and the lane pointer. It is **not** the live page:
[`STATUS.md`](STATUS.md) wins (section 4 is the current state and the next action), the physical
invariants are in [`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is
[`RUNBOOK.md`](RUNBOOK.md), the rules that cost fires are [`LESSONS.md`](LESSONS.md), and the
newest ledger evidence wins over any older claim. Refresh this file instead of appending to it.

> **Reading the ledger (the tail rule).** `mem-entries.md` is append-only and its dates are
> clock-skewed; read the **last-appended** block for state (the newest dated entry usually wins,
> but the tail block is authoritative when dates conflict). Never reorder or edit the ledger.

## 1. State (verified; last ledger block 2026-11-30 06:10; ledger 1,245)

- **Bench box.** pair B = our 6.18.60 image (bench image, not a release); pair A = stock 2.4.15.
  Boot selector `b`; page golden `0x86807fef` on the good boots. The AP line fires cleanly on a
  fresh boot: `insmod` cfg80211 + hi5622_wifi with the 89-param line (beacon_static,
  set_mac_twice, vap_two_cycle, ctx_create_band, ap_mlme, band5g/vap5g), the PCIe
  prepare/upload/verify/seed/hcc_arm/hcc_loop/release sequence, `iw phy phy0 interface add wlan0
  type __ap`, `h2d_ctx_create`, `/root/apstart-guard.sh start /etc/hi5622/hostapd-open-ax.conf`,
  then `wheel_arm` (F2c). Result: AP VAP `wlan0` UP ch 6, bssid `02:00:68:69:35:01`.
- **The beacon is a START BURST.** It radiates ~89 frames over ~9 s after the AP start, then
  stops. F2 (`mac_timing` `+0x8C4 = 0x9000`), F2b (`tbtt_arm` bit 0x20), and F2c (`wheel_arm`)
  do NOT sustain it. The F2 timing word is a **wheel-phase indicator**: the sub-3 pass programs
  it from `state[0x34]` (= `0x6400` live = `state6<<10`), and the sub-2/disable side overwrites
  it (my F2 `0x9000` was read back, then went to 0). The durable gate is the wheel's
  insert/re-arm (`state[1]==3`, the PD10-style work), not a timing poke.
- **The unicast-admission decode.** The "second chain" (`ctx+0x2A4` = `0x40044000`) is the
  **RX-context block** (hash-head array `0x01066A60`, role table `0x01064260`, RX-mode word
  `+0x54` = `0x14000809`), not an address chain. The real 16-slot PKTRAM admission hash table is
  **nominal** for our BSSID: `bucket[0x109] = 0x01067260` -> entry0 `{VALID=1, band=0, bit3=1,
  role=0, MAC 02:00:68:69:35:01}`, bitmap `0x40865A40 = 0x0003`, `bandobj+1 = 0`. So **M1 is
  exonerated and M2 (the hard MAC's comparator) stands** - but the decisive auth test is still
  blocked client-side (below).
- **The client-side blocker.** The host radio (MT7922, `wlan0`, `14:ac:60:46:83:9d`) hears the AP
  on ch 6 (the scan finds `bench-ap`; the BSS is found during the burst), but the box **never
  receives the host's frames** - no probes, no auth - while it does receive neighbours' probes in
  the same window. The phy allows 2.4 GHz TX (ch6 22 dBm, no no-IR), and this same card delivered
  probes at rssi -32..-39 in the 2026-11-29 campaign, so the silence looks like a host
  radio/level/antenna fault or a channel-state issue, NOT an admission result. **The M1/M2
  falsifier is still undecided.**
- **The gate provenance (settled).** The `set_mac_twice` path posts key 0x0000 twice, pokes
  `u8[mctx+0x3E9]=2` for the second post (the admission-record branch), and restores 0. The live
  gate byte 0 is the restored value, not a skipped branch. The 0x0065 worker's MAC copy is
  correct at `mctx+0x494` (`0x407D1BEC` = 02:00:68:69:35:01); the old P14 (`vap+0x494`) is a
  different object and reads 0.
- **Recovery.** Door READY: TFTP on UDP 69, `tftp/recovery.bin` = the **2.5.24** image
  (md5 `bc40580943e8a9865bb8288d3294f687`, 22,024,351 B). The stale 2.4.15 image that was armed
  before this session was replaced. Trigger is physical (power-off + RESET hold + TFTP).
- **Instruments (staged this session).** `opensource/docs/incoming/wifi-class-route/tools/`:
  `auth-sniff.py` (laptop-side monitor observer; `-t` prints the beacon timeline),
  `auth-inject.py` (beacon-independent probe/auth frames), `client-test.sh <client-mac>`
  (reboot + fire + probe-first verdict: names whether the client TX or the admission is the gap).
- **Repo.** root `143bea4`; `opensource` submodule at its latest round commit; tree clean;
  `tools/check-repo.sh` PASS.

## 2. Open items (ranked)

1. **The client test with a known-good 2.4 GHz client** (phone joining `bench-ap`, or a second
   laptop). Run `client-test.sh <client-mac>`; it requires the box to log the client's PROBE before
   the AUTH, so a no-probe result blames the client, and a probe-without-auth result is the real
   M2 datum.
2. **M1/M2 verdict** for the unassociated unicast auth (needs #1; the table itself is nominal).
3. **Sustain the beacon**: the wheel insert/re-arm (`state[1]==3` / the PD10-style patch) - the
   F2 timing poke is not durable; the ~9 s burst is the current client-test window.
4. **Stock reference** (pair A, stock 2.4.15): compare the chain/admission/RX-mode state against
   ours - not yet done; needs a plan for reading the stock's state (no SSH on stock).
5. **Driver probe-window fix**: the driver's own dmesg probe lines (fw_mac, chain idx0, ctx494)
   are mis-addressed (missing the +0x3B8000 device->host translation). Trust `bar0read3`; fix the
   probes at the next rebuild.
6. **Upstream track** (separate): the v2 compile gate and the v4 active-DTS attended boot remain.

## 3. Exact next commands

**Every fire is attended: human at the bench, recovery READY, read-only UART capture running.**

```sh
# session start
tools/session-brief.sh
tools/bench-link.sh
tools/recovery-card.sh          # READY?
tools/uart-capture.sh start

# the client test (after the client is set to join bench-ap)
opensource/docs/incoming/wifi-class-route/tools/client-test.sh <client-mac> 90

# the AP line (attended) - see the full command in the ledger/round-89 block and
# wifi-class-route/FIRE-RECIPE.md; it ends with wheel_arm (F2c)

# observer (laptop, monitor mode, ch6)
sudo ip link set wlan0 down; sudo iw dev wlan0 set type monitor; sudo ip link set wlan0 up
sudo iw dev wlan0 set channel 6
sudo python3 opensource/docs/incoming/wifi-class-route/tools/auth-sniff.py -i wlan0 -s 30 -t
```

## 4. Safety (see BENCH-FACTS.md / LESSONS.md)

UART read-only (never transmit); no rmmod of the vendor modules; one module load per boot; never
flash blind; the soft cycle (`sync; sync; reboot -f`) is the routine reboot but a failed boot
needs the physical recovery; never write CA `0x400392f0` or read `0x10161000`; snapshot
calibration before experiments; no secrets or vendor binaries in tracked text.
