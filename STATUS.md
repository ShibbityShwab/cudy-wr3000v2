**Updated:** 2026-11-30 08:30 +07 (host clock; OVERNIGHT ROUNDS 26-39 COMPLETE - the mgmt-TX last mile decoded + the vap_array_fix staged; the morning package in MORNING-CHECKLIST.md)

**Updated:** 2026-11-29 19:00 +07 (host clock; round 209 - PHYSICAL BENCH SESSION: the first real-client-side confirmation of the emission)
**Pins are not written here.** Derive them with `git rev-parse --short HEAD` and
`git -C opensource rev-parse --short HEAD`.
**This is the only live status page.** Regenerate it; do not append to it. The physical
invariants live in `BENCH-FACTS.md`; the procedure is `RUNBOOK.md`.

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

**OVERNIGHT (2026-11-29 22:40 - 2026-11-30 08:30, host-only): the mgmt-TX last mile decoded and a host-side fix staged.**
The g0-id6 mgmt-TX handler (firmware CA 0x601FC, force-decompiled) validates the message, looks
up the AP VAP by `hdr[3]` through the runtime global `DAT_000943c8` (= `0x00170E28`), and DROPS
the frame when the lookup is NULL (log 0x972) - the live probe shows the global's id-0 VAP array
is zero, matching the client's AUTH_TIMED_OUT. The completion is the `0x01F3` config-syn event
(the DMAC TX status). The corrected **`vap_array_fix`** driver attribute (the accepted firmware-RAM
write class) reads the global and writes the id-0 entry (the VAP pointer 0x01010F18); the
association module was rebuilt with it + the `0x01F3` D2H observation (persisted at
`build/assoc-build-artifacts/hi5622_wifi.mgmttx-vapfix.ko`, sha `9fe5cba6...`). The sustained
emission's driver chain is identified (the firmware's TX-event-driven MAC-start/arm state machine;
its two callers: the frame TX submissions + the mgmt-TX completion). **MORNING: run
`MORNING-CHECKLIST.md` Fire 1 (the staged `nohup bash build/assoc-final-fire.sh` + a cold cycle);
the `vap_array_fix` readback and the `0x01F3` line are the decision evidence.** Lane §45-§57,
ledger 1,390.

**OVERNIGHT (rounds 26-29, host-only): the mgmt-TX last mile decoded + a host-side fix staged.**
The g0-id6 handler (firmware CA 0x601FC) resolves the AP VAP by hdr[3] through
`*(u32*)(obj+(id+0x18c)*4) + (u16)obj[0x6dc]`; a live read-only probe shows the LOOKUP OBJECT (the runtime global DAT_000943c8 = 0x00170E28,
NOT the band object) has its id-0 VAP array entry = 0 (the handler's drop path, matching the client's AUTH_TIMED_OUT). The
`vap_array_fix` attribute (the accepted firmware-RAM write class, the m4b_gate/double-setmac
helper) is implemented and built into the corrected association module
(`/tmp/assoc-build/hi5622_wifi.ko`, 1,443,920 B): mode 1 = the offset form, mode 2 = the direct
pointer. **MORNING FIRE 1 (single command):** `nohup bash build/assoc-final-fire.sh >
/tmp/assoc-vaf1.out 2>&1 &` then cold-cycle the router; the log's `vap_array_fix` line + the
client's association are the verdict. If mode 1 fails, the same rung with the second argument 2
on a fresh boot. The beaconvar2g/m4b_gate fires stay staged. Lane §45-§48, ledger 1,381.

**ROUND 209 (PHYSICAL BENCH SESSION, the user at the bench): THE FIRST REAL-CLIENT-SIDE CONFIRMATION OF THE
EMISSION.** The stock side was read read-only (`Cudy-1C73`, ch6, HE40, WPA/WPA2 PSK). On our side:
the user's laptop Wi-Fi (the host `wlan0`) was freed and fully disassociated (the internet stays on
the USB tether), the box booted **cold** (class C; three soft reboots in a row had given class B -
the warm-chip boot variance), and a raw `iw` client loop ran through the AP-up window: **the
client-side scan HEARD `bench-ap`** (`ch6_bench_ap=1`) and **the box RECEIVED the client's probe
requests** (`rx_parse subtype 0x04 addr2=14:ac:60:46:83:9d rssi -37..-77`) - the first independent
client-radio confirmation of the emission and a working downlink RX with a real client. The
association itself did **not** complete (the raw `iw connect` sent no auth frames the box could
hear) -> a real **wpa_supplicant** client is the next tool. Next: the supplicant client on a cold
boot, started before the AP window, verifying the box-side AUTH/NEW_STATION. **EV-383**, lane §27.
Bench: box on the round-228 cold boot (class C), recovery READY, host wlan0 restored.

**ROUND 208: THE EMISSION CHAIN IS COMPLETE UP TO THE MAC'S HARD-MAC TBTT FETCH - THE GOAL IS BLOCKED.** The chain
now has evidence at every host/software-reachable stage: (1) the host AP start -> the CPU0 stage ->
the historic ~35-45 s start burst radiates; (2) **PD28** opens the SMAC pre-TX beacon branch -> the
SMAC builder submits frames into the firmware TX scheduler (**the per-AC queues load 89-96%**, the
first queue work any fire has shown); (3) the **DP/TXQ block** configures the host TX path
(`probe_ok=1 setup_done=1 txq_sent=1 mac_regs=14 table_entries=8`) - not the drain; (4) the
**per-slot arm word** can be held set (64.8%), the per-link state exists (`+0x6C6=1`), the band0
TRX/self-test/run words are healthy; (5) **the MAC's hard-MAC TBTT/descriptor fetch never
transmits** - 0/22 scans on air in every PD28/PD29/DP fire. The macair lane's model states it
directly: "**what makes air is not firmware code** - the SMAC hard-MAC's TBTT transmits from the
per-link beacon state staged in device memory... the residual is the SMAC hard-MAC's own
TBTT/descriptor fetch". **The blocker is that silicon-internal path**, not addressable from the
host: every host-writable lever (the SMAC DTCM gates fault, the wheel at 20 ms, the arm word, the
template/EDCA refreshes, the ETE engine, the DP/TXQ block, the mailbox/DR paths) and the available
research-firmware patches (PD27/PD28/PD29) have been tested with the valid scan instrument; the
stock-vs-ours comparison shows every host-readable gate identical. The remaining paths are outside
the host-writable/software-reachable machine: (a) a physical stock-boot + real-client session (a
human step), (b) ROM/JTAG-level access, (c) a hard-MAC descriptor-fetch breakthrough. **Achieved:**
the AP radiates start bursts on every configuration; the SMAC beacon builder was activated
(PD28) and the queues fill; the client association still fails on the host client TX (the
campaign's separate known issue). **EV-380/381/382**, lane §24-§26. Bench: box on the round-218
PD29 boot, recovery READY, host wlan0 managed.

**ROUND 207 (ATTENDED): PD28 ACTIVATES THE SMAC BEACON BUILDER - THE QUEUES NOW LOAD; THE LAST GATE IS THE MAC TX
DRAIN.** The PD28 firmware patch (the SMAC pre-TX gate's expected value `movs r0,#1 -> #0` at ITCM
0x4FCC, file 0x0DCB90 one byte; `FIRMWARE.PD28-SMACGATE.bin` sha `7a17ff6b`) opens the SMAC's
pre-TX beacon branch for our runtime `+0xEE=0` state: **the per-AC TX queue occupancy jumped from
all-zero (every prior fire) to 3,488/3,612 readings (96.6%), q4=2/q8=1** - the SMAC's beacon-build
path is submitting frames into the queues for the first time. The frames are built but **not
drained to the air** (0/22 sightings). The DP/TXQ block (round 217: `dp_probe/dp_setup/
dp_txq_sync/h2d_txq_addr_sync`; probe_ok=1 setup_done=1 txq_sent=1 mac_regs=14 table_entries=8) and
the full **PD29** firmware (PD16's chain-A+record + the PD28 gate byte, sha `b2805d36`, plus PD16's
slot-zero write) both leave the queues loaded (89.2%) with **0/22 on air**. **The chain now reads:
host AP start -> CPU0 staging -> PD28 SMAC beacon build+queue -> DP/TXQ config -> the MAC's
hard-MAC TX engine must fetch/transmit - and that last step never happens.** The single remaining
gate is the MAC TX-engine/hard-MAC drain (the macair lane's TX work path). **EV-380/381**, lane
`wifi-emission-control` §24/§25. Bench: box on the round-218 PD29 boot, recovery READY, host wlan0
managed.

**ROUND 205 (ATTENDED): THE RESEARCH-FIRMWARE SMAC-GATE PATCH (PD27) - THE INIT-SITE STORE IS OVERRIDDEN.**
Built PD27 (PD26 + one SMAC byte: the init's `movs r4,#0` -> `#1` so its own
`strb r4,[bandctx+0xEE]` stores 1 from reset - the safe counterpart of the faulting host F2a
write; sha `edefbcd0...`), verified the disassembly, and fired the control config: the boot is
clean (class C, s60=318) but the emission window is **unchanged** (4/22, ~35-45 s). The post-boot
DTCM read decides: the word at 0x401D199C changed but the **`+0xEE` byte itself
(0x401D199E) is 0 in both boots** - the init-site store is **overridden by the later runtime
writers** (the smac-rev lane's ITCM 0x32C4/0x337A/0x3390/0x3452 sites, last write wins). **Next
firmware target: the SMAC pre-TX handler's branch condition** (`u8[bandctx+0xEE]==1` at ITCM
0x5022..0x5030, the conditional branch to the 0x5346 beacon block) - patching the comparison/branch
opens the beacon branch regardless of the byte's writer race (PD28: a host-only design + one
attended fire; the remaining in-reach path). **EV-379**, lane `wifi-emission-control` §23. Bench:
box on the round-215 PD27 control-config boot, recovery READY, host wlan0 managed.

**ROUND 204 (ATTENDED): THE 20 ms WHEEL_KA TIMER IS NEGATIVE; THE SMAC BEACON-RESUME PATH IS FIRMWARE-INTERNAL.**
Implemented a driver timer (`wheel_ka` sysfs poke) that re-clears state[0xb] (CA 0x15DEE3, the F2c
gate) every 20 ms - the TBTT cadence. The fire: the timer ran **1,830 re-clears** (ticks
1/501/1501 logged, stop at 104 s, ticks 1830) with the wheel live - the emission window is
**unchanged** (scans 4-8, ~30-45 s). So the wheel's state[0xb] gate is **definitively not the
sustain gate**. Also: the **SMAC beacon-resume message cannot be posted by the host** (the only
writers of the per-band beacon-TX gates are four SMAC message processors invoked with a
firmware-internal message - the 5G TX-scheduler lane T9 [V]); the gate words are **open** on our
stack (`0x40101220 = 0xB`, `0x40101208 = 0`) and the same on the stock - the halt is not in the
gate. **Second independent confirmation that the residual is outside the host-writable machine:**
the SMAC/DTCM path write-faults, the wheel state[0xb] held clear at 20 ms, the arm word held set
64.8%, the ETE engine deposits bypass it, the mailbox/DR self-contained, the message surface
firmware-internal; every host-readable gate identical stock-vs-ours. Next moves are external: (a)
a physical stock-boot + client session; (b) ROM/JTAG-level access; (c) a research-firmware change
(patch the SMAC's init to set its own gate from reset - a blob modification, not a host write).
**EV-377/378**, lane `wifi-emission-control` §22. Bench: box on the round-214 control-config boot,
recovery READY, host wlan0 managed.

**ROUND 203 (ATTENDED): THE SMAC GATES READ-SAFE / WRITE-CLOSED; THE PERIODIC ARM/WHEEL KEEP-ALIVES ARE
NEGATIVE.** The 2.4 SMAC beacon gates read via the DTCM window (the T7/T8 mapping: the SMAC DTCM =
BAR0 0x1C0000..0x1D7FFF): `entry0+0x48 = 0x0201D1A8` (the beacon descriptor staged - **identical to
the stock's F1 read**), `entry0+0x116 = 0x19`, `band0ctx+0xEE = 0` (also 0 on the stock). **The SMAC
DTCM write path is closed by the campaign's own fault** (the F2 fire, 2026-11-28 22:00: the same gate
bytes faulted the chip, mask 0x3db50010) - the SMAC's DTCM is not host-writable while the SMAC runs,
and the CPU0-facing SMAC state is identical stock-vs-ours. **The periodic keep-alives are
negative:** the F2c wheel re-arm (41 writes, all accepted, the wheel ran) leaves the window
unchanged; the **F2b per-slot TBTT arm + F2c + D2 every 2 s holds `slot_arm bit5` set for 64.8% of
samples (`BOTH` armed+enabled 3643)** - the arm bit verifiably held - yet the emission still stops
at ~35-40 s. **Assessment: the host-writable lever set is exhausted.** Across rounds 194-203 every
host-writable candidate (the full AP-start set + band-config, the stock firmware, the emission-era
module, the stock-calibrated chip state, the apcfg/EDCA refreshes, the ETE engine - closed, the DR
free-index republish, the mailbox drain, the periodic F2b/F2c/D2) gives the same ~35-45 s start
burst while the stock's MAC sustains. The remaining difference is outside the host-writable state
(the SMAC's private DTCM write-faults; the MAC silicon's repeat state). Next: (a) a **stock-vs-ours
MAC-hardware counter comparison** during the window (the MAC TX/beacon counters, if host-readable);
(b) the **physical stock-boot + real-client test** the campaign's earlier analysis identified (a
human's step). **EV-375/376**, lane `wifi-emission-control` §21. Bench: box on the round-213
control-config boot, recovery READY, host wlan0 managed.

**ROUND 202 (ATTENDED): THE FIRST COMPLETE ETE REGISTER READOUT - THE ENGINE PATH IS NOT THE D2H ROUTE.** The new
`ete_dump` attr (global + every SR/DR channel + the intr block) shows: **SR0 (H2D) alive** (A
producer/consumer `0x15/0x15` = the firmware consumed 21 of our H2D nodes; B base 0x01060750) but
**every DR (D2H) channel has A producer/consumer = 0** while the direct reader sees 64 deposited
frames tracked by the firmware shadow (`record+0xc=0x400`) -> **the firmware's D2H deposits bypass
the ETE engine hardware**, so no engine consumer/completion can advance; the `ete_intr_ack` poke
(the vendor ISR ack) then reads the interrupt status **0** (nothing to ack). **This closes the
ETE-engine direction**: the static programming is byte-identical to the vendor's, the remap enable
holds (`g+0x200=1`), and the D2H stall is a firmware-side shadow-ring-full condition, not a host
transport gap. The primary emission lead returns to the **SMAC / MAC per-slot descriptor/TTBT
path**: the ~35-45 s burst-then-stop is common to every configuration and independent of the D2H
path; the stock's SMAC sustains the hardware repeat while ours does not. Next: decode the
`wifi-smac-rev` lane's SMAC beacon-timer model + a stock-vs-ours SMAC-state comparison. **EV-374**,
lane `wifi-emission-control` §20. Bench: box on the round-211 control-config boot, recovery READY,
host wlan0 managed.

**ROUND 201 (ATTENDED): THE ETE STATIC DELTA IS CLOSED; THE EMISSION-ERA CONFIG ALSO STOPS.** (1) The
stock-vs-ours ETE register comparison via devmem is impossible (both return 0xFFFFFFFF for the ETE
block; it is reachable only through the driver's BAR0 ioremap - the new read-only `ete_dump` attr
gives our side). (2) The vendor `g_st_chn_cfg_arry` (.rodata 0x101c) has the seven channel offsets
0x400/0x450/0x4a0/0x590/0x5e0/0x630/0x680 (matching our arm), depth byte 0x20 and the group-A
**ctrl byte 0** - our arm is byte-identical to the vendor's ring init; **no remaining static
delta**. (3) The recovered emission-era module (`8a3afdcd`) + PD13R + the apmlme line + `D2`/`F2c`
fired under the scan instrument: **5/22 sightings over the same ~35-45 s window** -> every
configuration (emission-era included) emits the same start burst and stops; the "lost emission"
question is closed. Next: the **ETE completion/credit path** - the engine copied 16 frames into the
B ring (fill `+0x3c=0x10`) then stopped with the A consumer at 0; the vendor's D2H flow is
interrupt-driven (`pcie_ete_transfer_done_handle` 0x8730 -> `pcie_ete_d2h_isr_handle(chip,0,0x1f)`,
intr block CA 0x40039508); disassemble the ISR/intr helper for the per-transfer ack writes,
implement the ack in the direct-reader path, re-test the D2H stream. **EV-372/373**, lane
`wifi-emission-control` §19. Bench: box on the round-210 emission-era boot (8a3afdcd module), recovery
READY, host wlan0 managed.

**ROUND 200 (ATTENDED): THE VENDOR MULTI-INSTANCE ETE REMAP ENABLE IMPLEMENTED AND VERIFIED - STILL NOT THE ENGINE
GATE.** The boot-kick lane's probe step 4 (`shuangta_pcie_enable_remap` -> **CA 0x4003A200 = 1**,
written before `pcie_ete_init` when the multi-instance probe counter > 1) is now in `hcc_arm_rings()`
in the vendor order. The fire log: `ETE remap enable CA 0x4003a200 = 0x00000001 ... readback=0x00000001`
(the write sticks) - but the **D2H still stalls at nodes=64**, the A-side consumer never advances,
and the scan window is unchanged (6/22, ~35-40 s). More decode: `pcie_ete_sr_reg_init` programs
group A exactly as our arm does **plus `+0x08` bits 0..2 = the per-channel config byte[5]&7** (our
arm leaves it 0; the DR init has no ctrl write); `pcie_ete_intr_init` only masks/clears the
interrupt block. Next (decisive): the **stock-vs-ours ETE register comparison** - add a read-only
`ete_dump` attr (the global +0x00/+0x04/+0x08/+0x200/+0x2E8 + each channel's `+0x00` enable /
`+0x08` ctrl / `+0x10..+0x1C` / `+0x30..+0x3C` / `+0x48`), read the same on the beaconing stock via
the pair-A devmem, and diff. **EV-371**, lane `wifi-emission-control` §18. Bench: box on the
round-209 control-config boot, recovery READY, host wlan0 managed.

**ROUND 199 (ATTENDED + host-only): THE VENDOR ETE ENGINE BRING-UP DECODED; OUR ARM ALREADY MATCHES IT; THE ENGINE
STILL IDLES.** From the symbolised 2.4.15 `plat.ko`: `pcie_ete_chn_enable` = `*(u32*)ch |= 1`;
`pcie_ete_dr_reg_init` programs group B (`+0x30` base devva / `+0x34` depth-1 / `+0x38` free
index); `pcie_ete_chn_res` RMWs the ETE global `+0x2E8` (`& 0xfffffc20`); `pcie_ete_init` itself
writes no device registers (intr_init -> rings_init -> chn_res); `pcie_ete_sending_trigger`
publishes `+0x38`. Our arm already programs **SR group A + DR group B with readbacks OK (7/7
channels)**; the firmware sets the channel enable (0x1); the mailbox drain runs (words=35). The
automatic DR free-index republish (advance `+0x38` by the consumed count, `rd_ab_write=1`) ran 32
slots but the **ETE A-side consumer (+0x1C) never moved and no new D2H frames arrived** -> the
engine is not copying at all (not merely pool-starved). Next decode targets: (1)
`pcie_ete_sr_reg_init` 0x14a48 (the `+0x08` ctrl / `+0x48` second enable); (2)
`pcie_ete_intr_init` 0x7528 (the completion interrupt enable - the vendor D2H flow is
interrupt-driven); (3) `pcie_ete_chn_res`'s `+0x2E8` global RMW (the engine arm/start?); (4) the
exact `pcie_ete_init_dst_ring` 0x727c sequence. **EV-370**, lane `wifi-emission-control` §17.
Bench: box on the round-208 control-config boot (`rd_ab_write=1` module sha 62ce1071), recovery
READY, host wlan0 managed.

**ROUND 198 (ATTENDED + host-only): THE D2H MAILBOX DRAIN IS RUNNING - THE RESIDUAL IS THE ETE ENGINE.** Live
`hcc_status`: `d2h[words=35 last=0x4 drop=0 stop=0 need_dr=34]` - the portable core already implements
the vendor's contract (probe-read `out[1]` -> `out[3]=1` ack -> re-read -> `out[1]=0` drain ->
`out[4]=1` re-arm -> dispatch), so the post-boot stall is **not** the mailbox. The device stopped
publishing after the boot burst (last bitmap `0x4` only) because the **DR rings fill at depth 32**
(direct reader `nodes=64`) and the A-side consumer `+0x1C` never advances (engine-authored; host
writes ignored - EV-367). Our driver allocates the ETE ring node arrays + host buffers and programs
the A side; the vendor's `pcie_ete_init` also arms the engine's **B side** (destination ring) and the
channel enable sequence the port lane marked [U]. The decode path is local and symbolised: the
vendor 2.4.15 `hi5622v100_plat.ko` exposes `pcie_ete_init` 0x7820, `rings_init` 0x7680, `src_ring`
0x7068, `dst_ring` 0x727c, `chn_res` 0x7490, `intr_init` 0x7528, `sending_trigger` 0x13f90. Next:
disassemble those, diff against `ete.c`'s `hi5622_ete_ring_init()`, port the missing B-side/enable
writes, fire the engine-start test, then check whether the D2H stream resumes (new `out[1]` bits
3/6, DR producer advancing) and whether the AP-config worker's response events / the beacon sustain
follow. **EV-369**, lane `wifi-emission-control` §16. Bench: box on the round-207 control-config
boot, recovery READY, host wlan0 managed.

