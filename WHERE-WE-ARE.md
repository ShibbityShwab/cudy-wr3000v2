# WHERE WE ARE (one screen)

**Updated:** 2026-12-06 00:30. Bench reversal, Phase 8: the data-class TX completion wall.

* Closed: firmware D2H deposit (F1b), auth TX (A28), client authenticate+associate (A30),
  data-TX lane heal (A33), per-station queue-key decode (A34/A35), per-STA TX context
  family (A37 fire: b29 0x00 -> 0x0C).
* Refuted: queue-key-only (A35 FAIL), schedule-handshake-only (A39 FAIL/H4 refuted).
* Current wall: the firmware HAL builder stops at its BAND stage (state 0x20, submit=0)
  before submitting a data request; the user-1 ring is never consumed (rptr=0).
* Last fire (A43, valid): the vendor 0x0077 parity frame alone did not unblock it; the A43
  witnesses show all four group counts zero and vap144c=0x00 (the rate-context input gap).
* Next: A44 decode of those zeros -> minimal default-off fix -> audit -> one attended fire
  (round296-a44). PASS-STEP = builder submit>=1 + u1t0 rptr>0 + eapol msg1 completed +
  client EAPOL-Key RX; PASS-FULL = CTRL-EVENT-CONNECTED.
