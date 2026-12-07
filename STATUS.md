# STATUS (one page, <=80 lines)

**Updated:** 2026-12-07 16:20 (real host clock; continuous campaign; goal = FINISH THE PROJECT).

## Where we are

The data-class radiation wall mechanism is now PROVEN end-to-end [V]: our data-class descriptor is
built with rate=0x0000 and fmt=0x0000, so the hardware - which does fetch and consume it - emits no
PPDU. Root cause: the firmware per-user band rate-context was NEVER initialised (D-NOCTX), because
the initializer runs only from firmware RX mgmt/BA handlers and our clean-room driver runs AP MLME on
the host. No class/rate => FUN_000D6326 returns 0 => req+0xA0=0 => desc+0xCC=0/desc+0xE4=0.

## Last result (A55j fire, round318-a55j, 2026-12-07 16:11-16:16)

* Verdict INVALID on package gates (the unbudgeted witness block truncated the later W3B/w3b-ext/CFG/
  A51 rows -> CFG_OK=0; A51 bodies missing) - the raw witness rows are intact and decisive.
* W-DESC2 [V]: `ac0{h=0101cf48 t=0101d068 cls=0 cnt=0 rate=0000 fmt=0000 pl=010ebec6 ...}` - the
  live data-class descriptor carries a ZERO vector (mgmt nodes carry desc+0xCC=0x0040).
* W-CLASS2 [V]: `slot@BF2C=00000000 idx=0 alloc=0 scan_st1=0 ... reason=slot-record-zero
  reason=ctx-init-never-ran` - no per-user band rate-context exists.
* W-TXQ2 [V]: band object B=0x00174bf0, ctrl mode=1 cap/entry=4; producer doorbell/consumer index
  advanced (cs 0x8002 -> 0x8003), head/tail moved, count 2->1 => HW fetched/consumed the descriptor
  (H2 refuted). Lane green: A28 valid, client auth+assoc, probe posted, C0 proven, MON state 4,
  prefire 13.x s under the 20 s guard.

## Next action

1. `ctxinit-decode` (in flight): find a HOST-side trigger for the firmware rate-context init - the
   stock-vs-ours H2D parity of the AP-start user_cfg family (esp 0x07D5 body: vendor mode 0x0A + HT
   handles vs ours 0x02; worker CA 0x83F4C) and any per-STA rate/context message the vendor sent that
   we do not; plus the firmware-patch fallback design (owner approval required).
2. `impl2` A55k (in flight): witness page-budget/emission fix so W3B/w3b-ext/CFG/A51 rows survive next
   to the big witness rows; params 109, no lever.
3. When the decode returns: implement the trigger/lever behind a default-off param, rebuild/stage,
   independent audit, ONE fire. PASS-STEP = client EAPOL-Key RX>=1 + msg1 completion>=1; PASS-FULL =
   CTRL-EVENT-CONNECTED. If no host trigger exists, the decision becomes firmware-patch approval vs the
   0x07D5 parity experiment - owner call.

## Gates and pins (current)

* module `70eaca2c...` 2,069,836 B (109 params); deploy `b67c7572...` 631,316 B (109 params); patch 0038
  `5f583729...`; build.sh `ebcd363f` (EXPECT_PARAMS=109); run-kat `263a84cd`.
* Last frozen fire package: round318-a55j (wrapper `0775cf3c...`, rung `7f7c42dd...`, manifest
  `7c2d1a54...`); next package: round319-a55k (A55k budget fix + the new host lever if decoded).
* Bench: link PASS, recovery door READY, operator at the bench; UART read-only; no rmmod; no flash
  writes; A49 restore point round298-a48.