**ROUND 197 (ATTENDED): THE POST-BOOT D2H STALL IS THE DEPTH-32 RING FILLING; THE `+0x1C` CONSUMER IS
ENGINE-AUTHORED.** (1) The variance sample #1 (plain control config, per-scan totals logged) shows the
later scans returning 9-10 neighbour BSSes while `bench-ap=0` -> the **~35-40 s stop is real**. (2) The
EDCA-opt keepalive (`h2d_send edca`, the stock's per-VAP g0 id29 shape; 9 frames committed): no
extension. (3) D2H forensic: on a stalled boot `nodes=64 frames=64`, the firmware producer stopped,
`cons(+0x1c)=0`; the implemented continuous consumer advance (`rd_advance_consumer()`, gated on
`rd_ab_write=1`) ran **16,499 +0x1C writes but every readback is 0** -> the +0x1C device consumer is
engine-authored (host writes ignored) and the direct-read path cannot free the ring; the vendor's
**ETE DMA engine** (normal +0x1C writer) is idle in our boot and must be programmed/started. (4) New
lead: the boot is **not golden** - the firmware exception mask `CA 0x00040008 = 0x04000010`
(non-zero) while the handshake page is golden/state=1/gate 0xcece; the stock's mask value is the
comparison. Next: (a) read the `wifi-d2h-direct`/transport lanes for the **ETE engine programming**
and implement the engine-driven D2H drain; (b) decode the exception-mask bits and compare with a
stock boot; (c) once the D2H stream resumes, implement the per-message response wait (G18) and
re-test the AP-config worker / beacon sustain. **EV-367/368**, lane `wifi-emission-control` §15.
Bench: box on the round-207 control-config boot (`rd_ab_write=1`), recovery READY, host wlan0
managed.

**ROUND 196 (ATTENDED): THE BEACON STOPS DETERMINISTICALLY ~35-40 s AFTER AP-UP, ENGINE-SIDE.** (1) The
`apcfg_repost` keepalive is implemented (the driver caches the start_ap key-0x0127 wire; a sysfs
poke re-posts it in the vendor `change_beacon` shape every 3 s from the box script): 32 accepted
posts on the wire, no emission extension. (2) A minimal-instrumentation fire (identical
line/ladder/AP start/D2+F2c, **no samplers, no classifier**; valid boot golden page/C2=0/AP up)
still stops at the same ~35-40 s window -> our probes are not the cause. (3) No `stop_ap`/AP-DOWN/
teardown in the box log, hostapd alive, reposts accepted after the stop - **the VAP/AP is up and the
host keeps posting, but the firmware/MAC beacon engine stops repeating.** Next leads: (a) a
boot-variance sample (3-5 boots, on-air duration); (b) the stock's periodic `g0 id29` EDCA / `0x00D8`
traffic our driver never posts (implement/replay the 72-B direct EDCA keepalive); (c) the SMAC
descriptor-refresh lifecycle. **EV-365/366**, lane `wifi-emission-control` §14. Bench: box on the
round-202b control-config boot, recovery READY, host wlan0 managed.

**ROUND 195 (ATTENDED): THE AP RADIATES - THE CAMPAIGN'S EMISSION WAS THERE; THE MONITOR WAS BLIND.** The
wrapper's air instrument is rebuilt: busy-ch1 monitor self-test (reports the blind monitor) ->
managed-mode scan loop over the fire window -> client connect attempt -> box RX log. Two fires:
the **control config** (89-param line + `vap_two_cycle=1` + `D2`+`F2c`, no F2r/DP, PD26) and the
**stock route** (stock_parity=1, band_start=0, the five band-config messages, PD26) each put
`bench-ap`/`02:00:68:69:35:01` on **ch6, 2437 MHz, 100 TU, -37 dBm** for **~40-50 s after AP-up**
(6/22 scans), then the emission stops. The box UART shows only 2 probe responses (the host's first
scan), so the sustained sightings are the **firmware beacons** - the emission has been working all
along; the blind monitor invalidated the recent "0 frames" verdicts. **What remains: sustain the
beacon.** The beaconing stock keeps beacons going and its H2D capture shows periodic host traffic
after the AP start that our driver does not send (`g0 id29` EDCA ~2/s, `0x00D8` x39, `0x07E8` x9,
`0x0073` x11, repeated `0x0127` ap_cfg re-posts over ~55 s). Next rung: add a periodic host
keepalive after the AP start (periodic `0x0127`/`0x0006` re-posts and/or the EDCA/`0x00D8`
families) and test whether the beacons continue; then the client association (the connect attempt
still fails on the host client TX, the known separate issue). **EV-363/364**, lane
`wifi-emission-control` §13. Bench: box on the round-200 stock-route boot (burst over), recovery
READY, host wlan0 restored managed.

**ROUND 194 (ATTENDED): THE BAND-CONFIG RUNG FIRED, THE "LOST" EMISSION-ERA MODULE FOUND ON THE BOX,
AND A MAJOR CAPTURE-VALIDITY CORRECTION.** (1) Implemented the vendor's five AP-start band-config
messages (`0x01CF`/`0x03E4`/`0x000B`/`0x0052`/`0x003C`) in the stock-parity plan (build 61 CC/0
warn/89 params, KAT 116/0 PASS); fired the stock route: all five on the wire with the stock bodies ->
0 frames. (2) The stock-base PD4/PD13R firmware on the stock route -> 0 frames. (3) The box's
`/lib/modules/6.18.60/hi5622_wifi.ko` **was the "lost" emission-era module sha `8a3afdcd…`**
(506,144 B, 89 params, `mode_words`/`wheel_arm`, no `timing_word`/`smac_mask`) - preserved to
`/home/shibbityshwab/stockparity/artifacts/recovered/`; fired with the emission-proven line
(apmlme 67-param + two-cycle + `D2`+`F2c`, no F2r/DP, PD13R) -> 0 frames (the artifact+firmware are
not sufficient). (4) The stock-calibrated chip state (full stock boot then soft switch, no power
cycle) + emission config -> 0 frames. (5) **CAPTURE-VALIDITY CORRECTION: the host monitor capture is
BLIND** - on busy ch1 (a 2412 MHz neighbour visible to `iw scan`), both `auth-sniff.py` and a raw
AF_PACKET socket on the wlan0 monitor returned **0 packets in 10-12 s**; the wrapper's recent
"0 frames" verdicts are **invalid as air evidence**; the valid instrument is a managed-mode
`iw scan` for the AP's SSID/BSSID (round-89 method), which shows **no bench-ap** on the round-198
boot (that negative holds). NEXT: fix the wrapper's air check to the scan + a monitor self-test;
re-test the two-cycle and stock-route configs under the scan; if still none, the residual is the
host transport/DMA/PCIe programming or the device RF-calibration path (vendor-vs-ours init diff).
**EV-361/362**, lane `wifi-emission-control` §12. Bench: box on the round-198 apmlme-config boot,
recovery READY, host wlan0 restored managed.

**ROUND 193 (host-only decode + an ATTENDED pair-A read): G18 EXPLAINED; THE STAGED BEACON CHAIN
MATCHES THE STOCK.** (1) The 0x0127 G18 D2H timeout is a **frame-format artifact**, not a firmware
stall: the ack is the vendor's config-syn D2H event (`hmac_event_config_syn`), keyed by a 64-bit
response-object address from the vendor `hcc_msg` allocation (`wal_alloc_cfg_event` ->
`hcc_msg_alloc`), which our raw clean-room HCC frames do not carry; the AP-config worker still runs
(G15c `band+0xDB8=0x64`). Do not chase the timeout or the post-boot D2H silence. (2) Read on a
**beaconing stock boot** (pair-A window; restored pair B, verified) vs our 191b idle boot: the SMAC
entry `+0x48` (same role, different allocation), the record `+0x00..+0x1C`, `+0xB4`/`+0xB8`
(descriptor dev addr / len 0x10), and the **92-B descriptor content** (`0xE4, 0xFFFFFFFF x3, 0`) are
**identical** - the stock beacons with the same pattern, so the staged beacon chain is not the
difference. **Every readable firmware state now matches a beaconing stock boot.** NEXT RUNG: our
AP-start ladder omits five vendor band-config messages the stock sends: `0x01CF` (mib_by_bw:
`{band,bw}`), `0x03E4` (chan_follow: `{band,bw,ch,0}`), `0x000B` (U-APSD `{01}`), `0x0052`
(set_freq/channel: `{07}` 2.4 / `{24}` 5G), `0x003C` (`{01,0,0,0}`) - in the stock's order
(set_mac -> SSID/mode/FSM -> 0x01CF -> 0x03E4 -> 0x0124 -> 0x000B -> 0x015D -> 0x0052 ->
0x0073{1} -> 0x0065). Implement in the driver's AP-start plan, build, fire the open-AP line
(attended); if no emission, the residual is the DMA/MAC-TX/RF layer below every readable state.
**EV-359/360**, lane `wifi-emission-control` §10/§11. Bench: pair B restored and verified
(`raw=0x11`, fresh boot, no module), recovery READY, UART capture running.

**ROUND 192 (host-only, the 0x0127 body byte-diff): NO EMISSION DELTA DEMONSTRATED.** All five distinct
stock `0x0127` 156-B bodies were extracted at the T4 field offsets; ours was read off the builder.
The layout/interval/DTIM/mode/start/MDID match; the byte differences are the **AP security config**
(the stock AP is WPA2: `privacy=1` + RSN IE; our bench AP is open: `privacy=0`, both IE slots empty)
and the flag bytes `0x89/0x8B/0x8C/0x8D` that the stock capture itself varies on - and our own on-air
proofs (rounds 63-65) used the same open AP, so an open-AP body is not a blocker. The one real
field-rule delta is **`[0x8B]`** (stock copies HT-capability bit6 for 2.4; our builder gates it on
`band!=0`), whose value depends on our AP's HT IE bit6 - a cheap host read. **Correction to
`wifi-stock-diff` T4:** the stock's only interval-100/DTIM-2 body is the **5G** AP config (VHT bits
set, followed by the 5G `0x0065` `{00,0a,01,07,...}`), not the 2.4 start. The missing keys
`0x01CF/0x03E4/0x000B/0x0052/0x003C` are already decoded by committed lanes as channel/BW/MIB glue
("not activation candidates"), and the `0x0006` interval re-stage is already in our ladder. **The
sharpest remaining difference: the `0x0127` G18 D2H wait still times out (`out0=0`) - the firmware
never acks the AP-config message, while the stock driver relies on that per-message D2H response.**
NEXT (host-only): (1) read our AP's HT IE bit6; (2) trace the `0x0127` worker completion / the
missing D2H response - a fire is justified only after that decode. **EV-358**, lane
`wifi-emission-control` §9.

