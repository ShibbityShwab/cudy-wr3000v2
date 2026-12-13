# WHERE WE ARE (one screen)

**Updated:** 2026-12-13 21:45. Local-firmware lane (scope A, D332); upstream parked (D297).

* **What works:** on a high-activity boot, our 6.18.60 image + A118 driver (module `bffe25d5`/121) starts the AP, puts EAPOL msg1 on air, completes the WPA2 4-way and connects the client (A33 PASS-FULL).
* **What does not:** boot-class variance (LOW-emission boots fail at msg1/client auth) and the honest M1 rate is 7 PASS-FULL / 21 counted attempts. The data plane is dead: the AP->client protected-data TX leg stalls (D331), re-confirmed on a valid connected boot even with the host levers applied (D373).
* **Firmware-patch lane:** NO-GO on current evidence (D368); the firmware OAM dev-log channel is boot-only (D360).
* **Host levers:** CLOSED NEGATIVE for the data plane (REPORT 742 / D373). mirror=1 + rate_word=1 applied on a PASS-FULL boot (client connected), yet ping fails both ways (A96 0/2, A67 0/3, W7 0/0) and DP data-tx is 8 posted / 2 completed / 6 quarantined; the client received only EAPOL/MSDU frames.
* **Cold rest:** four consecutive LOW boots did not clear with warm reboots; a power cycle restored activity (AP beacons 11 -> 107 -> 488). Use it when the bench goes low.
* **Next:** owner decision (D373): continue the M1 reliability record / new bounded 4-way robustness patch / accept the scope-A limitation.
* **Bench:** link PASS, recovery READY, box up on our image (F3 lever module loaded; host A118 pair restored), all attempts preserved.
