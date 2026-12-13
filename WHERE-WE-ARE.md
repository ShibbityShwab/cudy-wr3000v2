# WHERE WE ARE (one screen)

**Updated:** 2026-12-13 20:05. Local-firmware lane (scope A, D332); upstream parked (D297).

* **What works:** on a high-activity boot, our 6.18.60 image + A118 driver (module `bffe25d5`/121) starts the AP, puts EAPOL msg1 on air, completes the WPA2 4-way and connects the client (A33 PASS-FULL).
* **What does not:** boot-class variance (LOW-emission boots fail at msg1/client auth) and high-activity boots that stall at msg3=0. Honest M1 retry-v3 rate: **7 PASS-FULL / 21 counted attempts**. Data plane (ping) stays a documented firmware-side blocker beyond scope A; WPA3 is out of scope (documented negative).
* **Firmware-patch lane:** NO-GO on current evidence (D368). The firmware OAM dev-log channel is boot-only (D360).
* **Last experiment (corrected):** the owner-approved host levers (`data_tx_mirror`, `ap_mlme_rate_word`) did apply, but all 7 fires were non-PASS-FULL, so the data-plane test never ran; the 4-way msg3 wall did not move. See REPORT 741 / D371 - the earlier "data-plane negative" over-reached and is retracted for that half.
* **Next:** owner decision A/B/C/D (D371); A (recommended) = finish the lever test under retry protocol v3 until one PASS-FULL boot, then judge A96/A53 W7.
* **Bench:** link PASS, recovery READY, box up on our image (running F3-2 lever module; host A118 pair restored), attempts preserved.