**ROUND 191 (2026-11-29 12:3x-12:5x, ATTENDED - human at the bench): THE PAIR-A EXPEDITION + THE
STOCK-ROUTE FIRES - THE STOCK'S IDLE CPU0 STATE REPRODUCES, STILL NO AIR.** (1) The beaconing stock
(pair-A F-pack read over MQTT+devmem; restored to pair B, verified) leaves its CPU0 sub-3 builder
**never run** (s60=0) and its band state machine **idle** (state1=0, state4=0xFF, state8=0) while
its device words match ours (band0 enable 0xF, start 0x5, timing 0x4652D013, arm 0x10290D5C,
per-link +0x6C4/+0x6C6 = 16/1); the SMAC `+0x116` byte is stamped live on the stock too (0x00 then
0x1F). (2) Round 191 = `stock_parity=1` with no two-cycle and no host levers: **accepted** (0x0065
body bandwidth 2, mctx[0x0f]=5) and right after start_ap the state is `state1=0 state4=0xFF`; our
non-stock `0x0242` band_start then flips it active (`state1=2 state4=0x00`); 0 frames, s60=278.
(3) Round 191b = the same with `band_start=0` (no 0x0242): reproduces the stock's **exact** device +
idle CPU0 state and radiates **0 frames** on a valid capture; s60=0. **Conclusion: the emission
differential is beyond the host-visible state - it is the payload CONTENTS (the key-0x0127 156-B
AP-config/beacon-template body) and/or the vendor keys our ladder never sends
(0x003c/0x03e4/0x01cf/0x0052/0x000b/0x07e8/0x07d9/0x00f7/0x0078/0x011e).** NEXT (host-only):
byte-diff our 0x0127 body against the stock capture's body, triage the missing keys; only then
fire again - do not spend more host-lever fires before that diff. Bench state at close: box on the
round-191b boot (module loaded, AP up, one load), recovery READY, UART capture stopped. Evidence:
`build/stock-diff/20261129-pairA-fpack-reads.txt`, `build/linux-kbuild/waves/round191*-fire/`,
EV-356/357, lane `wifi-emission-control` §8.

