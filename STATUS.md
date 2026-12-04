**Updated:** 2026-12-04 15:20 +07 (REAL host clock; **F1b CLOSED THE DEPOSIT WALL; ON AN ENTRY BOOT THE CLIENT
AUTH IS DELIVERED AND THE AP MLME ANSWERS IT (auth_rsp_tx=2); the LAST WALL is the auth-response TX**;
A28 fix built, independent audit in flight; owner decision = D6(a), one attended entry-witness fire)

# STATUS - current state (one page; history is in docs/archive/STATUS-history-2026-12-03.md)

Read in this order: this page -> [WHERE-WE-ARE.md](WHERE-WE-ARE.md) (plain-language truth)
-> [DECISIONS.md](DECISIONS.md) (the open calls) -> [BENCH-LOG.md](BENCH-LOG.md) (fire index)
-> [next/FIRE-QUEUE.md](opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md) (operational).

## One paragraph

Clean-room Linux 6.18 kernel + hi5622 Wi-Fi driver; the AP radiates. The bounded **F1b firmware patch**
(built on PD4, cap 8 msgs/call; staged `bac39a19…`) closed the A22 D2H deposit wall: on an
entry-witness boot (round285-f1b3) the client auth reached the CPU0 auth block, was deposited, was
delivered to the host, and the in-driver AP MLME **built and posted 2 valid open-system auth responses**
(`auth_rsp_tx=2`, g0 id6, SR0 slots 8/9). The client still times out: those two posts produce no
`mgmt TX completion event` (probe responses do). A27 decoded the last wall as the **TX handshake/window**
(per-class credit byte + per-link window/staged descriptor) plus the vendor ctl parity bytes
(`ctl[4]=0x01, ctl[5]=subtype`) dropped by the Dec-2 rewrite. The A28 fix is built (param default-off;
readout rows added); an independent audit is running; then ONE attended entry-witness F1b fire.

## Build / artifact (A28)

Module `17ffc5ec…` (1,917,024 B, **95 params**), deploy `6d0e9001…` (564,392 B); patch 0013
`e9898c20…` (additions-only, 5 hunks); build gate EXPECT_PARAMS=95; KATs 116/87/85; two identical
clean builds. New param `mgmt_ctl_parity` (default 0 = accepted line byte-identical; 1 = vendor ctl
parity). New readout: `smac_gate` tx-q5 head/count/credit rows (+0xD78/+0xD80/+0xE61); the
`tx_status_0x1f3` line already existed in `cfg80211_status`. Fire line wired: `MGMT_CTL_PARITY=1`,
`KEEPALIVE_MS=1000`, `KEEPALIVE_SHAPE=0`, F1b image; rung `54ce9ca5…`, wrapper `3845bf25…` (gitignored).

## Bench state

Box up on the round286 F1b boot (module loaded, emission window over); recovery door READY; no UART
transmit. Latest fires: rounds 280 (F1 invalid/build-base), 281 (PD4 control PASS), 283/285/286
(F1b; 285 = the entry-witness breakthrough), 284 (F1b no-entry). Any fire is human-attended, recovery
door armed, UART read-only.

## Next action

1. A28 audit (a28-verify) -> GO/NO-GO; MUST-FIX if any. 2. If GO: one attended **entry-witness** F1b
fire with `mgmt_ctl_parity=1` + keepalive 1000/shape 0; PASS = the client moves past authentication or
an `0x01f3` completion pairs the AUTH posts; FAIL = unchanged; INVALID = gates/sha/no entry witness.
3. If the TX reads show queued-but-never-fetched, staged next = firmware-side bounded patch
(queue-drain early-out CA 0xB88E4 / SMAC handshake CA 0x11CA2E).

## Traps (do not re-litigate)

* Mode-word entry/no-entry correlation is dead; do not write band0+0x50.
* The unbounded F1 image is abandoned; round280s INVALID was a build-base error (vendor stock instead
  of PD4), not F1 corruption. F1b is the valid image.
* Do not call a run VALID without the INVALID-gate readpack (golden hs, page_lost, H2D lane, sha).
* `role_temp_write` is not a role write; admission pool is 16 slots, not 128.
* Timestamps before 17:50 on 2026-12-03 were drifted; trust git/live clocks over text dates.

## Record pointers

WHERE-WE-ARE.md (one-page truth) | DECISIONS.md (D6/D7/D8) | BENCH-LOG.md rows 0-15 |
next/trackA/A22 (deposit stop), A24 (F1), A26 (F1b), A27 (TX wall), A28 (fix) | lane REPORT 302-309 |
EVIDENCE-INDEX EV-478..486.
