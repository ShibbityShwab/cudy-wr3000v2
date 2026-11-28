# TOOLING — what to reach for BEFORE writing a script

**Read this before any reverse-engineering or static-analysis task.** The default failure mode
in this project was writing bespoke capstone walkers for questions that a real tool answers in
seconds. Rule: **if a question is "who calls X", "what writes Y", "decompile Z" — use Ghidra or
rizin; if it is "scan these bytes for constants/patterns" — use the lane tools or a short capstone
script only.**

Everything below is installed on the workstation. Nothing here needs the router.

## The first stop: Ghidra headless (the decompiler + the xref database)

Ghidra 12.2 + JDK 25 are installed at `/opt/ghidra_12.2_PUBLIC`; wrappers are
`/usr/local/bin/ghidra-headless`. It analyzes the whole firmware in ~36 s and dumps every
function as decompiler C:

```bash
# The pinned vendor firmware (CAs = file offset + 0x40000; base 0x40000)
ghidra-headless /tmp/ghfw proj \
  -import /home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin \
  -processor ARM:LE:32:v7 -loader BinaryLoader -loader-baseAddr 0x40000 \
  -scriptPath "$PWD/tools/ghidra" \
  -postScript DumpFuncs.java /tmp/ghfw/dump.c -deleteProject

# A kernel module (has symbols/DWARF; no loader args)
ghidra-headless /tmp/ghproj proj2 -import /lib/firmware/.../hi5622_wifi.ko \
  -scriptPath "$PWD/tools/ghidra" -postScript DumpFuncs.java /tmp/proj2/dump.c

# One function named out_decompiled.c (the 4th arg filters)
ghidra-headless /tmp/ghfw proj -import <fw> -processor ARM:LE:32:v7 \
  -loader BinaryLoader -loader-baseAddr 0x40000 \
  -scriptPath "$PWD/tools/ghidra" -postScript DumpFuncs.java /tmp/out.c 0xB9780
```

**Gotchas (these have bitten lanes):** Ghidra 12.2 *requires* JDK 25 (it silently prompts for a
JDK path otherwise — looks like a hang); the raw-firmware import needs the explicit
`-processor ARM:LE:32:v7 -loader BinaryLoader -loader-baseAddr 0x40000` or every address is
wrong; a decompiler dump is **line-oriented C, not an address index** — for the xref graph use
the project's own Ghidra API via a postScript or rizin.

## The second stop: rizin / rz-bin (instant xrefs, no project)

```bash
# find callers of a CA in the raw firmware (rizin binds the base; -b 32 -a arm -e asm.arch=arm)
rizin -q -b 32 -a arm -e asm.arch=arm -e asm.bits=32 \
  -c 'e io.va=true; e search.in=io.maps; e anal.hasnext=true; aaa; s 0xB9780; axtj' \
  -m 0x40000 /path/to/FIRMWARE.bin

# strings that matter (the log ids, the format strings) — plain strings, but scan the right file
strings -a -t x FIRMWARE.bin | sed -n '1,200p'
```

Tools already proven on this project: **`tools/ghidra/DumpFuncs.java`** (the decompiler dump) and
**`tools/ghidra/FindAbort.java`** (the reference walker). For the vendor `.ko` (has symbols):
`arm-none-linux-gnueabihf-objdump -d` and `nm` are enough for single functions.

## Everything else that exists — use it or don't, but know it exists

| Tool | Where | Use it for |
| --- | --- | --- |
| `arm-none-linux-gnueabihf-{objdump,gdb,nm,readelf}` | `build/linux-kbuild/toolchain/bin/` | kernel-module disassembly (symbols!), remote gdb over the bench link |
| **qemu-system-arm** | `/usr/bin/qemu-system-arm` | emulating the ARM side of a binary/loader in isolation (no SoC model) |
| **binwalk** | `/usr/bin/binwalk` | the firmware/rootfs image layout questions |
| **capstone 5.0.7 + pyelftools** | `.provision-venv/bin/python` | single-function decode, ELF section maps — *not* whole-image xref work |
| `tools/extract_firmware.py`, `tools/luadump.py`, `tools/scan_image.py` | `tools/` | firmware unpack, Lua bytecode, image scans (already solved — do not rewrite) |
| `tools/rsh.sh` / `tools/rscp.sh` | `tools/` | the bench link (device work; human-attended only) |
| `tools/uart-capture.sh` | `tools/` | read-only UART (host TX is dead — never attempt it) |
| the web (`web_search`/`web_fetch`) | the harness | vendor SDKs, HiSilicon public docs, chip errata — ask before spending hours on a memory layout |
| **The lane tools already written** | `opensource/docs/incoming/*/tools/` | encode/decode helpers, KATs, fwdis/litscan/xref tools — **grep the lanes before writing a new one** |

## How to use this file (the process fix)

1. **Any lane or agent prompt that involves RE/static analysis must start with: "Read `TOOLING.md`
   first; use Ghidra/rizin for xref/decompile work."**
2. If a lane writes a >40-line bespoke disassembly walker, that is a signal it ignored this file —
   stop it and point it here.
3. When a lane builds a genuinely reusable decode helper, put it under its lane's `tools/` and
   name it in this table.
4. Never let a lane claim "hardware-internal" without a Ghidra/rizin xref census in the evidence.

## Session start (the Lead)

```bash
# the prepped decompiler dump of the pinned firmware (36 s; re-run after a new pinned image)
ls /tmp/ghfw/dump.c || ghidra-headless /tmp/ghfw proj \
  -import /home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin \
  -processor ARM:LE:32:v7 -loader BinaryLoader -loader-baseAddr 0x40000 \
  -scriptPath "$PWD/tools/ghidra" -postScript DumpFuncs.java /tmp/ghfw/dump.c -deleteProject
```