**ROUNDS 190/190b (2026-11-29 12:19-12:25, ATTENDED - human at the bench): TWO VALID CLASS-C
NEGATIVES; THE CONTROL LINE AND THE CORRECTED STOCK SMAC WORD DO NOT EMIT.** Round 190 = the
emission-proven line (89 params + `vap_two_cycle=1` + `D2`+`F2c`, no `F2r`, no
`dp_probe/dp_setup/dp_txq_sync`, `FW=PD26-BASEMACSTAY`): AP VAP UP FSM 3->1, band0 arm en=0xF
start=0x5 trx=0x40, F2c applied (state[0xb]->0x00); **VALID** 90 s ch6 capture (journal-verified
monitor; 0 frames); classifier **CLASS C** (per-link state EXISTS, bound VAP, MAC start 2, band0
enable 0xF, run bit1, TRX 0x40); arm sampler slot_arm 0.4%, BOTH=0, s60=300; per-AC queue 0.1%.
Round 190b adds the corrected stock SMAC `+0x114` word `0x00000100` (`+0x116=0x00`) at
`0x401D6594` after the AP start: **VALID** capture, 0 frames, class C, s60=326; post-run the entry
re-reads `0x00190100` => **the CPU0 beacon staging re-stamps `+0x116=0x19`; it is not a host-settable
gate**. **Correction:** round 183's `--ack1` wrote `0x00010100` (sets `+0x116=0x01`, leaves the boot
default `+0x115=1`) - the "+0x115" hypothesis was never actually tested; the stock's word is
`0x00000100` and round 190b tested it. Consequence: every stock-comparable host-visible axis now
matches on a failing class-C boot (arm `0x10290D5C`, enable 0xF, start 0x5, timing `0x4652D013`,
SMAC `+0x48` staged, `+0x115=1`, wheel head populated node CA `0x0014a730`) - the residual is
firmware-internal. Bench state at close: box on the round-190b control boot (module loaded, AP up,
one load), recovery door READY, UART capture stopped. **EV-354/355**, lane
`wifi-emission-control` §7, waves `build/linux-kbuild/waves/round190*-fire/`. NEXT: (i) host-only
step (c) - the wheel/descriptor/TX decode (what stops the sub-3 after the start window, why the
queued frames do not radiate); (ii) the bench-able stock-side (pair A) F-pack + wheel/descriptor
read expedition, after host-side address-map prep (the stock's alias windows differ); do not add
more host-lever fires before that.

**DSH PICKUP (2026-11-29 12:20 host clock, round 189) - HANDOFF CORRECTIONS + THE NEXT-SESSION PLAN:** new tracked lane
`opensource/docs/incoming/wifi-emission-control/` (REPORT.md: the full evidence + repro commands).
Host-only pickup: no fire, no device write; the box state matched the handoff (pair B PD26 clean boot,
recovery READY; the resident UART capture was running at pickup and reached its end ~11:52 (stopped now - restart it before any attended boot)). (1) **The driver-tree premise of rounds 185/186 is corrected.**
The campaign driver actually deployed is the `stockparity/tree` lineage - the box module recorded as
`hi5622_wifi_mask.ko` (sha prefix `a47a4745`) is byte-identical to
`/home/shibbityshwab/stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko` (full sha256
`a47a4745…3b5f5c`, 507,140 B; 61 CC, 89 params) and that tree carries the cfg80211 AP-start /
beacon-template path. The round-185/186 tree (`wifi-driver-port-work/driver/`) is the Nov-22
**transport-only** port (`hi5622_hdpp_drv.ko`, no `start_ap`), so "our driver has no beacon code" is
true only of the wrong tree; **EV-346/EV-347 are superseded by EV-350.** (2) **Handoff step (b) is
closed:** the stock's beacons are **firmware-generated** - the vendor host driver only stages the
156-B key-0x0127 AP-config body (beacon interval/DTIM/template) as an H2D g0-id1 config event
(`wal_cfg80211_start_ap_write_msg`: `memcpy_s(...,156)` -> `wal_send_cfg_event(...,1,160,...)` ->
`wal_start_vap`) and has no host beacon TX path (symbol census: no `*beacon*_get/_xmit/_tx`); the
stock H2D census and our own on-air proof (rounds 63-65) corroborate. **EV-351.** (3) **The recent
0-frame fires are not a controlled reproduction of the on-air boots:** the emission-proven line
(rounds 63-65/89) = apmlme 89-param line + `vap_two_cycle=1` + `D2`/`F2c`, `FIRMWARE.PD13R` (= PD4),
no `F2r`, no DP block; the tracked `clean-box.sh` line has no `D2`/`F2c`, adds the
`dp_probe/dp_setup/dp_txq_sync` block, and runs PD21/PD26 firmware. Round 113's control re-run gave
0 frames, so this is a confound to exclude - the DP block is the one never-A/B'd difference. **Do not
add `stock_parity=1` to the two-cycle line** (the validator refuses the combination by design; the
two-cycle rung is the route with the on-air proof). **EV-352.** NEXT: (i) the recommended next
**attended** fire (stage only, do not fire without a human) = the armparity line minus the DP block
(`D2`+`F2c`, no `F2r`, no `dp_*`) on PD26/PD21, capture-first, with the `wifi-beacon-variance`
one-boot classifier on the same boot; (ii) the host-only front is handoff step (c) - the wheel's
fire-bitmap source (starting points: `wifi-beacon-driver-id`, `wifi-fw-macair`, `wifi-5g-tbtt`, the
round-177/178/180 decodes of CA 0x405C8/0x4B120/0x46938).

**ROUND 189b (host-only addendum) - THE STOCK H2D KEY CENSUS RE-DERIVED: `0x0242`/`0x0006` ARE NOT
STOCK MESSAGES.** The raw census log behind the stock-diff lane
(`build/wifi-stock-h2d-census/h2d-stock.log`, 1,129 records) was re-parsed for the g0-id1 keys: the
stock AP bring-up posts `0x0000` (36/8), `0x0005` (64/36), `0x0069` (32/4 `0a0002c3`), `0x0073`
(29/1), `0x0124` (32/4 `00010600`), `0x0127` (184/156, the AP config/beacon template), `0x015d`
(32/4), `0x0065` (40/12 `010a0002 740c06c0 00000000`) plus `0x003c`/`0x03e4`/`0x01cf`/`0x0052`/
`0x000b`/`0x07e8` — and **`0x0242` (our green_ap band-arm) and `0x0006` (our bcn-interval) are
absent**. Consequences: the `wifi-beacon-variance` M1 sentence ("the stock AP start ends with
green_ap 0x0242") is corrected; the `0x0242` sub-command 7/8 wheel-count path
(`state[5]/state[6]`) cannot be validated against the stock (its counts come from the boot/default
path) and is closed as a dead end; the stock-exact AP start is the above key set with those exact
bodies (pinned for a builder byte-diff); no fire is justified. **EV-353**, lane
`wifi-emission-control` §6.

**PROCESS (2026-11-29 17:30, round 188) - VALIDATED FIXES ARE TRACKED IMMEDIATELY:** a fix is not "solved" until it is a tracked, self-verifying
definition (the round-89 emitting module was lost because it only lived in a gitignored work dir).
Landed: `opensource/docs/incoming/wifi-fw-arm-parity/tools/fw_macstay_patch.py` (the canonical
PD21-MACSTAY / PD26-BASEMACSTAY definitions; `--selftest` rebuilds both to their pinned shas - PASS;
`--build` writes locally, vendor bytes never committed) and `opensource/docs/incoming/wifi-fw-arm-parity/tools/clean-box.sh` (the validated clean
fire line). `HANDOFF-DSH.md` points at these as the source of truth. Box on pair B with the PD26 clean
boot (AP up, one load); recovery READY; UART capture running.

**Current phase (2026-11-29 17:00) - SESSION CLOSE: NOTEBOOK COMMITTED, IMAGE OVERLAY UPDATED, DSH HANDOFF WRITTEN (round 187):** (1) the notebook is
committed (tree clean, guards PASS, ledger 1,336); (2) the OpenWrt image tree's overlay
(`openwrt-lab-upstream-dts/files/`) now carries the session's fixes - `lib/firmware/hi_wifi/
FIRMWARE.PD21-MACSTAY.bin` + `FIRMWARE.PD26-BASEMACSTAY.bin` and `root/{bar0write3min,bar0read3,
clean-box.sh}` - but the image **rebuild failed at `target/linux`** (the tree's kernel compile state is
broken/incomplete, independent of the overlay; the last built image is from 2026-11-24/25); the failure
and the finish steps are in `build/image-update/IMAGE-UPDATE.md`; the bench is not blocked because the
fire wrapper deploys the artifacts at fire time; (3) `HANDOFF-DSH.md` is written for a fresh DSH session
(goal, live state, solved items with EV refs, ranked next steps, instruments+shas, hard rules, resume
prompt). Box on pair B with the PD26 clean boot (AP up, one load); recovery READY; UART capture running.

**Current phase (2026-11-29 16:45) - OUR DRIVER HAS NO BEACON-FRAME CODE (round 186, host-only):** `grep beacon|BCN|bcn` over every driver .c/.h
returns zero hits - beaconing is entirely delegated to the firmware's event-0x1F sub-3 wheel. So the
remaining differential is not a missing driver command; it is either (a) what our AP-start sets in the
firmware's wheel/beacon state vs the vendor driver, or (b) whether the vendor stack radiates beacons from
the host/algo module rather than the firmware wheel (our model may be the wrong target). NEXT (fresh
context): diff our apstart's firmware-state writes against the vendor driver's (`hi5622v100_wifi.ko`
reference) and check the vendor's beacon path. Box on the PD26 clean boot (AP up, one load); recovery
READY; UART capture running.

**Current phase (2026-11-29 16:15) - THE DRIVER SOURCE FOR THE NEXT DIFFERENTIAL IS LOCATED (round 185, host-only):** the clean-room driver's work
tree is `/home/shibbityshwab/wifi-driver-port-work/driver/` (hi5622_drv_main.c, hi5622_d2h.c,
hi5622_alg.c, hi5622_ete.c; gitignored) - this is the entry point for the driver/firmware-interaction
differential (round 183's conclusion): diff OUR driver's pre-AP-start setup (the H2D command sequence
and the beacon-state submission) against the vendor driver's behaviour, now that every stock-comparable
register/lever axis matches. The lane snapshots under `opensource/docs/incoming/wifi-*/src` are only
shim/selftest slices. Box on the PD26 clean boot (AP up, one load); recovery READY; UART capture
running.

**Current phase (2026-11-29 15:45) - THE ROUND-89 EMITTING MODULE IS GONE (round 184, host-only):** no hi5622_wifi.ko on the host matches the
ledger's old module sha `8a3afdcd` (the round-113 A/B's old module) - the artifact was overwritten in
place, so the emitting-artifact path is not recoverable from disk. The forward path is the
**driver/firmware-interaction differential** from round 183: every stock-comparable register/lever axis
now matches (MAC enable/start 0xF/0x5, timing 0x4652D013, arm 0x10290D5C, SMAC entry except +0x115
tested, the vendor wheel code), so the remaining difference is what OUR driver sets up before AP start
versus the vendor driver's H2D/beacon-state sequence. Box on the PD26 clean boot (AP up, one load);
recovery READY; UART capture running.

**Current phase (2026-11-29 15:15) - TWO CLEAN-LINE NEGATIVES: EVERY STOCK-COMPARABLE AXIS NOW MATCHES, YET NOTHING RADIATES (round 183, attended):** (A) the clean
line + `+0x115 = 1` (the stock's ACK state) held but still 0 frames; (B) **PD26 = vendor PD4 base (NO
wheel patches) + MAC-stay, clean line** -> golden boot, enable 0xF/start 0x5, s60=632, arm 1/5862, 0
frames - so the wheel patches are NOT the cause; even the vendor's own wheel code stops building after
the start window in our stack. Every stock-comparable axis now matches: MAC enable/start, timing
0x4652D013, arm 0x10290D5C, the SMAC entry (except +0x115, tested), and the vendor wheel code. The
remaining difference is therefore the **host-driver/firmware interaction** in our stack - what OUR
driver sets up before AP start versus the vendor driver's H2D/beacon-state setup (or the round-89
emitting module artifact path). That differential is the next front. Box on the PD26 clean boot (AP up,
one load); recovery READY; UART capture running.

**Current phase (2026-11-29 14:45) - CLEAN-LINE FIRE: F2r WAS CORRUPTING THE TIMING WORD; ONLY +0x115 DIFFERS FROM THE STOCK (round 182, attended):** with
`--clean` (no D2/F2r/F2c) the firmware's own `0x4004C8C4 = 0x4652D013` - exactly the stock's; all
earlier `0x46526400` were F2r's write-back. The clean boot now matches the stock on enable 0xF, start
0x5, timing 0x4652D013, arm 0x10290D5C, and its SMAC entry matches except **`+0x115`: ours 0x19,
stock 0x01** (the beacon/ACK pending state; `+0x116`=0 on both). Still 0 frames; arm 0%; s60=671.
NEXT: fire the clean line with the single host write `+0x115 = 1` (the stock's value - the old F1 lever
wrote 0 and was wrong) and sample the entry during the run. Box on the clean PD21 boot (AP up, one
load); recovery READY; UART capture running.

**Current phase (2026-11-29 14:15) - THE STOCK WHEEL DIFFERENTIAL (round 181, attended):** the stock's wheel list is populated (head node
0x0017F8E0) and its arm/timing/enable/start words match ours (0x4004C014=0x10290D5C,
0x4004C8C4=0x4652D013, 0x404C0214=0x0F, 0x404C880C=0x5); the stock's wheel-ctl +8/+0x10/+0x18 read 0
while ours read 0x267E at +8, so the ctl instance/layout differs (the stock's vendor firmware vs the
pinned-image decode) - NOT conclusive. NEXT: locate the stock's wheel-ctl instance properly (or read
the stock's sub-3/band-object counter to measure its beacon-build rate) and compare with ours; PD21
(MAC-stay) stays, PD25 retired. Box pair B, fresh boot, no module; recovery READY; UART capture
running.

**Current phase (2026-11-29 13:50) - PD25 NEGATIVE; THE MAC-ENABLE SIDE IS FIXED, THE WHEEL DISPATCH REMAINS (round 180, attended):** PD25 (PD24
+ nop the TRX worker's band-0 enable store) left 0 frames, s60=265, queue 0.3%, slot_arm 1/5701,
BOTH=0. The MAC-enable side is conclusively fixed (PD21/24/25 hold 0x40108214=0xF and 0x4011080C=0x5
at rest - the stock's state); the blocker is the SMAC per-slot callback dispatch after the AP-start
window: the deadline wheel posts its 4 budgeted expiries (state[8]=4) and stops, the common timer still
fires (~10/s, CB9) but no callback is dispatched (no hardware fire-bit), so the wheel never re-arms.
PD22/PD23/PD25 all failed to change that. NEXT (likely deciding): the **stock's wheel differential** -
read the stock's wheel state while it beacons over the MQTT channel (find its wheel control object,
compare the channel table/armed state and the slot arm/interval words with ours). PD21 stays; PD25
retired. Box on the PD25 boot (AP up, one load); recovery READY; UART capture running.

**Current phase (2026-11-29 13:20) - PD24: THE ARM BIT RETURNS BUT A SECOND DISABLE PATH STILL RUNS (round 179, attended):** PD24 (PD10 wheel
patches + PD20 arm-preserve + PD21 MAC-stay) gave slot_arm 24/5800 samples (up from ~0) but BOTH=0
while enable==0xF in 98.5% => the MAC is disabled exactly during the armed windows by a second
disable path. Writer census of 0x40108214: CA 0x4B114 (start, sets), CA 0xBE340 (direct clears,
nop'd), CA 0xD97AC (band-0 pulse/self-test), CA 0xE863C (the TRX enable/disable worker CA 0xE8520);
CA 0xBE294's tail calls CA 0xF4504(perlink,0) at 0xBE2E0 - the likely route. NEXT: **PD25** on the
PD24 base - break the second disable route (nop the `bl 0xF4504` at CA 0xBE2E0, or nop the TRX
worker's band-0 enable clear at its CA 0xE863C site) and fire; the expected first signal is an
arm+enabled overlap sample, then beacons. Box on the PD24 boot (AP up, one load); recovery READY;
UART capture running.

**Current phase (2026-11-29 13:00) - PD23 NEGATIVE; THE WHEEL STOP IS UPSTREAM OF THE CLAMP (round 178, attended):** PD23 (PD21 + the
CA 0x405C8 countdown clamp) left 0 frames, s60=616, queue 0.4% - so the callback is still not
dispatched after the start window. The wheel chain: hardware fire bitmap -> SMAC common-timer ISR ->
per-slot callback CA 0x4C6DC -> drive block -> tail insert CA 0x4B120 -> channel arm CA 0x405C8. The
live pre-gates pass at rest (state[0]=0x19 bit3 set, state[1]=2), so the candidates are (a) the tail
insert's dedup/no-re-arm (the node may not be removed by the expiry walk) or (b) the armed channel not
firing. NEXT: live-read the deadline-wheel control (CA 0x117C00: head +0x3D8, node list) and the
channel entry/armed bit (CA 0x10E6BC table) to decide; then PD24. PD21 stays (MAC enable fix).
Box on the PD23 boot (AP up, one load); recovery READY; UART capture running.

**Current phase (2026-11-29 12:45) - PD22 NEGATIVE; THE WHEEL FREEZE MECHANISM DECODED (round 177, attended):** the PD22 fire (PD21 +
drive-block state[8]=1) did not make the sub-3 run (s60=498, queue 0.3%, 0 frames); PD21's MAC-stay
held (98.4% enabled). The CA 0x405C8 channel-arm decode explains the start-burst-only wheel: the
insert computes `delta = node_count(state[5]-12=38) - ctl[+8]` (the wheel's advancing position) and
clamps only the UPPER bound (0x1A36E) - once the position passes the count, the huge unsigned delta
becomes an enormous countdown and the wheel never expires again. NEXT: **PD23 on the PD21 base** -
patch the CA 0x405C8 clamp to a small value (so a negative/huge delta gives a short countdown) or fix
the wheel's count maintenance; PD22 retired. Box on the PD22 boot (AP up, one load); recovery READY;
UART capture running.

**Current phase (2026-11-29 12:30) - PD22-WHEELDRIVE BUILT AND STAGED (round 176):** PD21 + one 2-byte patch at CA 0x4C76E
(`movs r3,#0` -> `movs r3,#1`) makes the SMAC common-timer drive block post the event-0x1F **sub-3**
every tick (the timer fires ~10/s; the live PD21 read showed it firing while the sub-3 counter stayed
frozen) - so the beacon build/submit runs ~10/s with the PD21 MAC-stay, and the staged beacons should
finally radiate. sha256 ca9aaa05…56cf, staged tftp/ + fwpatch20/, wrapper wired. NEXT: the attended
fire `bash build/bench-armparity-fire.sh --attended --fw FIRMWARE.PD22-WHEELDRIVE.bin` (no levers).
Box on the PD21 boot (AP up, one load), recovery READY, UART capture running.

**Current phase (2026-11-29 11:20) - PD21 WORKS: THE BAND-0 MAC NOW STAYS ENABLED LIKE THE STOCK (round 175, attended):** the PD21
fire (sha 7b3025c2) keeps `enable=0xF` / `start=0x5` at rest - matching the stock's resting state
(round 173) - and the sampler shows band0 enable==0xF in **98.4%** of samples (up from 75-82%). But
the beacon build/submit rate is back to the start-window-only level (per-AC queue 0.4%, `s60` froze at
636) with the F1/F2 levers removed, and the valid ch6 monitor still sees **0 frames**. So the
remaining blocker is the **wheel's beacon cadence**: the sub-3 build path must run continuously (the
callback/dispatch chain: SMAC common timer -> fire bitmap -> callback CA 0x4C6DC -> drive block ->
insert; the expiry action CA 0x4B148's state[7]/state[8] budget). With PD21 + a continuous wheel the
now-enabled MAC should radiate. NEXT: decode/patch the wheel-stop cause on the PD21 base (PD22).
Box pair B with the PD21 boot (AP up, one load); recovery READY; UART capture running.

**Current phase (2026-11-29 12:00) - PD21-MACSTAY BUILT AND STAGED (round 174):** PD21 = PD10 + 5 nop.w that skip the CA 0xBE294
band-0 MAC-enable clears (bic #1/#2/#4/#8 of 0x40108214) and the MAC-start-bit clear - the band MAC
now stays enabled across the sub-3 stage, matching the working stock's resting state (0x40108214=0xF,
0x4011080C bit0=1). sha256 7b3025c2…9b57, staged tftp/ + fwpatch20/; the wrapper has the sha pin.
NEXT: the attended fire `bash build/bench-armparity-fire.sh --attended --fw FIRMWARE.PD21-MACSTAY.bin`
(NO --levers; the F1/F2/ctx29 levers are removed per the round-173 correction) with capture-first +
the arm/enable and per-AC queue samplers. Box pair B (fresh boot, no module), recovery READY, UART
capture running.

**Current phase (2026-11-29 11:30) - THE PAIR-A DIFFERENTIAL (round 173, attended): the working stock beacons with `ctx[0x29]=0`,
`entry+0x115=1`, `entry+0x116=0`, `+0x48` staged - so the wifi-smac-rev F1/F2 LEVERS DO NOT MATCH THE
STOCK'S STATE (our round-168/170 writes set the opposite: +0x115=0, +0x116=0x64, +0x29=1); the queue
filling there was a side effect, and the levers should be REMOVED from the fire line.** The real MAC
difference: **the stock keeps `band0 MAC enable 0x404C0214 = 0xF` and `start 0x404C880C = 0x5` AT REST
while beaconing; ours is disabled at rest (0 / 0x4)** by the sub-3 tail's disable CA 0xBE294. Also: the
stock's timing word is 0x4652D013 (not our F2r 0x46526400); the slot arm word 0x4004C014 is 0x10290D5C
on both (and the stock beacons with the arm bit clear - so the MAC enable, not the arm bit, is the gate).
NEXT: build **PD21 = PD10 + nop the band-0 MAC-enable/start clears in CA 0xBE294** (keep the band MAC
enabled across the stage, the stock's resting state), drop the F1/F2/ctx29 levers, and fire attended with
capture-first. Expedition detail: box restored to pair B (6.18.60, pair=b, verified); recovery READY;
UART capture running. Evidence: `build/stock-diff/20261129-pairA-reads.txt`.

**Current phase (2026-12-02 08:00) - THE DRAIN WALK NEEDS AN ABSTRACTION-AWARE PASS (round 172):** the drain consumers' deeper helpers
(FUN_0006C792/0xAB8F8/0x527E0/0x520EA and FUN_0005329C/0x55B08/0x5327C) carry no 0x40xxxxxx device
literals in their first 120 instructions - the firmware's MMIO goes through abstraction accessors, so
the drain-to-MAC static walk needs the campaign's existing platform-accessor maps, not literal greps.
The **pair-A (stock) differential** on the same read set remains the primary decisive step. Box pair B,
AP up, one load (PD10 + levers + ctx29); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 07:30) - THE EMISSION PICTURE IS NOW PRECISE (round 171, session close-out):** the SMAC-DTCM levers
(+0x115=0, +0x116=0x64, +0xEE=1, +0x29=1) are VALIDATED and stay in the fire line: they unlock the
build/submit path (per-AC queue 0.4-0.7% -> 64-75% filling) but the frames still never reach the air,
so the gate is the drain/TX-engine/MAC route (flush CA 0xB9450 -> 0x91BB4 -> 0xB8820 -> TX scheduler
CA 0xB8528 -> descriptor 0xBF128/0xB7208 -> fan-out consumers -> MAC TX/RF; the two other fan-out
consumers contain no device literals in their first 90 instructions, so a deeper walk is needed). The
decisive next step is the **pair-A (stock) differential** on the same read set (per-AC queue occupancy,
entry+0x29/+0x115/+0x116/+0x48, D2H traffic, MAC TX registers) - the handover documents the pair-A
procedure. Instruments staged: bar0write3min (no-libc writer) and the fire wrapper (--fw/--levers/
--ctx29). Box pair B, AP up, one load (PD10 + levers + ctx29); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 07:00) - ALL FOUR SMAC-DTCM GATES OPEN, QUEUE 64.5%, STILL NO AIR (round 170, attended):** the ctx29
fire applied F1/F2 + entry+0x29=1 (all VERIFY OK; readback 0x00000100) on top of the round-168 levers.
The per-AC queue still fills (2347/3639 rows = 64.5% nonzero, all q8) but the valid ch6 monitor sees
**0 frames**; sampler arm 0/5626, enable==0xF 75.3%, BOTH=0; s60=413. So the build/submit path is
unlocked and the remaining emission gate is definitively the **drain/TX-engine route**: flush CA 0xB9450
-> 0x91BB4 -> 0xB8820 -> TX scheduler CA 0xB8528 -> descriptor 0xBF128/0xB7208 -> the fan-out
consumers (G+0x80/0xC0/0xC4) -> the MAC TX engine/RF (goal front 2). Keep the SMAC-DTCM levers in the
line. NEXT: the drain/MAC TX decode + the pair-A differential (the stock's queue-to-air path). Box pair
B, AP up, one load (PD10 + levers + ctx29); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 06:30) - THE ctx[0x29] FRAME-CONTEXT LEVER IS STAGED (round 169):** post-lever live: the SMAC entry
ctx[0x29] is still 0 (not touched by F1/F2), band0 MAC enable 0, q8 area shows 1, state[0x60]=0x1e8
frozen, uptime 139 s. The next attended fire adds entry+0x29 = 1 (host 0x401D64A9, the FUN_00006148
beacon-builder gate) behind `--ctx29` with a readback - the direct test of whether opening the SMAC
frame context makes the staged descriptor transmit. Command: `bash build/bench-armparity-fire.sh
--attended --fw FIRMWARE.PD10.bin --levers --ctx29`. Box pair B, AP up, one load (PD10 + levers);
recovery READY; no flash/rmmod.

**Current phase (2026-12-02 06:00) - THE F1/F2 SMAC-DTCM GATES ARE OPEN; THE QUEUE FILLS 74.7%, STILL NO AIR (round 168, attended):** the
working no-libc writer applied the wifi-smac-rev F1/F2 bytes with VERIFY OK (entry+0x115 1->0,
entry+0x116 0x19->0x64, bandctx+0xEE 0->1). Result: the per-AC queue sampler jumped from 0.4-0.7% to
**2682/3590 rows (74.7%) nonzero pending** (all q8) - the beacon build/submit path is UNLOCKED - but
the valid ch6 monitor still sees **0 frames**. So the SMAC-DTCM gates were upstream of the build; the
remaining emission gate is definitively downstream: the drain (CA 0xB9450 -> 0x91BB4 -> 0xB8820 -> TX
scheduler 0xB8528 -> descriptor 0xBF128/0xB7208) and the MAC TX engine/RF (goal's ranked front 2),
plus possibly the SMAC ctx[0x29] frame context (live 0, not written). NEXT: the drain/MAC TX decode and
the next lever fire (ctx[0x29] + the TX-ring state). Box pair B, AP up, one load (PD10 + levers);
recovery READY; no flash/rmmod.

**Current phase (2026-12-02 05:30) - THE NO-LIBC WRITER WORKS ON THE BOX (round 167):** new tracked `bar0write_min.c` (freestanding
raw-syscall, -mgeneral-regs-only -> no FP/NEON) builds to a 2,432 B static binary and RUNS on the box
(the hard-float/NEON bar0write3 SIGILLed); verified "refused" (exit 3) on an out-of-viewport address
and usage (exit 2) on bad args; staged tftp/bar0write3min and the fire scripts now use it. NEXT: re-run
the attended lever fire (--attended --fw FIRMWARE.PD10.bin --levers) so the F1/F2 SMAC-DTCM writes
actually execute with readbacks. Box pair B, AP up, one load (PD10 boot); recovery READY; no
flash/rmmod.

**Current phase (2026-12-02 05:00) - THE LEVER FIRE RAN BUT THE WRITES DID NOT EXECUTE (round 166):** bar0write3 SIGILLs on the box
(hard-float/NEON build vs the A9/userland; the working bar0read3 has no FP/SIMD attrs), so the
SMAC-DTCM F1/F2 test is INVALID; the readbacks were unchanged (+0x115=1, +0x116=0x19, +0xEE=0). The
rest of the fire replicated the PD10 baseline: valid monitor, 0 frames, arm 0/5817, per-AC q8 27 rows
(0.7%), s60=710. FIX: build a no-libc, no-FP static helper (raw syscalls via svc: openat/mmap/
munmap/write/exit) or a soft-float libc build; then re-run the lever fire. Box pair B, AP up, one load
(PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 04:30) - THE SMAC-DTCM LEVER FIRE IS WIRED (round 165):** `bash build/bench-armparity-fire.sh
--attended --fw FIRMWARE.PD10.bin --levers` deploys bar0write3 (sha-verified) and applies the
wifi-smac-rev F1/F2 bytes after apstart with VERIFY readbacks (0x401D6595<-0, 0x401D6596<-0x64,
0x401D199E<-1), then the standard PD10 line + both samplers + capture-first ch6. The fire remains
attended-only with the preflights and monitor self-check. NEXT: run it (human at the bench); PASS =
beacons beyond the start burst; then the pair-A differential as the control. Box pair B, AP up, one
load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 04:00) - THE SMAC-DTCM WRITER IS BUILT AND STAGED (round 164):** new tracked tool
`opensource/docs/incoming/wifi-bench-tooling/tools/bar0write.c` -> static ARM `bar0write3`
(2,968,596 B, sha256 29018eaa…) staged in tftp/ + fwpatch20/; it maps one 4 KiB /dev/mem page,
writes one aligned u32 or one byte (--byte) with readback/verify, and REFUSES anything outside the
SMAC-DTCM viewport 0x401C0000..0x401D7FFF - the narrowest envelope. NEXT: wire it into the fire
wrapper deploy + the box script (after apstart: 0x401D6595<-0, 0x401D6596<-0x64, 0x401D199E<-1 byte
mode + readbacks), then the attended lever fire with capture-first. Box pair B, AP up, one load (PD10
boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 03:30) - THE SMAC-DTCM LEVER FIRE NEEDS A WRITER TOOL (round 163):** /root/devmem on the box dies
with "Illegal instruction"; there is no busybox/other devmem on the image; only the read-only
/root/bar0read3 exists (it still reads the SMAC entry 0x401D64A8 = 0). The old bar0write3 is not on
the box and its source was never kept. NEXT (host-only): build a minimal bar0write3 from the committed
`opensource/docs/incoming/wifi-bench-tooling/tools/bar0read.c` pattern - an aligned u32/u8 mmap write
with readback, hard-capped to the SMAC-DTCM viewport 0x401C0000..0x401D7FFF and the allowlisted device
ranges - cross-compile with the 6.18.60 toolchain, stage in tftp/, add it to the fire wrapper's deploy
list, then run the attended SMAC-DTCM lever fire (0x401D6595<-0, 0x401D6596<-0x64, 0x401D199E<-1).
Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 03:00) - THE SMAC-DTCM BEACON GATES ARE READ (round 162, live):** the SMAC per-link entry for band 0
(host 0x401D6480 = DTCM local 0x16480 via BAR0 viewport 0x401C0000+local) has the staged
descriptor (+0x48 = 0x0201D1A8), +0x115 = 0x01, +0x116 = 0x19 (25 -> MAC word +0x8C4 low16 = 0x6400),
but the beacon-builder gate **ctx[0x29] = 0**. Per the wifi-smac-rev lane: the +0x48 builder
FUN_00006148 is gated ctx[0x29]==1; the pre-TX +0xEE==1 branch is dead code; the host-writable
SMAC-DTCM fixes are u8[entry+0x115]=0 (the 2.4 ACK gate), u8[entry+0x116]=0x64, u8[bandctx+0xEE]=1.
Band-0 host addresses: +0x115 = 0x401D6595, +0x116 = 0x401D6596, bandctx+0xEE = 0x401D199E. NEXT: stage
the attended SMAC-DTCM lever fire (/root/devmem writes + the standard line + samplers + ch6 monitor);
the pair-A differential. Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 02:30) - CORRECTION: THE SMAC ACKS THE BEACON-STATE COMMAND (round 161):** round 160 read the wrong
per-channel ack word. The command's mailbox channel index is msg[9] = 2 (F5E74's message: bytes at +8 =
0x40201 -> byte9=0x02, byte10=0x04; the post clears/waits on [perlink+ch*4+0xC04]). Live: ch0 = 0,
**ch2 = 1**, ch4 = 0 => the SMAC DID complete the last beacon-state command; the submit flag
perlink+0x125=1 is a pending marker, not a failure. The mailbox delivery path works; the failure is
downstream (the SMAC's handling of the beacon command / the beacon state / the MAC TX). LESSON: read
per-link/per-channel words with the channel index from the message (msg[9]), never channel 0. NEXT: the
SMAC-side processing of the beacon command (type 1/0x40201) and the staged beacon state; the pair-A
differential. Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 02:00) - THE SMAC NEVER ACKS THE BEACON-STATE COMMAND (round 160, live + decode):** the post's
completion ack word [perlink+0xC04] (host 0x4082D7F4) = **0** on the failing boot; FUN_000BF3BC returns
success only when that word becomes 1, so the beacon-update command is rung but the SMAC core never
completes it - matching the submit flag perlink+0x125=1. The mailbox post's failure modes are decoded
(invalid msg, no channel >7, timer-arm fail, doorbell fail, completion-wait log 0xff) and the channel
object base is DAT_000BF4E4 = CA 0x171F00 (host 0x40829F00, +ch*0x70). NEXT: read the channel object
live; decode the SMAC-side dispatcher/processor for the beacon command (type 1 / word 0x40201, the SMAC
RAM dispatch table CA 0x18083C); the pair-A differential (stock ack word = 1 while beaconing). Box pair
B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 01:30) - THE M4 SUBMIT FLAG IS SET: THE BEACON-STATE SMAC POST DID NOT DELIVER (round 159, live):** perlink
0x00174BF0+0x125 = **1** (host 0x4082CD14 word 0x00000100); per FUN_000F5E74 the flag is cleared
only when the SMAC mailbox post CA 0xBF3BC returns nonzero, so flag=1 means the last beacon-update
command was not delivered. This is the M4 probe the macair lane specified and nobody had read. NEXT:
decode FUN_000BF3BC's failure paths (channel alloc CA 0x41420 / arm CA 0x41594 / doorbell CA 0xBBd54)
to learn why the post fails; a live read of the mailbox channel object at burst time; the pair-A
differential (the stock beaconing perlink+0x125 should be 0). The ch6 capture is valid (round 154) and
0 frames. Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-02 01:00) - THE SMAC BEACON-STATE COMMANDS ARE IDENTIFIED (round 158, host-only):** the
mailbox post CA 0xBF3BC's three call sites resolve to TWO sibling beacon-state builders - FUN_000F5E74
(command word 0x40201) and FUN_000F4AA4 (0x40605), both carrying band (u8[ctx+1]) and interval 100;
the third site (CA 0x7D2D0/0x7D718) is a thunk of F5E74. F5E74 also clears u8[ctx+0x125] on success.
NEXT: confirm the sub-3 submit's caller chain into F5E74 and look for a live SMAC command counter/OAM log
at burst time; the pair-A differential as the control. Box pair B, AP up, one load (PD10 boot); recovery
READY; no flash/rmmod.

