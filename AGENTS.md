# PROJECT KNOWLEDGE BASE

**Updated:** 2026-11-18
**Read first:** `BENCH-FACTS.md` (physical invariants), `STATUS.md` (only live state),
`RUNBOOK.md` (procedure), `LESSONS.md` (rules that cost fires), `TOOLING.md` (RE tools —
**read before any static analysis**; Ghidra/rizin exist and are fast).
**This file holds no volatile state.** If a state claim appears here, it is a bug: fix the
doc instead of acting on it.

## OVERVIEW

Offensive-research notebook for a Cudy WR3000 v2.0 router, HiSilicon luofu v2-class board:
Hi5671YV200 SoC (2x Cortex-A9), Hi5622v100 Wi-Fi, 128 MB NAND, 128 MB DDR3, stock OpenWrt
22.03.6 on kernel 5.10.201. The enclosure label may say WR3000 v1; the PCB is the luofu v2
design, **not** the MediaTek MT7981 v1. Read `HARDWARE-IDENTITY.md` before any UART/firmware work.

Two tracks, deliberately separated:
1. **Bench reversal** (`PLAN-FULL-REVERSAL.md`): our clean-room Linux 6.18 kernel + clean-room
   hi5622 Wi-Fi driver on this unit (the vendor-userspace hybrid line is history). Live state and
   the next action: `WHERE-WE-ARE.md` -> `STATUS.md` -> `DECISIONS.md`.
2. **Upstream submission** (`opensource/docs/ROADMAP-OPENWRT.md`): own OpenWrt target,
   clean-room drivers, accepted in `openwrt/openwrt`. **The target scaffold already exists**
   (`opensource/target-skeleton/` = `hisilicon/luofu`, 77 files; board DTS; image recipe; 66-patch
   stack incl. the v2 30-patch review form; see `opensource/upstream/SUBMISSION-STATUS.md` and
   `incoming/upstream2/`, `upstream-v4/VERIFY-COMPILE.md`, `upstream-v4/VERIFY-IMAGE.md`). It is
   **not upstream progress yet**: no target PR is posted/accepted, no target-built image has ever
   booted on the device end to end (Path A rootfs-only bench install was executed; Path B bootstrap
   never run), Wi-Fi has no upstreamable driver (closed firmware) and stays research-only, the GPL
   source request is unanswered, and the published submodule history is not clean (publication NOT
   READY). Do not present bench gates as upstream progress. The a117 lane audit (REPORT 519,
   DECISIONS D188) sets the next deliverable: PR-1 posting-package refresh, then one attended Path-B
   bootstrap acceptance.

This repository is an **intentionally public research notebook** (`PUBLISH.md`): the ledger,
tools, negative results and analysis are published on purpose; the curated public repos are this
notebook, `cudy-wr3000v2-openwrt` and `cudy-wr3000v2-cve` (`PUBLISH.md`). The `opensource/`
submodule is the superseded legacy half (its pre-policy history is not clean). Two standing
controls apply: **no secrets in tracked text** (live values from gitignored `.omo-secrets/`;
placeholders only) and **no vendor binaries/blobs in tracked text** (vendor-derived artifacts
stay local and gitignored). Pre-policy public history is not
clean - it still carries an older lab credential and vendor objects until an optional history
purge; `PUBLISH.md` states that, and "public" never means "safe to paste a secret".

## START OF SESSION (do this, in order)

1. `tools/session-brief.sh` - one-screen git/doc/bench state, including warnings.
2. Read `BENCH-FACTS.md`, then `STATUS.md` (only `## Next action`), then `LESSONS.md`.
3. If the task is reverse-engineering/static analysis: read `TOOLING.md` first — Ghidra
   headless (the 36 s firmware decompiler dump) and rizin (instant xrefs) are installed;
   never hand-write a whole-image disassembly walker without checking them.
4. If the task touches the device: `tools/bench-link.sh` must PASS and the recovery door
   must be READY (`tools/recovery-card.sh`). No human at the bench = no fire.
5. Never trust memory, chat history, or a doc's stale paragraph over a live check. The newest
   dated `mem-entries.md` entry wins over any older claim; `STATUS.md` wins over
   `CURRENT-TRUTHS.md`, `README.md`, and `PLAN-FULL-REVERSAL.md`.

