# WHERE WE ARE (one screen)

**Updated:** 2026-12-06 01:00. Bench reversal, Phase 8: the data-class TX completion wall.

* Closed: firmware D2H deposit (F1b), auth TX (A28), client authenticate+associate (A30),
  data-TX lane heal (A33), per-station queue-key (A34/A35), per-STA TX context family
  (A37 fire: b29 0x00 -> 0x0C).
* Refuted: queue-key-only (A35), schedule-handshake-only (A39 fire, H4).
* Current wall: the HAL builder stops at its BAND stage (state 0x20, submit=0); the user-1
  ring never moves (rptr=0).
* Last fire (A45, valid): the walk fast-path resolves uid=1 with a live rate row [I], yet the
  builder still takes the band-failure branch; witnesses show the zero HT/VHT/HE blocks, zero
  band entries and the svi class state (3e2=0x0fff) as candidates; the 0x0077 effect is
  unmeasured [U].
* Next: A46 decode of the band-stage gate -> minimal default-off fix (params 104 -> 105) ->
  independent audit -> one attended fire (round297-a46). PASS-STEP = submit>=1 + u1t0 rptr>0
  + eapol msg1>=1 + client EAPOL-Key RX; PASS-FULL = CTRL-EVENT-CONNECTED.
