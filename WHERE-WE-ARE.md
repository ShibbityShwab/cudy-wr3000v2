# WHERE WE ARE (one screen)

**Updated:** 2026-12-06 13:30. Bench reversal, Phase 8.

* **MAJOR MILESTONE (A49 fire): the data-class TX path submits.** The HCC g0-id2 band-context
  fix (0x2BD selector + 0x321 block MAC) made the firmware HAL builder submit (5825) and the
  per-station-user ring consume frames (rptr=3); hostapd EAPOL-Key msg1 RING/DMA-completed 3x
  (131 B MPDUs queued), but AIR DELIVERY IS UNPROVEN (A50 corrected the earlier overclaim - the
  completion is a device-rptr read and the client saw no EAPOL).
* Closed before it: D2H deposit (F1b), auth TX (A28), auth+assoc (A30), data-TX lane (A33),
  queue key (A34/A35), per-STA context (A37), schedule handshake (A39-A41), band stage
  (A43-A49).
* Remaining wall: the client associates but never processes/answers msg1 (no EAPOL-Key RX,
  no msg2). A50 is analyzing delivery vs processing and will design a fire with a client-side
  802.11/EAPOL capture on the host wlan0.
* Next: A50 result -> either finish the 4-way (then PASS-STEP/FULL) or the indicated minimal
  default-off rate-context/IE-parity fix (params 106) + audit + one fire.