**Current phase (2026-12-02 00:30) - TWO DISTINCT SMAC/MAC ROUTES DECODED (round 157):** the SMAC mailbox post CA 0xBF3BC
has exactly three callers - CA 0x7D2D0, CA 0xF4AA4 (admission-record-apply family) and CA 0xF5E74 (the
beacon-update builder used by the sub-3 submit); the TX-descriptor fan-out consumers (0x73C80/
0xE5BB4/0x55CD8) do NOT call the mailbox - they go through FUN_000E38DC/0xE3904/0xE3A50 -> FUN_00058E2C
/ FUN_000A4FC8 / FUN_000BC524. So the beacon path and the generic TX drain are separate routes: (a) the
beacon's SMAC command (0xF5E74 -> 0xBF3BC) and (b) the descriptor drain (the three consumers -> the MAC
TX ring?). NEXT: the three SMAC commands' types + whether the beacon command is posted at burst time (a
live mailbox counter/OAM log); the pair-A differential. Box pair B, AP up, one load (PD10 boot);
recovery READY; no flash/rmmod.

**Current phase (2026-12-02 00:00) - THE TX HAND-OFF'S CONSUMERS ARE IDENTIFIED (round 156, host-only):** the 29-callback
fan-out after the TX descriptor has exactly THREE installed consumers - G+0x80 = CA 0x73C80, G+0xC0
= CA 0xE5BB4, G+0xC4 = CA 0x55CD8 (from the boot initializer CA 0x5B424); 0xE5BB4 opens into the SMAC
message-processor cluster (FUN_000E05D8/0xE38DC), i.e. the descriptor is handed to the SMAC side -
the hardware-facing path. NEXT: walk 0xE5BB4 -> 0xE05D8 -> 0xE38DC to the SMAC mailbox post (the
0x40036xxx doorbell) and its message type; a live SMAC post counter/OAM log; the pair-A differential as
the control. Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-01 23:30) - THE QUEUE HOLDS THE FRAMES: THE GATE IS THE DRAIN/MAC TX PATH (round 155):** the
start-window timeline reconciles the old counter deltas (the wheel runs during the post-AP-start burst,
then freezes; the round-103-vs-now "difference" is not a regression). The per-AC queue sampler caught
15 nonzero rows (all queue 8, first at uptime 55.68 s, inside the burst) => the sub-3 build/submit DOES
enqueue frames, yet the valid ch6 monitor saw 0 => the emission is blocked downstream of the per-AC
queue: the flush CA 0xB9450 -> TX scheduler CA 0xB8528 (descriptor CA 0xBF128/0xB7208, the 29-callback
fan-out at G+0x70..0xE0) -> the MAC TX engine/RF - the goal's ranked front (2). NEXT: decode the drain
path (CA 0x91BB4 -> 0xB8820 -> 0xB8528 hand-off consumers) and the MAC TX-ring/doorbell state during the
burst (dp lane MAC regs + TXQ publish). Box pair B, AP up, one load (PD10 boot); recovery READY; no
flash/rmmod.

