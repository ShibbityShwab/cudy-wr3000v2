# WHERE WE ARE — one-page truth (read this first if you feel lost)
**Updated:** 2026-12-04 16:05 (real host clock). **This is the single truth doc; the full audit is
[AUDIT-2026-12-03.md](AUDIT-2026-12-03.md); the open calls are [DECISIONS.md](DECISIONS.md).**

## What this project is
Bench reversal of a Cudy WR3000 v2 (HiSilicon luofu v2): our clean-room Linux 6.18 kernel +
clean-room hi5622 Wi-Fi driver on the real unit. Goal: a real WPA2 client authenticates/associates
with our AP.

## What works (hardware-verified, 2026-12-04)
* Kernel + driver boot; AP starts on 2.4 GHz ch6 and truly radiates (client sees/selects it).
* **The D2H deposit wall is CLOSED by the bounded F1b firmware patch** (built on PD4, cap 8
  msgs/call; staged sha `bac39a19…`): on entry-witness boots `rd_status` nodes 141-158 (vs 64),
  `rd_dep` deposits the posted messages, and the probe path answers end-to-end (probe responses
  posted, client polls answered).
* **THE CLIENT AUTH IS NOW DELIVERED AND ANSWERED BY THE AP MLME** (round285-f1b3, entry boot):
  `ap_mlme: AUTH 14:ac:60:46:83:9d alg 0 seq 1 -> open 30 B 30 B posted (TX 1/TX 2)`,
  `auth_rsp_tx=2` — valid open-system auth responses built and posted on the g0 id6 carrier.
* Proven read-only instruments: `rx_attrib`, `authuser`, `authclass`, `poststate`, `rd_status`,
  `rd_dep`, `rd_catalog`, `ete_dump`, `smac_gate`, `cfg80211_status`.

## What does not work (the LAST wall: the ASSOC RESPONSE)
* **THE AUTH WALL IS CLOSED (A28 fire, round287-a28):** with F1b + `mgmt_ctl_parity=1` + the keepalive
  prime, the AP MLME answered the auths and the CLIENT RECEIVED the auth response (`SME: Authentication
  response ... auth_transaction=2 status_code=0`) and sent the association request. The AP associated the
  STA (`ASSOCIATED (AID 1 ...)`, assoc_rsp_tx=3, TX completions followed) but the client logs
  `SME: Association timed out` - the assoc response is the last wall (client-side acceptance).
* Entry-witness boots are a lottery (~3/4 earlier, 0/2 recent misses); with no entry witness the
  client auth never reaches the firmware and the run cannot test the TX wall.

## How far along
* Diagnosis: complete (A22 wall confirmed by N1; F1b crosses it; A27 names the TX wall).
* Fix: the A28 patch is BUILT and pinned (`mgmt_ctl_parity` default 0 = accepted line; =1 restores
  vendor ctl parity) with new readout rows (`tx-q5` head/count/credit, tx_status_0x1f3); module
  `17ffc5ec…` (1,917,024 B, 95 params), deploy `6d0e9001…` (564,392 B), patch 0013 `e9898c20…`.
* Independent audit of A28 is in flight; the fire line is wired (`MGMT_CTL_PARITY=1`,
  `KEEPALIVE_MS=1000`, `KEEPALIVE_SHAPE=0`, F1b image) and armed only after the audit says GO.

## Next action
1. Audit A28 (a28-verify) -> GO/NO-GO. If GO: one attended **entry-witness** F1b fire with
   `mgmt_ctl_parity=1` + keepalive 1000/shape 0; PASS = the client moves past authentication or an
   `0x01f3` completion pairs the AUTH posts; FAIL = unchanged; INVALID = gates/sha/no entry witness.
2. If the TX reads show queued-but-never-fetched, the staged next technique is the firmware-side
   bounded patch (queue-drain early-out CA 0xB88E4 / SMAC handshake CA 0x11CA2E), not another host lever.

## Pointers
STATUS.md (live state) | DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md | lane REPORT 306-309 |
EVIDENCE-INDEX EV-478..486.

## Traps (never re-litigate)
* Mode-word entry/no-entry correlation: dead. Do not write band0+0x50.
* Do not re-test the direct-read D2H host fixes (+0x1C / +0x38 / remap): closed 197-209.
* The F1 (unbounded) image is abandoned; its round280 fire was INVALID by a build-base error
  (vendor stock instead of PD4), not F1 corruption. The F1b image is the valid one.
* `role_temp_write` is not a role write; admission pool is 16 slots, not 128.
* Do not call a run "VALID" without the INVALID-gate readpack (hs golden, page_lost, H2D lane).