## HARD RULES (physical - breaking one has stranded the box)

- **UART is READ-ONLY.** Router TX reaches the host with the swapped pins; host-to-router TX is
  dead (burnt resistor) and must never be attempted. No typing, no `echo`/`printf` to the tty,
  no `screen`/`minicom`/`picocom`, no U-Boot abort-key floods, no read-write tty open
  (the `3<>` form). Capture with
  `tools/uart-capture.sh` (read-only) and to an absolute path.
- **Bench link:** router LAN port `eth2` <-> the host's bench USB-Ethernet. **Identify it by
  MAC `00:e0:4c:68:02:14`, not by name** - the current name is `enp103s0u1u3` and it changes
  across boots (the phone tether is a DIFFERENT adapter and must never carry the 192.168.1.x /
  192.168.10.x addresses - a fire on the tether has no recovery door). Keep it
  NetworkManager-unmanaged with `192.168.1.88/24` (TFTP recovery) and `192.168.10.44/24`
  (vendor LAN). Check/fix with `tools/bench-link.sh` (it detects the MAC).
- **Recovery is physical:** power-off + RESET held through the counter + TFTP
  (`tools/recovery-card.sh`). An agent cannot recover alone; every fire is human-attended with
  the recovery door armed first.
- **No blind flash writes:** the slot pair and handover must be validated
  (`tools/fire-preflight.sh` + `tools/fire-device.sh`), and `STATUS.md` must name the delivery
  plan. A fire written to the wrong slot or with the wrong handover costs a recovery cycle.
- Never flash a WR3000 v1 / MediaTek image.
- Never write CA `0x400392f0`. Never read the RC misc window `0x10161000`. Never `rmmod`
  the vendor modules.
- Never replace `/etc/rc.d/luofu` wholesale; `hi_kpinctrl` is load-bearing.
  `tools/check-init-shadow.sh` must PASS before any fire (it is a source guard, not an
  artifact proof).
- Snapshot calibration before an experiment; never restore without a verified
  `MANIFEST.sha256`. A snapshot marked incomplete must not be applied.
- Never commit credentials or vendor binaries/objects. Live values come from `.omo-secrets/`
  (gitignored); tracked text carries placeholders, and per-unit MAC/serial values use
  documentation examples. The published `opensource/` half must never contain vendor `.o/.ko`,
  firmware blobs, calibration data, or extracted DTS. A public notebook makes this a security
  rule, not a tidiness rule: if a secret lands in a tracked file, redact HEAD, append the
  exposure to the ledger, and rotate it (`PUBLISH.md`).

## ENVIRONMENT (THIS CHECKOUT)

- Linux workstation, repo root here. Device `root@192.168.10.1`; key
  `.omo-secrets/router_ed25519`; use `tools/rsh.sh`/`tools/rscp.sh`.
- Python: `.provision-venv/bin/python` for the dependency tools
  (`tools/requirements.txt`; stock `python3` is 3.14 and lacks the packages).
- Kernel working tree: `build/linux-kbuild/linux-5.10.201` (gitignored, source of truth).
  Tracked mirror: `tools/lab-src` (`tools/check-lab-src.sh`).
- Toolchain: `build/linux-kbuild/toolchain/bin/arm-none-linux-gnueabihf-`.
- Slice build: `build/linux-kbuild/build-3dl.sh` (zImage + `luofu-r116.dtb` + fixed 40,732-byte
  trailer). The trailer is local evidence only and must never be rebuilt from an arbitrary slice.
- Fire entrypoint: `tools/fire.sh` (preflight-gated). Per-phase scripts under
  `build/linux-kbuild/` are gitignored.

## WHERE TO LOOK

| Task | Location |
| --- | --- |
| Physical facts, UART, bench link, recovery, slots | `BENCH-FACTS.md` |
| Live state, gates, blocker, next action | `STATUS.md` |
| Build, fire, readout, recover | `RUNBOOK.md` |
| Durable rules | `LESSONS.md` |
| RE/static-analysis tooling | `TOOLING.md` (Ghidra headless, rizin, the lane tools) |
| Claim -> artifact -> regeneration | `EVIDENCE-INDEX.md` |
| Bench reversal plan | `PLAN-FULL-REVERSAL.md` |
| Publication policy, curated repos, licenses | `PUBLISH.md` |
| Upstream roadmap / GPL request / publication | `opensource/docs/` |
| Session brief / checks / teardown | `tools/session-brief.sh`, `tools/check-repo.sh`, `tools/bench-teardown.sh` |
| UART capture (read-only) | `tools/uart-capture.sh` |
| Fire gate / recovery card | `tools/fire-preflight.sh`, `tools/recovery-card.sh` |
| Kernel source (live / tracked) | `build/linux-kbuild/linux-5.10.201` / `tools/lab-src` |
| Firmware unpack / Lua bytecode | `tools/extract_firmware.py`, `patched/`, `tools/luadump.py` |
| History (not instructions) | `docs/archive/README.md` |