**Current phase (2026-12-01 22:55) - THE CORRECTED PD10 FIRE: VALID MONITOR, 0 FRAMES; THE WHEEL STILL FREEZES AFTER THE
START WINDOW (round 154, attended):** PD10 booted golden (verified on the box); the monitor check
passed (type monitor, ch6) and the 90 s capture-first window saw **0 frames**; the arm sampler saw the
arm bit in 1/5744 samples, enable==0xF 77.3%, BOTH=0, and `state[0x60]` stayed 672 after the ladder
(frozen); the per-AC queue sampler caught **15 submits into queue 8** (max pending 1) - the submit
path enqueues occasionally but nothing radiates. So PD10's wheel patches alone do not restore the
wheel/emission (honest negative; the round-152 confound is closed). NEXT: why the wheel freezes even
with S2/S5a/S5b nop'd (compare round 103's PD10 run +181/30 s vs this fire line's D2/F2r/F2c), then
the PD20B arm test. Box pair B, AP up, one load (PD10 boot); recovery READY; no flash/rmmod.

**Current phase (2026-12-01 11:15) - THE CORRECTED EXPERIMENT IS BUILT AND STAGED (round 153):** PD20B-WHEELARM = PD10 +
the two arm-preserve nops, sha256 `5cea926b…fe637f`, built and staged (fwpatch20/ + tftp/); the fire
wrapper takes `--fw PD10|PD20B|PD20` with per-image sha pins (default PD10, the wheel-patched
baseline) and the box script takes the firmware name. Two attended runs are ready: (A) PD10 clean
wheel-patched baseline with the samplers; (B) PD20B arm-parity on that base. The wrapper refuses
without `--attended` and preflights bench-link/recovery/UART. NEXT: the attended A/B (human at the
bench). Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 10:45) - DECISIVE CONFOUND: THE CURRENT FIRE BASE LACKS THE PD10 WHEEL PATCHES (round 152):** PD13R
(= PD4) and PD20-ARMKEEP (PD4 + arm nops) are missing ALL FOUR PD10 wheel-re-arm bytes (verified:
S1 0x1F556 198a vs 6421; S2 0xC750 12d1 vs 00bf; S5a 0xC77E a0b1 vs 00bf; S5b 0xC784 11d0 vs 00bf).
So the post-round-112 "every host lever exhausted, 0 frames" evidence (F2r/F2m/dp/cold-boot/PD20) was
collected without the wheel patches the campaign had established were needed - the frozen sub-3
counter with state[1]=2 and the callback's state[1]==3 gate is exactly the un-patched behaviour.
NEXT (the corrected experiment): (a) re-fire on `fw_path=hi_wifi/FIRMWARE.PD10.bin` (on the box) with
the samplers + capture-first - the clean wheel-patched baseline; (b) build PD20b = PD10 + the two
arm-preserve nops; (c) confirm the wheel alternation under PD10 (state[0x60]/state[1]). Box pair B, AP
up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 10:15) - THE "FIRMWARE STALL" FRAMING IS REFINED (round 151, UART re-read):** the
driver's post-readbacks prove the firmware KEPT PROCESSING the AP-start H2D after the last D2H at
t=46.17: band+0xDB8=0x64 (interval applied), mctx[0x0E]=1, band_start post state[1]=2 counter=1 at
t=47.0. So the D2H posting stopping (64 frames total) is NOT proof of a firmware stall - it may be
benign (boot-window RX/heartbeat traffic only). The round-147/148 stall hypothesis is UNPROVEN; the
proven facts remain: the sub-3 build path never runs (round 132) and the AP-config worker prologue is
clean (round 150). NEXT: the pair-A differential (does the stock's D2H stop after its AP start too?) and
the wheel/event proof semantics (is node[+0x10] a free-running clock?). Box pair B, AP up, one load;
recovery READY; no flash/rmmod.

**Current phase (2026-12-01 09:45) - THE AP-CONFIG WORKER'S PROLOGUE IS CLEAN (round 150):** CA 0x84DA4 validates
the body pointers ([r2+4]/[r2] must be 0 -> error paths), clears VAP+0x64 bits 0/1/3/4, calls
CA 0xD3FE2, and continues - no wait/spin in the prologue; live [VAP+0x64] = 0x00 (a flag byte the
worker manipulates). The stall is therefore a later WAL/config dependency (CA 0xD3FE2 + config-key
table A) or the announce-consumption path. NEXT: walk the full 0x84DA4 disassembly + CA 0xD3FE2 for
waits; the pair-A differential (the stock's 0x0127 must be consumed and D2H must continue). Box pair
B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 09:15) - THE KNOWN AP-CONFIG NULL-DEREF FAULT MODE IS NOT ACTIVE (round 149, live):** mctx+0x190
(host 0x407D18E8) = **0x01010F18**, the live VAP object, non-NULL - so the CA 0x84DA4 AP-config
worker's `[r4+0x190]` deref would not fault, and the stall at the ap_cfg post must be something else
(a worker wait/WAL dependency or another precondition). NEXT: read the wifi-ap-start worker decode
(ap_start_re.py, AP_CFG_WORKER=0x84DA4) for waits; check [VAP+0x64] (CA 0x01010F7C, host
0x404E8F7C); the pair-A differential (the stock's 0x0127 must be consumed, D2H must continue). Box
pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 08:45) - THE STALL BOUNDARY IS PINPOINTED (round 148, UART analysis):** the last D2H
(g1 id3 "frame_unknown") arrives at t=46.17; the start_ap sequence then begins, and the FIRST host post
that goes un-consumed is the **AP config**: "ap_cfg staged - G18 timeout after 300 ms (out0=0)" at
t=46.33; the later posts (0x0006 bcn_interval, 0x0065 vap_start, 0x0242 band_start) are posted at the
ring but the firmware no longer consumes/responds (no D2H/g2-id9/OAM through t=859). The firmware's
message machinery stops exactly at the AP-config post - before the VAP start and before any beacon
work. NEXT: decode the 0x0127 ap_cfg worker (the G18 staging response) for a blocking wait/loop; the
pair-A differential should confirm the stock consumes its 0x0127 and keeps D2H flowing. Box pair B,
AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 08:15) - THE D2H SILENCE IS CONFIRMED AT THE DRIVER (round 147, live):** `rd_status`
polls=44008 nodes=64 frames=64 and `rd_catalog` frames=64/other=0 => the firmware->host D2H path
delivered exactly the 64 boot-time frames and NOTHING since. So after the AP start the firmware posts
no D2H at all (no heartbeat, no g2/id9 receipts, no OAM logs) while the host keeps polling. Combined
with the frozen sub-3 counter and the static dispatcher block, the evidence now points at a
**firmware-side stall at the AP start** rather than a missing MAC register/arm bit. NEXT: the pair-A
(stock) differential - its D2H traffic must continue after its AP start; compare the D2H catalogs and
the last frame at the boundary to identify the blocking path in the CPU0 firmware. Box pair B, AP up,
one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 07:45) - THE D2H PATH GOES SILENT AT THE AP START (round 146, UART analysis):** the
D2H DIRECT frames stop at t=46 s (all boot-time, incl. the 13 g4 id0 OAM log frames); from the AP
start (t=47.0) to t=859 s only the console heartbeat appears. So (1) the macair M5 proof (a g2/id9
receipt inside the per-slot dispatch block) was never seen - the sub-3 callback is not dispatched;
(2) the "wheel node[+0x10] keeps advancing" may be a free-running counter, not a tick proof; (3) no
OAM log frames for the post path, so the rejection id was never emitted. NEXT: confirm the D2H
silence via rd_status consumed, decode the node/counter semantics, and run the pair-A working-boot
differential (attended) to see whether the stock's D2H traffic continues after its AP start. Box
pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 07:15) - THE EVENT-0x1F MESSAGE LAYOUT IS CONFIRMED (round 145):** byte 9 is not set by
the publisher (24-B message: msg[6]=0x1F, msg[0xc]=2/3, msg[0xd]/[0xe]=band, msg[0xf]=state[8]), so
the dispatcher queue index is 0 and entry 0 (read live in round 144: patterned metadata, depth 0) is
the event path's queue - the event messages are NOT sitting in its records, so the delivery failure is
upstream of the record array (the node validation/post path). NEXT: capture the live event message
bytes (5/6/7/9) + node index right after a wheel tick, or the pair-A working-boot differential
(attended). Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 06:45) - THE DISPATCHER QUEUE OBJECT IS LOCATED (round 144):** table CA 0x171FB4,
entry 0 = {+4 = CA 0x103FB8 (depth/provider), +8 = CA 0x171B70 (the 0xE4-byte record array),
+0x10 = CA 0x171F54 (the 0xC-entry table)}; the post CA 0x102760 selects the entry by the node byte 9
(`0x171B6C + 0x448 + byte9*0x18`), so the event-0x1F path's index still needs identifying. Live: the
entry-0 record array (host 0x4082DB70) holds patterned values, the depth candidate reads 0. NEXT: the
event path's queue index + that entry's records, then the pair-A working-boot differential. Box pair B,
AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 06:15) - THE DISPATCHER QUEUE PRIMITIVE IS IDENTIFIED (round 143, host-only):**
`FUN_001024ce(q,index) = index*0xE4 + *(q+8)`, bounded by the depth `u32[*(q+4)+8]`; the queue object
has +4 = depth/provider, +8 = record-array base, records 0xE4 bytes. This is the structure CA 0x102760's
list calls use, so the event record array can now be located and sampled live. NEXT: locate the
event-0x1F queue object and read its head/consumer live, then the pair-A working-boot differential.
Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 05:45) - THE DISPATCHER BLOCK IS STATIC AND THE SMAC MAILBOX IS HOST-UNREADABLE (round 142, live):**
the control block (11 words) and state[0x60]=0x28D are identical 5 s apart; 0x400360xx reads
0xFFFFFFFF through the host mapping; the only observed change is the dispatcher entry at block+0x40
(0x000B208D in round 135 -> 0 now, a transient). The event-delivery question therefore needs the
pair-A working-boot differential (attended flip, same reads) and the dispatcher worker CA 0x102760's
queue heads (not the mailbox registers). Box pair B, AP up, one load; recovery READY; no
flash/rmmod.

**Current phase (2026-12-01 05:15) - THE DISPATCHER NODE/RECORD STRUCTURE IS STATIC WHILE THE WHEEL TICKS (round 141, live):**
pool head host 0x405302B8 = {0x01058CB8, 0x00060001}; the node at CA 0x01058CB8 = {next 0x01059438,
0x0a060201}; identical at T1/T2 5 s apart while the wheel node advances and state[0x60] stays
0x28D. The 0x01058xxx area is a static node/record table (D2H frames use the 0x01003xxx nodes);
the transient event queue heads in the control block at 0x40838800 (+0x10=1, +0x14=0x13, +0x18=4,
+0x1C=perlink, +0x30=band1) are the next thing to sample twice. NEXT: the producer/consumer words
across samples + the pair-A working-boot differential (attended). Box pair B, AP up, one load;
recovery READY; no flash/rmmod.

**Current phase (2026-12-01 04:45) - THE DISPATCHER STRUCTURES EXIST AND ARE INITIALIZED (round 140, live):** the
node pool is populated (pool[0] at host 0x405302B8 = {next = CA 0x01058CB8, 0x00060001}); the
group7/type1 record reads R+0x520=0xFF, R+0x5C0=0/R+0x5C4=0, and the group6/type3 records read
zero - no busy build state at the live moment, consistent with the handler simply not running
after the fire (the frozen counter). The remaining question is the event DELIVERY from the expiry
action to the handler. NEXT: walk the node chain from CA 0x010582B8 through the ACP window and the
dispatcher's queue heads/consumer, and compare against the pair-A working boot (attended flip). Box
pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 04:15) - CORRECTION: THE DISPATCHER RECORDS ARE POPULATED (round 139, live):** the
dispatcher record/node space is readable through the **ACP alias window** `BAR0 0x4D8000 +
(CA-0x02000000)` (the D2H g4 id0 OAM frames arrive at node addresses in that 0x02xxxxxx alias
range); CA 0x01001108 (the group7/type1 record base) holds `0x0F`/`0xFF` live (host 0x404E9108),
while the PKTRAM 0x1D8000 window used in rounds 136/137 reads zero - so the earlier "node pool
really empty" conclusion was a **window error, not a finding**. NEXT: read the sub-3 build state
(R+0x5C0/R+0x5C4) through the ACP window - group7/type1 host `0x404E96C8` (R+0x5C0) and the
group6/type3 table `0x40502BA8+0x684*k+0x5C0` - plus the node pool CA 0x010582B8 (host
`0x405302B8`). Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 03:45) - SESSION CLOSE-OUT (context budget exhausted; NOT the work):** the
round-132..137 chain proved (1) the sub-3 build path is NOT running (1/5777 arm samples vs
state[0x60]=653 - the counter is the busy-skip path), (2) the dispatch-record resolver is decoded
(CA 0x409EA -> FUN_000408F8; PKTRAM tables CA 0x0102ABA8/0x684, CA 0x01001108/0x654), (3) the
wheel mailbox callbacks + RAM dispatch table are installed (0x407D0AE4=0x461B7,
0x407D0AE8=0x467D9, 0x40838844=0xB208D), (4) the dispatcher node pool CA 0x010582B8 is all-zero on
the failing boot while the wheel advances - the event posts are not populating the pool (the
event-0x1F post is rejected at the node validation). NEXT (fresh context): the pair-A differential
(attended flip: same reads on the stock beaconing boot); the driver-side D2H OAM-log decode for the
post-rejection ids 0x643/0x17f and the build-return ids 0x370/0x11c/0x103; then the build-failure
cause. Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 03:15) - STABLE FAILING-BOOT SIGNATURE (round 137):** the dispatcher node pool at CA 0x010582B8 is still zero, the RAM dispatch entry still holds CA 0xB208D, and state[0x60] is still frozen at 653 while the wheel node advances. The node-pool/post-rejection hypothesis stands; the decisive next step is the pair-A (stock, beaconing) differential on the same reads - attended flip. Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 02:45) - THE NODE POOL IS REALLY EMPTY ON THIS BOOT (round 136):** the PKTRAM mapping is verified correct (the D2H node CA 0x01060440 reads 0x02048C8C through the same window), so the dispatcher node pool at CA 0x010582B8 reading all-zero means no event nodes populate it - consistent with every event-0x1F post being rejected at the node validation. The differential is a working boot (stock pair A or a round-89-style emitting boot): read CA 0x010582B8 + the dispatcher block + the g4 id0 log there. The wheel keeps advancing with state[0x60] frozen at 653. Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 02:15) - THE RAM DISPATCHER CONTROL BLOCK IS POPULATED (round 135, live):** CA 0x180800 (host 0x40838800) holds both bands' objects (perlink 0x00174BF0, band-1 0x00175A18) and two code entries (CA 0xB208D, CA 0xB2079) - the dispatcher's per-band table exists; the node-pool probe (CA 0x010582B8 via the PKTRAM 0x1D8000 window) still reads zero, so the node-pool host alias must be settled before the post-rejection cause (ids 0x643/0x17f) can be read. The wheel keeps advancing while state[0x60] stays 653. Next: the node-pool alias / the dispatcher's own pool pointer, then the firmware log. Box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 01:45) - THE SMAC DISPATCHER IS INSTALLED; THE STALL IS AT THE POST/NODE LAYER (round 134, live reads):** the wheel mailbox callbacks (`0x407D0AE4=0x461B7`, `0x407D0AE8=0x467D9`) match the macair lane's expected installs, and the RAM dispatch table holds CA `0xB208D` (`0x40838844`); the dispatcher node pool probe (CA `0x010582B8` via PKTRAM) reads zero while the wheel keeps advancing (node `0x64cb3`, `state[8]` cycling) and `state[0x60]` stays 653. So the stalled-event path is the POST/NODE validation (CA `0x102760` -> CA `0x409EA`) or the dispatcher queue consumer, not a missing callback. Next: verify the node-pool host window (the dispatcher pointers CA `0x180814`/`0x18083C` read 0x13/0), re-read the pool at its verified alias, and get the firmware log ids (`0x643`/`0x17f` post-rejection, `0x370`/`0x11c`/`0x103` build-return). Lane `opensource/docs/incoming/wifi-fw-arm-parity/REPORT.md` section 6; box pair B, AP up, one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 01:15) - THE EVENT PATH IS STALLED ABOVE THE BUILD (round 133, host-only + live
reads):** the sub-3 dispatch-record resolver is decoded (CA 0x409EA -> FUN_000408F8: node pool CA
0x010582B8, record tables PKTRAM, group 6/7/8, the qualifying records at CA 0x0102ABA8/stride
0x684 and CA 0x01001108/stride 0x654; R+0x5C0 = the build state). Live on the round-132 PD20 boot:
those records read all-zero (window valid), **the wheel keeps ticking (state[8] 2->3->4, node
advancing) while `state[0x60]` is frozen at 653 and the arm bit stays 0** - after the fire the
sub-3 handler does not run, and each unhandled tick burns the `state[7]` budget. So the break is at
the event-post/dispatch + build-state layer, not the MAC and not the arm parity. Next: the
dispatcher node pool/queue (CA 0x010582B8 / RAM 0x18083C) and the firmware log (g4 id0 OAM / D2H
catalogue) for the post-rejection ids 0x643/0x17f and the build-return ids 0x370/0x11c/0x103; then
read R+0x5C0 once R's table is identified from a live message. Lane
`opensource/docs/incoming/wifi-fw-arm-parity/REPORT.md` section 6. Box: pair B, our image, AP up,
wheel stopped (state8=4), one load; recovery READY; no flash/rmmod.

