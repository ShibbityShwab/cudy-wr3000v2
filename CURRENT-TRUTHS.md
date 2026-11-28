# Current truths (2026-11-17) - snapshot, NOT the live state

> **Snapshot 2026-11-17; do not act on this file's state claims.** The live page is
> [`STATUS.md`](STATUS.md) section 4. The authoritative newest evidence is the
> **append-latest ledger block (2026-11-28 11:45-16:40)**: the ledger's tail dates are
> clock-skewed, so read the tail by **append order**, not by date (the newest-dated entry is
> 2026-11-29 20:00 and appears earlier in the file - this is the one exception to "the newest
> dated entry wins", made because the tail dates are corrupted). Verification of the campaign's
> claims, artifact hashes and KATs is
> [`opensource/docs/incoming/audit/AUDIT.md`](opensource/docs/incoming/audit/AUDIT.md) - 44
> campaign artifacts re-hashed with 0 mismatches and 9 lane KATs reproduced at their claimed
> counts; the campaign record is
> [`opensource/docs/incoming/campaign-summary/README.md`](opensource/docs/incoming/campaign-summary/README.md).
> `BENCH-FACTS.md` remains the physical-invariant source of truth.

Curated 2026-11-17 summary, kept as history. `STATUS.md` section 4 is the only live status page
and wins over this file; the ledger tail is read by append order (see the banner). Physical
invariants: [`BENCH-FACTS.md`](BENCH-FACTS.md).

- **UART is READ-ONLY.** Router console output reaches the host with the swapped pins; the
  host-to-router TX path is dead (burnt resistor). Never transmit: no typing, no
  a read-write tty open (`3<>`), no key floods. Capture read-only with
  `tools/uart-capture.sh`.
- **Bench link:** router LAN port `eth2` is cabled to the host bench USB-Ethernet
  (MAC `00:e0:4c:68:02:14`, currently `enp103s0u1u3`; the phone tether is a different adapter).
  Keep it NetworkManager-unmanaged with `192.168.1.88/24` (TFTP recovery) and
  `192.168.10.44/24` (vendor LAN), or the board's ARP fails. `tools/bench-link.sh`.
- **Recovery is physical:** power-off, hold RESET through the counter
  (`0/1/2 second(s)` -> `Resetting...` -> `recovery button press`), then TFTP
  `recovery.bin` from `192.168.1.88`. An agent cannot do it alone; every fire is
  human-attended with the recovery door armed.
- **Box state (2026-11-16 23:52):** vendor stock 22.03.6 rev 2.4.15, kernel 5.10.201,
  2 wiphys, calibration `[SUCC]` both bands, SSH on the project key, `bootflag=b`,
  `boot_reg=0x11`, no `.omo-off`. The stale broker HTTP server was stopped.
- **Gates G1-G4/G6** are green on the bench (2026-11-14). G4 is met by the vendor's modules;
  the bound PHY driver is `hi_kphy`, so M2 ("no vendor network modules") is not met.
  G5 (Wi-Fi) is vendor-only.
- **The 3dh-class kernel boot problem is RESOLVED (2026-11-17 08:45).** 3df and 3dg genuinely
  ran on hardware; the 3dh/3di/3dk class died pre-console. The 3dm earlycon diagnostic captured
  the fault: `luofu_early()` (the mach `.init_early` hook) called `ioremap()` before
  `mm_init()` had created the kmalloc caches, so the `CONFIG_SLAB`+`CONFIG_TRACING` kmalloc path
  NULL-dereferenced in `kmem_cache_alloc_trace`. The fix (defer the sysctrl crumb/bootreg flip to
  `luofu_early_crumb`, an early_initcall) is committed (`0f8044e`); the fixed slice `3dn` booted
  on hardware (capture `build/uart-logs/20261117T012608Z-uart-3dn.log`; ledger 2026-11-17 08:45),
  and later builds repeated it. The older "3dh never starts, .config unknown" claim is superseded.
- **Validity markers:** ours is an uncompressed uImage and does not print
  `Uncompressing Linux`; stock does. A fire is valid only when our uImage identity and our
  kernel output are in the capture (`LESSONS.md` 20). U-Boot printing our uImage header is
  not proof the kernel started (`LESSONS.md` 24).
- **The NAND is degraded** (ECC errors, JFFS2 read/erase failures). Flash writes are
  wear-limited; no undirected fire cycles.
- **Upstream is a separate, unfinished track:** no OpenWrt target, DTS, image recipe or
  driver series exists; Wi-Fi + LAN switch + unanswered GPL source request are the gating
  blockers. Bench gates are not upstream progress.
- **Publish boundary:** `opensource/` is the published half; the root repo is private
  research material (vendor-derived binaries/Lua, dumps) and must not be published until
  cleaned. No vendor `.o/.ko`, firmware blobs, or calibration data in the published half.
- Calibration snapshot before any experiment; never restore without a verified
  `MANIFEST.sha256`; an incomplete snapshot must not be applied.
- The old Wi-Fi reversal lane and its device-mutating scripts are archived under
  `tools/archive/`; do not use them.