## CONVENTIONS

- The ledger is append-only: append a dated entry to `mem-entries.md` and regenerate the index
  with `python3 tools/gen-ledger-index.py`. The newest dated entry wins.
- Evidence goes under `build/` (gitignored); phase evidence in
  `build/linux-kbuild/waves/<phase>/`, console captures in `build/uart-logs/`. `/tmp`
  is not evidence. If a claim matters, add it to `EVIDENCE-INDEX.md` with a regeneration command.
- End of session: `tools/bench-teardown.sh --apply` (drop stale log writers/HTTP servers;
  leave TFTP only if a recovery is genuinely armed), regenerate `STATUS.md`, add the ledger entry,
  run `tools/check-repo.sh`, commit.
- Scratch and retired tools live in `tools/archive/`. `docs/archive/` is history; do not act on it.

## PROCESS RULES (added after the 2026-12-03 adversarial audit)

These are durable workflow rules, not bench physics. The audit (see `AUDIT-2026-12-03.md`) found the
process, not the engineering, is the bottleneck: 3 days, 11 fires, 0 decisions; summaries over-claimed;
docs outgrew their owner.

1. **Decide before decoding.** Every session starts by recording the owner's decision in
   `DECISIONS.md`. The AI's job before that is to reduce decision cost (one page, <=3 options, one
   recommendation) - not to produce new hypotheses or probes. After a decision: freeze decode for the
   session unless a fire/read produces a new artifact.
2. **A claim is only as good as the file the verifier opened.** Every [V]/[V*] claim must name the
   exact file/command opened to verify it. Never promote a decoder's narration into the one-page
   truth without opening the cited artifact (this produced the false mode-word claim on 2026-12-03).
3. **Verification is asymmetric on purpose.** Independent audits every 5th instrument patch, and a
   30-45 min independent address/read-only audit of the final probe before it is fired. The V-*
   verifier pattern stopped at Phase 2 and the records show it (patch 0009 shipped wrong addresses;
   0010 was never independently audited).
4. **One truth doc, five entry points.** `WHERE-WE-ARE.md` (<=60 lines), `STATUS.md` (<=80 lines,
   history rotated to `docs/archive/`), `DECISIONS.md` (short), `next/FIRE-QUEUE.md` (<=120,
   operational), `BENCH-LOG.md` (one line per fire). Everything else is append-only reference
   (`REPORT.md`, `mem-entries.md`, `EVIDENCE-INDEX.md`) - never reading material.
   Status updates are 10 lines: phase -> did -> found -> decision needed -> next -> evidence path.
5. **Record decisions, not just findings.** One line per fire in `BENCH-LOG.md`; every decision in
   `DECISIONS.md`. A phase ends at a decision, not at a report; no "final pins" reports.
6. **Say what a run is.** A run interpreting box-side silence must state its evidence class: on-air
   capture (client auth, DA=AP, subtype 0x0b) vs "box-side only". Never print "VALID RUN" for a run
   where zero client scans happened.
7. **Timestamps are git-derived from now on.** The late-Phase entries were written from relative
   ordering and drifted ~90 min ahead of the real clock; `check-repo.sh` trusts text dates. New
   entries use the real host clock; if a correction is needed, say so in the entry.
8. **Reproducibility is part of the answer.** The buildable tree is untracked and `build/` is
   gitignored (~370 GB): track a rebuild recipe + committed patch series + a small evidence snapshot;
   do not rely on a single copy of raw evidence.
9. **Secrets/identifiers never ship in tracked text.** Per-unit MAC/serial values use documentation
   examples; if one lands in a tracked file, redact HEAD and note it in the ledger (PUBLISH.md).