**Current phase (2026-12-01 00:30) - THE FIRED ARM TEST REFUTED ITS PREMISE AND FOUND A BIGGER GATE: THE
FIRMWARE IS NOT BUILDING BEACON FRAMES (round 132, attended):** PD20-ARMKEEP booted golden and
was the running image (the upload line), but the arm/enable sampler (73.1 Hz, 79 s, 5777 rows)
saw the slot arm bit set in **1 sample (0.017%)** while `state[0x60]` ran to **653** and the
band-0 MAC was enabled 76.8% of the time (armed+enabled overlap: **0**). The arm store is the
sub-3 **build path**'s only writer, so the build path ran ~once; the 653 increments were the
**busy-skip path** (`u8[dispatch+0x5C0]==2 -> CA 0xBE294 + counter++`) - the macair lane's
warning that `state[0x60]` is not a build/submit proof is now directly confirmed. **The
campaign's 460-531 "build/submit passes" never happened as builds; the emission failure is
upstream of the arm parity and the MAC TX engine, in the sub-3 build state.** PD20-ARMKEEP is
retired as an emission fix (kept as a diagnostic base). Next: the busy flag `u8[R+0x5C0]` of the
sub-3 dispatch record R (CA 0x409EA resolver, PKTRAM tables; the driver-known mctx is NOT R) and
the build-failure reason (builder CA 0xA3A00 / enqueue CA 0xBFE54; log ids 0x370/0x11c/0x103).
Two instrument fixes: the queue sampler now reads the aligned `+0xDFC` word (byte1), and the
fire wrapper aborts unless the host wlan0 is verified in monitor mode (the ch6 0-frame capture
this round had no positive control). Lane `opensource/docs/incoming/wifi-fw-arm-parity/REPORT.md`
section 5; evidence `build/linux-kbuild/waves/round132-armparity-fire/`. Box: pair B, our image,
AP up, wheel stopped, one module load; recovery READY; no flash/rmmod. Next fire is
attended-only (human at the bench, recovery READY, UART capture running).

**Current phase (2026-11-30 23:45) - THE SUBMIT CHAIN'S DEEPER CALLEES DECODED (round 131):** the
CA 0xA6F14 submit is a SMAC-message + software-queue operation that **never writes a device
register**: CA 0xB0C50 = the SMAC event-bitmap dispatch (band callback `[bandobj+0xCA0]`), CA
0xA3C4C = a per-slot object update, CA 0xB9450 = the 10-per-AC-queue flush (kick CA 0x91BB4 until
CA 0x77324 says empty; the kick chain 0x91BB4 -> 0xB8820 -> 0xB8528 is the TX scheduler), tail CA
0xB20EC (internal message 9). So the campaign's 460-531 `state[0x60]` sub-3 passes cannot
distinguish "handed to the MAC" from "lost in the firmware queue". **New read-only probe:** the
flush's per-AC pending bytes at `0x40000000+bandobj+0x6B8000+0xDFD+0x14*i` (i=0..9);
`build/q-sample.sh` samples them (the box script derives the live bandobj from `smac_gate`), and
the staged PD20 fire now runs it alongside the arm/enable sampler. All-zero during a running wheel
=> the frame dies before any per-AC queue (deeper than the MAC); nonzero => the flush/drain or the
MAC TX engine is the gate. **Start-burst model [I]:** the only armed+enabled window is the AP-start
path before the wheel's first sub-3 tick, so the per-boot burst length = the wheel phase at the AP
start (round-89's ~9 s burst vs 0 frames); PD20-ARMKEEP keeps the arm across the sub-2 start,
which should emit after the first full cycle. Lane `opensource/docs/incoming/wifi-fw-arm-parity/`
(README + the new REPORT.md; KAT 58/58). The fire is attended-only: human at the bench, recovery
READY, UART capture running.

**Current phase (2026-11-30 23:00) - THE ARM-PARITY HYPOTHESIS + THE CANDIDATE PATCH (round 130,
host-only decode + a read-only live probe):** the wheel's two halves are self-cancelling on the
base firmware. The event-0x1F sub-3 handler arms the per-slot beacon (`[slot+0x14] |= 0x20`, the
TBTT word `[slot+0x8c4] = state[0x34]` at CA `0x4C2B8`/`0x4C2CE`) and then disables the band MAC
(CA `0xBE294`); the sub-2 handler's MAC start (CA `0x4AF0C`) re-enables the MAC but **clears
exactly those two arm words** (CA `0x4B028`/`0x4B03E`, confirmed in the Ghidra decompile of
`FUN_0004af0c`). A base-firmware boot therefore never has armed+enabled at a TBTT - the concrete
mechanical candidate for "the staged frames do not radiate". **PD20-ARMKEEP** (PD4 + 6 bytes: nop
those two stores; sha256 `6e9c544c93c3e8ad40e6ebba04ebeb3160f13bb62bb0e08c2924c1fb4c536b53`) is
built, KAT-verified (46/46, lane `opensource/docs/incoming/wifi-fw-arm-parity/`), staged in
`tftp/` and packaged as the attended fire `build/bench-armparity-fire.sh --attended` with a new
~50-100 Hz arm/enable sampler (`build/arm-sample.sh`: band-0 enable `0x404C0214`, band-0 start
`0x404C880C`, slot arm `0x4004C014`, TBTT `0x4004C8C4`, `state[0x60]`, band-1 control
`0x404C4220`). The read-only live post-fire probe also closed a campaign probe gap: the AP runs
on **band 0** (`vap_add: band=0`) but every fire sampled the **band-1** enable word
(`0x404C4220 = 0x1039`); band-0's enable is `0x404C0214 = 0x0` (stopped) with the slot arm bit
clear and the wheel stopped at `state1=3, state7=4, state8=2, s60=0x27C`. **PASS of the fire =
beacons beyond the start burst AND one sampler row with arm bit5 set + `band0_enable & 0xF ==
0xF`**; a clean FAIL (armed+enabled seen, 0 frames) names the submit/descriptor path as the next
decode. The fire is attended: human at the bench, recovery READY, UART capture running.

**Current phase (2026-11-30 21:40) - the emission differential is resolved to OUR stack:** the
beacon does not radiate on our image even though PD10's wheel re-arm works and every host lever
has been exercised together (F2b arm bit, F2r real timing word `0x4004C8C4 = 0x46526400`, F2m
mask, D2 mode words, the data plane + TXQ table, a golden page, ~466 sub-3 build/submit passes -
0 frames). **The working stock's MAC registers all match ours** (mask `0xC6000002` with bit31
set, mode words `0xF3BD027B/2`, MAC enable `0x1039`, RX-mode `0x14000809`, rxctx `0x01066A60`,
timing `0x4652D013`; the chain pair differs only by BSSID), and the vendor base firmware
(`7fc87e20...`) does not complete our driver's boot (C2 timeout) - so the differential is the
clean-room driver/firmware interaction, and the round-89 emitting module artifact is lost. The
pair-A expedition is proven end-to-end (selector flip -> stock -> MQTT root -> CI barsnap +
devmem -> restore pair B). Admission: M1 exonerated, M2 standing; the client-side blocker
unchanged. See `SESSION-HANDOVER.md` sections 1, 1b, 2. The box is on pair B (6.18.60, golden
page; the AP is down after the base-fw attempt - a normal attended re-fire restores it).

**Current phase (2026-11-29 03:15): THE BEACON IS ON AIR FROM OUR STACK - the first time ever,
verified by a real external client.** The box boots our 6.18.60 image from pair B (pair A = the
2.4.15 stock with telnet/MQTT for delivery). The module load + boot ladder + C2 + AP MLME all
work; the two-cycle rung (`vap_two_cycle=1`, the key-0x0064 bind cycle before the 0x0065) opens
the beacon-staging gate G2 (`ctx+0x4B0 != 0`) and the laptop's scan finds `bench-ap` on ch 6
(BSSID 02:00:68:69:35:01, the rates IE, the DS channel IE). The campaign's long-standing
"no on-air beacon proof" question is CLOSED POSITIVE.

**Round 86 (2026-11-30 01:40, the fresh-session re-entry):** the "second chain"
(`ctx+0x2A4` = `0x40044000`) is the **RX-context block**, not a second address chain - its words
are the admission hash-head array (`0x403FC004 = 0x01066A60`), the role table
(`0x403FC008 = 0x01064260`) and the band-0 RX-mode word (`0x403FC054 = 0x14000809`, already
correct). The real 16-slot PKTRAM admission table is **fully nominal** on the current boot:
`bucket[0x109] = 0x01067260` -> entry0 `{VALID=1, band=0, bit3=1, role=0, MAC
02:00:68:69:35:01}`, bitmap `0x0001`, `bandobj+1 = 0` => **M1 (hash link/identity) is
exonerated; M2 (the hard MAC comparator) stands**. Also fixed this round: the TFTP door was
serving the stale 2.4.15 image - the 2.5.24 recovery image is armed and the card PASSES. The
M1/M2 falsifier still needs the client's auth in flight = a human-attended fire.

**Round 87 (2026-11-30 02:10, host-only):** provenance and the copy are settled - the driver
pokes `gate3e9=2` for the second set_mac post and restores 0, so the live 0 is not a skipped
branch (its own readback shows the record built), and the 0x0065 worker's MAC copy is correct at
`mctx+0x494` (`0x407D1BEC` = the BSSID; the old `vap+0x494` P14 was mis-addressed). The driver's
dmesg probe lines (`fw_mac=06:05…`, `ctx494=0`, chain idx0 word1=0) are **mis-addressed** - trust
`bar0read3`, not them. The next fire gains a precondition: capture the client's unicast auth
**on air** with a second observer before concluding anything from box-side silence.

**Round 88 (2026-11-30 02:40):** the pack's slot bitmap was mis-addressed too - the real
address is `0x40865A40` (`CA 0x001ADA40 + 0x406B8000`, live `0x0003` = slots 0+1); the published
`0x40863A40` reads 0 and drifts. Corrected in the fire recipe. The laptop-side observer
(`wifi-class-route/tools/auth-sniff.py`) is staged for the next stimulus.

**Round 89 (attended bench, 2026-11-30 03:10):** the AP line fires clean on fresh boots, and the
beacon is a **start burst** (~9 s, 89 frames) that stops at `state7=4`; F2 (`+0x8C4=0x9000`) and
F2b's arm bit do not sustain it. A station racing the burst found the BSS and sent the AUTH 3x -
the box received **none** of it, but it also never heard that station's scan probes (while
delivering another device's probe), so the **client-side TX is unverified and the admission
test is confounded** - the air-validity precondition did its job. Next: a known-good client
(phone) during the burst, with the box required to log its probe request first.

**Round 90 (2026-11-30 03:40):** round-89's client-side test was partly invalid - NM had `wlan0` on the phone hotspot (5 GHz ch 40) for some of it. Released from NM and re-tested on ch 6: the host's 2.4 GHz probes still never reach the box (while a neighbour's probe did), so the client-side 2.4 GHz TX is unverified and the admission test stays confounded. **The next fire needs a known-good 2.4 GHz client (phone or second laptop).**

**Round 91 (2026-11-30 04:10):** ch 6 is empty once the AP's burst ends (monitor: 0 frames in
45 s), so the "RX dies after the start" question is inconclusive, not confirmed. The clean
client procedure is staged: `wifi-class-route/tools/client-test.sh <client-mac>` requires the
box to log the client's PROBE before the AUTH and names which side is the gap.

