# STATUS (one page, <=80 lines)

**Updated:** 2026-12-07 15:45 (real host clock; continuous campaign per operator instruction -
"keep going till the project finishes". Goal re-armed/re-scoped to FINISH THE PROJECT.)

## Where we are

Bench reversal, Phase 8 (data-class TX / WPA2 4-way) -> now the **data-class radiation wall**.
The A55 series established by evidence: the AP is a valid AP (client authenticates + associates),
the per-TID BA/rate install is consumed (probe posted, f1=0x02/ff=0x02/+0x103=0x01/+0x106=0x0040),
the 0x00E3 rate-vector config lands (b32a=0x07/u328=0x0EFF), the C0 data-class control posts - but
**NO data-class frame is ever seen on air** while management radiates normally. The A55i fire (the
first with a working in-window witness instrument) proved the data-class descriptor REACHES and
MOVES the TXQ/handoff (TXQ count 0->1, head/tail advanced) yet nothing radiates; the static
rate-context block we instrumented reads UNPOPULATED (mapping works, ref nonzero), so the per-TID
class/rate attribution is still OPEN. Two hypotheses: (a) the descriptor rate/format is still
zero/absent (PHY class 0), or (b) the drop is below the TXQ in baseband/TX-FIFO/PHY.

## Last result (A55i fire, round317-a55i, 2026-12-07 15:29-15:33)

* Verdict INVALID (D-PKG: missing W4) - the ONLY blocker was the A53 W4 row-name (the wrapper
  grepped old `tx-witness logstore:` while A55i emits `tx-witness logstore-window:`); fixed in the
  staged round318-a55j package.
* Lane green: A28 valid=1 (auth_posts=35, assoc_ok=1, probe demoted to witness), install
  f1=2/ff=2/103=1 +0x106=0x0040, CFG b32a=0x07/u328=0x0eff, C0 proven (posts delta=2, eapol
  delta=0), MON state 4 (beacon-proven), A52 prefire 13.29 s under the new documented 20 s guard.
* The four RAW witness rows (in-window, samples=5): W-CLASS ref=7009481d but idx0/idx1 status=0
  and selectors all zero (static block unpopulated); W-TXQ moved=1 (class-0 count 0->1, head/tail
  advanced); W-LS mode=0 state=empty ids=none (no MAC gate log); W-RINGCTL masks 0 deposit=none.

## Next action

1. Two host-only decoders are IN FLIGHT:
   * class-obj-decode: where the live per-TID class/rate actually lives + the request-object
     pointer chain so req+0xA0/req+0x95/req+0xB4 can be witnessed (or a real host lever).
   * txfifo-decode: trace from the TXQ consumer to baseband/TX-FIFO/PHY - the exact stop point where
     a dequeued data descriptor can vanish + the read-only witness recipe.
2. Implement the resulting fix behind a default-off param (impl2), rebuild module/deploy/patch,
   stage the next fire package (round318-a55j already carries the W4 row-name fix), independent
   audit, ONE attended fire.
3. PASS-STEP = client EAPOL-Key RX>=1 and msg1 completion>=1; PASS-FULL = client
   CTRL-EVENT-CONNECTED (WPA2 4-way complete). Then: multi-client/robustness, OpenWrt
   target/DTS/image recipe, documentation, upstream pieces.
4. No blind config keys / no firmware patch without owner approval; every one-page claim must cite
   the opened artifact.

## Gates and pins (current)

* module `863ea571...` 2,061,360 B (109 params); deploy `d4fdb54c...` 626,756 B (109 params);
  patch 0037 `f058b7db...`; build.sh `ebcd363f` (EXPECT_PARAMS=109); run-kat `f0d9a6a4`.
* Last frozen fire package: round317-a55i (wrapper `15290050...`, rung `e5570428...`, manifest
  `6c7c8b57...`); staged next: round318-a55j (A53 W4 accepts the logstore-window row).
* Bench: link PASS, recovery door READY, operator at the bench; UART read-only; no rmmod; no flash
  writes; A49 restore point round298-a48.
* A55f/A55g evidence: build/linux-kbuild/waves/round316-a55h/ and round317-a55i/ (fire.log,
  a28/h2d_status.txt + a28/dp_tx_status.txt raw rows); A55f: round314-a55f/.