**Round 99 (2026-11-30 07:40, client-side variants exhausted):** D2 mode-words, legacy rates,
pre-armed timing, wpa/iw and a PCI-level card reset all gave the same result - the box never
hears the host's frames - and on the last two boots the station could not even find the AP
because **the beacon did not radiate**. The unstable factor is the box's RF/beacon emission
(the wheel start-burst/stop), not the client. Next: the wheel re-arm firmware work; the client
test needs a boot with confirmed beacons. **Round 105 (2026-11-30 10:10, the static re-check):** another mis-addressed probe found - the
sub-3 handler writes the TBTT timing to host phys **`0x4004C8C4`** (`[[bandobj+0x2B8]+0x8C4]`,
the same base as the arm word), which reads **`0x4652d013` (nonzero)**; the campaign's F2 lever
and `smac_gate` used `0x404248C4` (a different word, reads 0). So round-63's "timing=0 root
cause" is invalid and the correct F2 target is `0x4004C8C4`. Next: decode the real word's
writers, fix the driver probe, and fire the corrected F2.

**Round 103 (2026-11-30 09:10, the PD10 fire):** the wheel re-arm WORKS (`state[0x60]` +181,
the insert-counter word +~200 in 30 s, `state1=3`, node advancing) - **but the beacon still does
not radiate**: monitor ch6 = 0 frames (the same monitor captured 176 on ch40), three scans found
no `bench-ap`. The wheel is necessary but not sufficient; the emission gate is beyond it (the
sub-3 stage/reset pair / the TX-submit path). Next: sample the MAC enable + descriptor staging
during the PD10 wheel and compare with the start burst.

**PD10 (the wheel re-arm) is KAT-verified and staged**
(`/lib/firmware/hi_wifi/FIRMWARE.PD10.bin`, sha `b9642722…`); the one-command attended fire is
`build/bench-pd10-fire.sh` (preflight, D2+F2c, 30 s beacon timeline, wheel counters).

**Round 95 (2026-11-30 05:50, the host-radio client test):** with `wlan0` released from NM and
the internet on the USB tether, the station scan found `bench-ap` repeatedly and the connect was
issued - but the box logged **zero** frames from the host MAC while receiving a neighbour's
probes in the same window. The host hears the AP; the box's RX works; the host's 2.4 GHz TX is
the blocker (it delivered probes at -32..-39 in the 2026-11-29 campaign, so this is a
host-radio state/antenna issue, not an admission result). **The M1/M2 test needs a different
known-good client (phone or second laptop).** The host phy itself allows 2.4 GHz TX
(ch6, 22 dBm, no no-IR), so the host-side silence is a radio/level fault, not a config block.

**Round 92 (2026-11-30 04:40, host-only):** the F2 timing word is a **phase indicator**, not a
config - the sub-3 beacon pass programs it from `state[0x34]` (=0x6400 here) and the sub-2 side
overwrote my F2 `0x9000` back to 0. So round-63's "timing=0" is a symptom of which wheel phase
ran last; the durable gate is the wheel insert/re-arm (state1==3 / the PD10-style work), not the
timing poke. The ~9 s start burst remains the client-test window. The burst timeline is now measurable
(`wifi-class-route/tools/auth-sniff.py -t`). The published macadmit
pack's P14 was corrected to the real copy address (`mctx+0x494`).

**Rounds 49-73 (2026-11-29, THE BENCH BREAKTHROUGHS - the goal extended to 150 rounds):**
1. **THE BEACON IS ON AIR FROM OUR STACK** - the F2c fire (clearing the wheel gate `state[0xb]` at
   CA `0x15DEE3`) made the firmware's deadline wheel insert and fire: `state1` 2->3, the wheel node
   advanced (`0x5d3e -> 0x6907 -> 0x151e6`), `state8` 0->3 (the event-0x1F sub-3 beacon pass), and
   the MONITOR captured 15/15 frames with OUR BSSID (`02:00:68:69:35:01`).
2. **THE CLIENT HEARS US AND WE HEAR IT**: the laptop authenticates toward us and its 4 probe
   requests are received/delivered (`rx_parse g1 id13 subtype 0x04, rssi -32..-39`).
3. **THE INSTRUMENT SET IS COMPLETE**: `smac_gate` (the CA lever table + the TBTT/wheel/admission
   groups), the deliver-gates counters, the in-path sampler, the `mac_timing`/`tbtt_arm`/`wheel_arm`/
   `mode_words` write levers, and the documented monitor-mode raw on-air test.
4. **THE CHAIN ADDRESS TABLE CONTAINS OUR BSSID** (slots 0/1: `0x00000200/0x68693501` both pairs) -
   the MAC's own-address match IS programmed.
5. **THE LAST OBJECT**: the RX admission/delivery of the *unassociated* client's UNICAST auth (the
   probes are delivered; the unicast is not; `entry0 +0x115=1`). The admission record/hash DB (the
   `wifi-macrx-admit`/`wifi-macadmit-final` object) and the firmware's host-list enqueue for a
   unicast from an unassociated source are the remaining decode; the stock's working band-0 is the
   reference. The host-posted mgmt frames are well-formed and posted (the carrier's `band==dst`
   constraint satisfied) but do not RADIATE (only the firmware-built beacon does) - the firmware's
   frame-submission path for host posts is the parallel last question.
6. **THE CHAIN2 FIRE (round 77)**: the second chain base (ctx+0x2A4 = device `0x40044000`, host phys
   `0x403FC000`) is ALL ZEROS and the host write is LOST (readback 0) - not host-writable via the
   direct map; the next approaches are the vendor's radio-init/self-address message (the H2D
   census), the SMAC's own chain init, or the first chain's pair-B semantics.
7. **THE F2/F2b/F2c WRITE LEVERS EXIST** (`mac_timing` +0x8C4 = 0x9000 verified; `tbtt_arm`
   0x10290d5c->0x10290d7c; `wheel_arm` state[0xb]=0; `mode_words` (0xffffffff is hardware-masked to
   0xf3ff03ff) - all RAM/register-only, restored by a reboot.

**Round-48 facts (2026-11-29 10:30) - THE ROUND-47 DEFINITIVE RESULT AND THE FULL CHAIN:**
a raw monitor-mode capture on the laptop (ch 6, 60 frames captured = the neighbours' traffic)
found **ZERO frames with our BSSID / SSID** - the box radiates NOTHING. Combined with the same
boot's `mgmt TX posted (subtype 0x05 cookie 1)` and the staged beacon descriptor (`+0x48`), the
failure is at the **MAC's transmit stage** - the host posting, the hostapd template, the RX and
the client are all proven working. The inversion is now:

`receive OK -> deliver OK -> claim OK -> post OK -> RADIATE FAIL (the one remaining step)`

The remaining lever is the firmware TX-submit staging (`CA 0x9810A` `+0x40` / `CA 0x531B0`
`+0x115`, FUN_000974c0 / FUN_00052fb4), reachable only from the firmware's own RX-handler branch
(FUN_0008f77c sites 0x8fcca/0x908bc) - i.e. the firmware must submit the frame itself. The
permanent instruments: `smac_gate` (the CA lever read), the `ap-mlme deliver-gates` counters,
the in-path sampler; the rigorous on-air test (monitor-mode raw capture) is documented. The
earlier "beacon seen in rounds 36/38" was a client-scan result and is now suspect (stale/cached);
only the monitor capture proves radiation. The bench: our 6.18.60 from pair B, gold boot, AP
MLME up, the four-gate diagnostics loaded.

**Round-39 facts (2026-11-29 04:40):** the data-path prime now RUNS end-to-end (`dp_probe` ->
`dp_setup` (rings verified) -> `dp_txq_sync` (txq_sent=1) -> `data_tx_probe` PR=0, "data-tx tx:
posts=1 probes=1") - **and the gate read after is STILL unchanged** (`+0x40=0`, `+0x115=1`).
So NEITHER host TX path (the g0/id6 mgmt carrier nor the data MSDU-ring path) writes the SMAC
lever table: the `+0x40`/`+0x115` staging is **firmware-side only** (the CPU0's CA `0x9810A`
chain / the `+0x115` indirect store at CA `0x531B0`), consistent with the bootpath lane's own
negative census. The next target is the static caller-chain re-derivation of those two sites
(the bootpath lane's `fwdis.py` at `/home/shibbityshwab/bootpath/fwdis.py`) to find the exact
firmware condition - that condition is the real remaining gate for the client's auth ACK. Also
recorded: the MAC band0 +0x00 probe reads `0x00000020`, not the vendor boot's `0x00000100`.

**Round-38 facts (2026-11-29 04:00):** the bootpath lane's `smac_gate` read-only probe is
BUILT (entry0/1 +0x40/0x44/0x48, the +0x114/115/116 bytes, the band0 MAC timing word; all via
`hi5622_reg_read_ca`) and its baseline read on the two-cycle beacon boot matches the campaign's
F1 probe exactly (`+0x40=0, +0x48=0x0201d1a8, +0x115=0x01`). **THE BOOTPATH TX-PRIME HYPOTHESIS
IS REFUTED AT THE BENCH:** the corrected g0/id6 mgmt carrier posted THREE 152-B probe responses
(cookies 3/4/5) while the gate read after was IDENTICAL (`+0x40` still 0, `+0x115` still 1) -
the carrier consumes a provider slot but never touches the SMAC per-link gate. The R1b data
prime (`data_tx_probe`) was refused rc -19 at the dp TX gate/peer decision (`peer_required=1`,
no admitted peer). So the `+0x40` staging route is neither the mgmt carrier nor the un-admitted
data path; the next targets are an ADMITTED peer + the CPU0 image's CA `0x9810A` caller-chain
re-derivation.

**Round-37 facts (2026-11-29 03:15):** the TX PRIME IS CONFIRMED FIRING - a 152-B probe
response (subtype 0x05) posted via the corrected `g0 id6` carrier ("cfg80211: mgmt TX posted
(subtype 0x05 len 152 ch 6 cookie 1 user 0x0000, corrected g0 id6 carrier)") - and the state4
per-VAP RX enable LANDS (`vap_state_syn4` posted, `mctx[0x0E]=4`). But (a) the combined
two-cycle+state4 rung WIPES the on-air beacon (the state-4 post's per-VAP start + band start),
and (b) the RX still delivers nothing (`mgmt rx_events=3 delivered=0`, `ap-mlme rx queued=0`;
the PIE RX interrupts fire: "pie-trace RXIRQ irq=29 mask=00000000 sts=00000001"). So the
remaining decode targets are the `+0x40/+0x115` gate read (the smac_gate attribute the bootpath
FIRE-RECIPE specifies - not yet in the module), the state4-vs-beacon ordering, and the mgmt
RX route/class (g1 id13 + the RX-info fields) that drops the delivered events.

**The next gate: RX delivery.** The client's wpa_supplicant authenticates and times out; the
driver's `rx queued=0` (no probe/auth delivery to the host) so the probe-response TX prime and
the auth response never fire. The likely fix is the **state4 per-VAP RX enable**
(`state4_post_start=1`, the `0x0065` body `{4}` post-start - the state4 lane's PASS was exactly
"the RX counters move on the client's auth + a delivered g1 id13 subtype 0x0b"). The stock_parity
validator forbids that knob, so the next rung = **two-cycle + state4** (test the validators'
compatibility), then re-verify with the laptop's targeted scan (the established method) and the
`ap-mlme wire` counters.

**Current phase (2026-11-29 00:20): THE DELIVERY PIPELINE IS PROVEN END-TO-END. The box now
BOOTS OUR 6.18.60 IMAGE from pair B (SSH at 192.168.1.1, OpenWrt SNAPSHOT r0-27663a0
hisilicon/luofu); pair A holds the 2.4.15 stock with MQTT 1883 + root telnet.**

HOW WE GOT HERE (this session; the full chain is ledger 2026-11-28 23:55 + 2026-11-29 00:20):
- 2.5.24 closes the campaign's access tools (telnet/MQTT/ssh) and its own upgrade path
  refuses the 2.4.15 downgrade.
- **The unlock:** serve the 2.4.15 VENDOR image as `tftp/recovery.bin` (same hboot1tag
  format; the recovery-card's 2.5.24 digest is only a pin) + reset-hold => the loader
  flashes 2.4.15 => MQTT 1883 is open => `box-provision.sh --stage base --telnetd` gives
  root telnet.
- **The pair-A trick (the vendor's own OTA):** from the running 2.4.15 (pair B, bootflag=b),
  `sysupgrade -n /tmp/sysupgrade.img` with the 2.4.15 image PRE-PLACED at that path writes
  the INACTIVE PAIR A and switches `bootflag=a` (image_demux -> /upgrade = mtd16 jffs2;
  hi_do_upgrade via /usr/bin/hi_ipc + /home/cmd/upgrade helpers). Pair B then FREE.
- Wrote our image to pair B: `mtd write kernelb` (sha `1794a531...` = the expected KSLOT)
  + `ubiformat /dev/mtd14 -y -f rootfs.ubi` (UBI_RC=0).
- **The handover is ONE command:** `ln -sf /bin/fw_printenv /tmp/fw_setenv;
  /tmp/fw_setenv bootflag b; echo 0x11 > /sys/devices/platform/sysenv/boot_reg; sync;
  reboot -f` (RUNBOOK rule: no window for the vendor pair recorder; splitting the set from
  the reboot reverts it and boots pair A).
- Booted our image: `192.168.1.1`, SSH with `.omo-secrets/router_ed25519`, kernel 6.18.60.

THE TX-PRIME FIRE (the `wifi-boot-path` root cause: the SMAC's `+0x115` gate is a CPU0 TX
handshake, cleared on submit; the stock's probe response is the prime) IS TEED UP:
1. Deploy `/home/shibbityshwab/stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko`
   (7e0b1209, 498,464 B, loadable) over `/lib/modules/6.18.60/hi5622_wifi.ko`; deploy
   `FIRMWARE.PD13R.bin` (`/home/shibbityshwab/admitpatch/`) to `/lib/firmware/hi_wifi/`.
2. Load ONCE with the ap-mlme H2 line + `stock_parity=1 ap_mlme=1 mgmt_tx=1 mgmt_filter=1
   rx_parse=2 allow_frames=64` (recipe chain: `wifi-ap-mlme/FIRE-RECIPE.md` H2-H4,
   `wifi-state4/FIRE-RECIPE.md` H3/H3b, `wifi-stock-parity/FIRE-RECIPE.md`,
   `wifi-boot-path/FIRE-RECIPE.md` R1).
3. The state4 H3 golden boot ladder + the slot-zero write `0x407D0AEC = 0` + the hostapd
   guard AP + the client. **Read `entry0+0x40 != 0` and `+0x115 == 0` after the probe
   response (R1 pass) — that opens the ACK.**
GAP before the fire: the OLD overlay carried `/root/bar0read3`, `/root/bar0write3`,
`/root/apstart-guard.sh`; the new image's overlay is fresh. `bar0read3` survives at
`tftp/bar0read3`; `bar0write3` + `apstart-guard.sh` are NOT on the host (only ever on the
box) => rebuild/relocate them first.

THE PUBLICATION TRACK remains parked per the owner.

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
