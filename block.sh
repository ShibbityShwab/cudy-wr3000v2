  # A53 TX-WITNESS VERDICT (wave round308-a54b; witness-only module).  Rows W1 last-MPDU,
  # W2 txba/completion, W3 cells (user+0xF1 H-FMT witness, val/rate/VAP rows), W4 logstore,
  # W5 client EAPOL/RX, W6 C0 broadcast control, MON monitor proof (A53 W4/W6).  Missing/SKIPPED
  # witness -> D1 INVALID.  Deciders D2 (c) / D3 H-FMT or H-40/20 / D4 (a) / D5 PASS-STEP.
  # =====================================================================================
  A53_W1_RAW=$(grep -a 'tx-witness last-mpdu' "$A28C/data_tx_status.txt" 2>/dev/null | tail -1)
  A53_W1_LEN=$(printf "%s" "$A53_W1_RAW" | sed -n 's/.*snap=\([0-9]*\) B hex=.*/\1/p')
  A53_W1_HEX=$(printf "%s" "$A53_W1_RAW" | sed -n 's/.*hex=//p')
  A53_W1_FC=$(printf "%s" "$A53_W1_HEX" | cut -c1-4)
  A53_W1_A1=$(printf "%s" "$A53_W1_HEX" | cut -c9-20)
  A53_W1_A2=$(printf "%s" "$A53_W1_HEX" | cut -c21-32)
  A53_W1_LLC=$(printf "%s" "$A53_W1_HEX" | cut -c49-64)
  A53_W1_OK=0
  if [ "$A53_W1_LEN" = "131" ] && [ "$A53_W1_FC" = "0802" ] && [ "$A53_W1_A1" = "9d834660ac14" ] && [ "$A53_W1_A2" = "013569680002" ]; then case "$A53_W1_LLC" in *888e*) A53_W1_OK=1;; esac; fi
  A53_W2_TXBA=$(grep -a 'tx-witness txba: n=' "$A28C/dp_tx_status.txt" 2>/dev/null | head -1)
  A53_W2_COMP=$(grep -a 'tx-witness txba: last-g0id0-completion' "$A28C/dp_tx_status.txt" 2>/dev/null | tail -1)
  A53_W2_ENTRY=$(grep -a 'tx-witness txba: last-entry' "$A28C/dp_tx_status.txt" 2>/dev/null | tail -1)
  A53_W2_VERDICT=$(printf "%s" "$A53_W2_COMP" | sed -n 's/.*verdict=\([A-Za-z0-9_]*\).*/\1/p')
  A53_W2_WAITED=$(printf "%s" "$A53_W2_COMP" | sed -n 's/.*waited_ms=\([0-9]*\).*/\1/p')
  A53_W2_PENDING=$(printf "%s" "$A53_W2_COMP" | sed -n 's/.*pending=\([0-9]*\).*/\1/p')
  A53_W2_OK=0; [ -n "$A53_W2_TXBA" ] && [ -n "$A53_W2_COMP" ] && [ -n "$A53_W2_ENTRY" ] && A53_W2_OK=1
  A53_W3_RAW=$(grep -a 'tx-witness cells:' "$A28C/h2d_status.txt" 2>/dev/null | tr '\n' '|')
  A53_W3_F1=$(printf "%s" "$A53_W3_RAW" | sed -n 's/.*tx-witness cells: f1=\([0-9a-fA-F]*\).*/\1/p')
  A53_W3_OK=0; A53_W3_F1_ZERO=0
  case "$A53_W3_RAW" in *unavailable*|*SKIPPED*|"") ;; *) [ -n "$A53_W3_F1" ] && A53_W3_OK=1;; esac
  case "$A53_W3_F1" in 0000000000000000) A53_W3_F1_ZERO=1;; esac
  A53_W4_RAW=$(grep -a 'tx-witness logstore:' "$A28C/h2d_status.txt" 2>/dev/null | tail -1)
  A53_W4_OK=0; case "$A53_W4_RAW" in *SKIPPED*|"") ;; *) [ -n "$A53_W4_RAW" ] && A53_W4_OK=1;; esac
  A53_W5_EAPOL=$(sed -n 's/.*eapol=\([0-9]*\).*/\1/p' "$W/client-eapol.log" 2>/dev/null | tail -1)
  A53_W5_131=$(sed -n 's/.*eapol_131=\([0-9]*\).*/\1/p' "$W/client-eapol.log" 2>/dev/null | tail -1)
  A53_W5_PCAP=0; [ -s "$W/client-eapol.pcap" ] && A53_W5_PCAP=1
  A53_RX_DB=""; A53_RX_DP=""
  if [ -n "$A53_RX_AFTER_BYTES" ] && [ -n "$A53_RX_BEFORE_BYTES" ]; then A53_RX_DB=$(( A53_RX_AFTER_BYTES - A53_RX_BEFORE_BYTES )); fi
  if [ -n "$A53_RX_AFTER_PKTS" ] && [ -n "$A53_RX_BEFORE_PKTS" ]; then A53_RX_DP=$(( A53_RX_AFTER_PKTS - A53_RX_BEFORE_PKTS )); fi
  A53_W5_OK=0; [ -n "$A53_W5_EAPOL" ] && [ "$A53_W5_PCAP" = "1" ] && [ -n "$A53_RX_DB" ] && A53_W5_OK=1
  A53_W6_STATE=$(sed -n 's/^W6_STATE=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_IF=$(sed -n 's/^W6_IF=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_CMD=$(sed -n 's/^W6_CMD=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_RC=$(sed -n 's/^W6_PING_RC=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_BEFORE=$(sed -n 's/^W6_DTX_BEFORE=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_AFTER=$(sed -n 's/^W6_DTX_AFTER=//p' "$A28E/w6.txt" 2>/dev/null | tail -1)
  A53_W6_OK=0; [ "$A53_W6_STATE" = "ATTEMPTED" ] && A53_W6_OK=1
  A53_MON_RT=$(sed -n 's/^BEACON_RADIOTAP=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_FREQ=$(sed -n 's/^BEACON_FREQ_MHZ=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_FROMDS=$(sed -n 's/^MON_FROMDS=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_BCAST=$(sed -n 's/^MON_FROMDS_BCAST=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_TO=$(sed -n 's/^MON_TO_CLIENT=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_EAPOL=$(sed -n 's/^MON_TO_CLIENT_EAPOL=//p' "$W/a52-beacon-ht.txt" 2>/dev/null | tail -1)
  A53_MON_OK=0
  if [ "$A50_MON_VERIFIED" = "1" ] && [ "$A53_MON_RT" = "1" ] && [ "$A53_MON_FREQ" = "2437" ]; then A53_MON_OK=1; fi
  A53_MISSING=""
  [ "$A53_W1_OK" = "1" ] || A53_MISSING="$A53_MISSING W1"
  [ "$A53_W2_OK" = "1" ] || A53_MISSING="$A53_MISSING W2"
  [ "$A53_W3_OK" = "1" ] || A53_MISSING="$A53_MISSING W3"
  [ "$A53_W4_OK" = "1" ] || A53_MISSING="$A53_MISSING W4"
  [ "$A53_W5_OK" = "1" ] || A53_MISSING="$A53_MISSING W5"
  [ "$A53_W6_OK" = "1" ] || A53_MISSING="$A53_MISSING W6=$A53_W6_STATE"
  [ "$A53_MON_OK" = "1" ] || A53_MISSING="$A53_MISSING MON"
  echo "   A53 W1 LAST-MPDU: snap=${A53_W1_LEN} B fc=0x$A53_W1_FC a1=$A53_W1_A1 a2=$A53_W1_A2 llc=$A53_W1_LLC -> ${A53_W1_OK}"
  echo "   A53 W2 TXBA/COMP: txba='${A53_W2_TXBA:0:80}' verdict=$A53_W2_VERDICT waited_ms=$A53_W2_WAITED pending=$A53_W2_PENDING -> ${A53_W2_OK}"
  echo "   A53 W3 CELLS    : f1=$A53_W3_F1 (all-zero=H-FMT hint) -> ${A53_W3_OK}"
  echo "   A53 W4 LOGSTORE : ${A53_W4_RAW:0:200} -> ${A53_W4_OK}"
  echo "   A53 W5 CLIENT   : eapol=$A53_W5_EAPOL eapol131=$A53_W5_131 pcap=$A53_W5_PCAP rx_delta=$A53_RX_DB B/$A53_RX_DP pkts -> $A53_W5_OK"
  echo "   A53 W6 C0       : state=$A53_W6_STATE if=$A53_W6_IF cmd='$A53_W6_CMD' rc=$A53_W6_RC dtx_before='$A53_W6_BEFORE' dtx_after='$A53_W6_AFTER' -> $A53_W6_OK"
  echo "   A53 MON         : verified=$A50_MON_VERIFIED radiotap=$A53_MON_RT freq=${A53_MON_FREQ}MHz(expect 2437) fromds=$A53_MON_FROMDS bcast=$A53_MON_BCAST to_client=$A53_MON_TO eapol=$A53_MON_EAPOL -> $A53_MON_OK"
  if [ "${A52_GATE_OK:-0}" != "1" ] || [ "${A51_GATE_OK:-0}" != "1" ] || [ "${A28_WINDOWED:-0}" != "1" ] || [ "${A52_RX_OK:-0}" != "1" ] || [ "${A52_BEACON_STATE:-INVALID}" != "PASS" ] || [ "${A52_PREFIRE:-INVALID}" != "PASS" ]; then
    echo "   A53 CONTEXT     : INVALID (A52-GATE-FAIL) - the A52 gate/beacon/prefire/window chain did not pass, so no A53 decider is emitted (D1; the A52 RESULT class above applies)."
  elif [ -n "$A53_MISSING" ]; then
    echo "   A53 CONTEXT     : INVALID (D1) - witness missing/SKIPPED:$A53_MISSING; refire once only after an instrument fix. Monitor fallback: '${A50_MON_CHAN_READ:-none}'."
  elif [ "${A33_CONNECTED:-0}" = "1" ]; then
    echo "   A53 CONTEXT     : PASS-FULL - client CTRL-EVENT-CONNECTED (WPA2 complete)."
  elif [ "${A33_EAPOL_RX:-0}" = "1" ] && [ "${A33_MSG1:-0}" -ge 1 ] 2>/dev/null && [ "${A53_MON_EAPOL:-0}" -ge 1 ] 2>/dev/null; then
    echo "   A53 CONTEXT     : PASS-STEP (D5) - client EAPOL-Key RX>=1 AND msg1 completion>=1, and msg1 EAPOL-Key to the client is on air."
  elif [ "${A33_EAPOL_RX:-0}" = "1" ] && [ "${A33_MSG1:-0}" -ge 1 ] 2>/dev/null; then
    echo "   A53 CONTEXT     : PASS-STEP (D5, box-side) - client EAPOL-Key RX>=1 AND msg1 completion>=1; monitor msg1-on-air=${A53_MON_EAPOL} (see MON row)."
  elif [ "${A53_MON_BCAST:-0}" -ge 1 ] 2>/dev/null && [ "${A53_MON_EAPOL:-0}" -ge 1 ] 2>/dev/null && [ "${A33_EAPOL_RX:-0}" = "0" ]; then
    echo "   A53 CONTEXT     : D2 (c) - C0 data-class control AND msg1 are on air/decodable, client silent -> (c) client-side; hand to the client lane."
  elif [ "${A53_MON_BCAST:-0}" -ge 1 ] 2>/dev/null && [ "${A53_MON_EAPOL:-0}" = "0" ]; then
    if [ "$A53_W3_F1_ZERO" = "1" ]; then
      echo "   A53 CONTEXT     : D3 H-FMT - C0 on air but msg1 absent/bad-FCS; W3 user+0xF1 rows all 0x00 (the per-TID rate-install state is unpopulated). No host-side fix identified; next is a NO-FIRE SMAC-ITCM decode of the request consumer."
    else
      echo "   A53 CONTEXT     : D3 UNDECIDED - C0 on air, msg1 absent, but W3 f1=$A53_W3_F1 is not all-zero; inspect W1/W2/W4 and the W3 rows before any fix decision (do not hand-classify)."
    fi
  elif [ "${A53_MON_BCAST:-0}" = "0" ] 2>/dev/null && [ "$A53_W2_OK" = "1" ] && [ "$A53_W3_F1_ZERO" = "1" ]; then
    echo "   A53 CONTEXT     : D4 (a) - C0 data-class control absent despite a box completion and a proven monitor; W3 rate rows 0 -> the data class does not radiate (a)-class. No msg1-specific claim, no fix fire; decode the VAP band bytes + SMAC path next."
  else
    echo "   A53 CONTEXT     : INVALID (D1) - unclassified witness tuple (mon_bcast=$A53_MON_BCAST mon_eapol=$A53_MON_EAPOL w3_f1_zero=$A53_W3_F1_ZERO rptr=${A38_RPTR:-?} msg1=${A33_MSG1:-?}); fail-closed, do not hand-classify."
  fi
  # ===== A54 (round308-a54b) W3b + PROBE + final deciders =====
  A54_RATE_PROBE=$(sed -n "s/^rate_probe=//p" "$A28C/identity.txt" 2>/dev/null | tail -1)
  A54_W3B_RAW=$(grep -a "tx-witness w3b:" "$A28C/h2d_status.txt" 2>/dev/null | tail -1)
  A54_W3B_OK=0; A54_W3B_FF=""; A54_W3B_FF2=""; A54_W3B_106=""; A54_W3B_FC=""; A54_W3B_104=""; A54_W3B_103=""; A54_W3B_CTX="";
  # A54b fix 5: W3B new format - aligned word reads: user_ca/uid/f1/ff/fc/104/103/106/ctx18c
  # plus the raw 12-word dump (w3b-raw row).  req+0x95/req+0xB4 stay unavailable-by-design.
  A54_W3B_OK=0; case "$A54_W3B_RAW" in *unavailable*|*SKIPPED*|"") ;; *) case "$A54_W3B_RAW" in *"f1="*"106="*) A54_W3B_OK=1;; esac;; esac
  A54_W3B_NORM=$(printf "%s" "$A54_W3B_RAW" | sed "s/0x//g")
  A54_W3B_USERCA=$(printf "%s" "$A54_W3B_RAW" | grep -o "user_ca=0x[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_UID=$(printf "%s" "$A54_W3B_RAW" | grep -o "uid=[0-9]*" | head -1 | cut -d= -f2)
  A54_W3B_F1=$(printf "%s" "$A54_W3B_NORM" | grep -o "f1=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_FF=$(printf "%s" "$A54_W3B_NORM" | grep -o "ff=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_FF2=$A54_W3B_FF
  A54_W3B_106=$(printf "%s" "$A54_W3B_NORM" | grep -o "106=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_FC=$(printf "%s" "$A54_W3B_NORM" | grep -o "fc=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_104=$(printf "%s" "$A54_W3B_NORM" | grep -o "104=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_103=$(printf "%s" "$A54_W3B_NORM" | grep -o "103=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_CTX=$(printf "%s" "$A54_W3B_NORM" | grep -o "ctx18c=[0-9a-fA-F]*" | head -1 | cut -d= -f2)
  A54_W3B_RAWDUMP=$(grep -a "tx-witness w3b-raw:" "$A28C/h2d_status.txt" 2>/dev/null | tail -1)
  A54_PROBE_DTS=$(grep -a "tx-witness probe:" "$A28C/data_tx_status.txt" 2>/dev/null | tail -1)
  A54_PROBE_DTS_SENT=$(printf "%s" "$A54_PROBE_DTS" | grep -o "sent=[0-9]*" | head -1 | cut -d= -f2)
  A54_PROBE_DTS_POSTS=$(printf "%s" "$A54_PROBE_DTS" | grep -o "posts=[0-9]*" | head -1 | cut -d= -f2)
  A54_PROBE_DTS_RC=$(printf "%s" "$A54_PROBE_DTS" | grep -o "rc=[0-9-]*" | head -1 | cut -d= -f2)
  A54_PROBE_DTS_UID=$(printf "%s" "$A54_PROBE_DTS" | grep -o "uid=[0-9]*" | head -1 | cut -d= -f2)
  A54_PROBE_FILES="$A28C/dmesg.txt $W/a33-early/dmesg.txt $A28E/window-all.txt"
  A54_PROBE_POSTED=$(for f in $A54_PROBE_FILES; do [ -f "$f" ] && grep -ac "rate_probe BA/rate-install provocation AID .* posted" "$f"; done 2>/dev/null | awk "{s+=\$1} END{print s+0}")
  A54_PROBE_SUMMARY=$(for f in $A54_PROBE_FILES; do [ -f "$f" ] && grep -ac "frame post .rate_probe. summary" "$f"; done 2>/dev/null | awk "{s+=\$1} END{print s+0}")
  A54_PROBE_FRAMES=$(for f in $A54_PROBE_FILES; do [ -f "$f" ] && grep -ac "frame post .rate_probe" "$f"; done 2>/dev/null | awk "{s+=\$1} END{print s+0}")
  A54_PROBE_LATE=$(for f in $A54_PROBE_FILES; do [ -f "$f" ] && grep -acE "late.fallback|ordering violation|late-fallback" "$f"; done 2>/dev/null | awk "{s+=\$1} END{print s+0}")
  A54_PROBE_OK=0
  if { [ -n "$A54_PROBE_DTS_POSTS" ] && [ "$A54_PROBE_DTS_POSTS" -ge 2 ]; } 2>/dev/null || [ "$A54_PROBE_FRAMES" -ge 2 ] 2>/dev/null || { [ "$A54_PROBE_POSTED" -ge 1 ] 2>/dev/null && [ "$A54_PROBE_SUMMARY" -ge 1 ] 2>/dev/null; }; then A54_PROBE_OK=1; fi
  A54_GATE_OK=1; A54_GATE_TXT=""
  [ "$RATE_PROBE" = "1" ] || { A54_GATE_OK=0; A54_GATE_TXT="$A54_GATE_TXT rate_probe_value=$RATE_PROBE"; }
  [ "$A28_RATE_PROBE_EXPECT" = "1" ] || { A54_GATE_OK=0; A54_GATE_TXT="$A54_GATE_TXT rate_probe_expect=$A28_RATE_PROBE_EXPECT"; }
  [ "$A54_RATE_PROBE" = "1" ] || { A54_GATE_OK=0; A54_GATE_TXT="$A54_GATE_TXT rate_probe_effective=$A54_RATE_PROBE"; }
  [ "$A28_PARAMS" = "108" ] || { A54_GATE_OK=0; A54_GATE_TXT="$A54_GATE_TXT params=$A28_PARAMS"; }
  [ "$A28_MOD_SHA" = "$A28_MOD_PIN" ] || { A54_GATE_OK=0; A54_GATE_TXT="$A54_GATE_TXT deploy_sha=$A28_MOD_SHA"; }
  echo "   A54 GATES     : lever=rate_probe effective=$A54_RATE_PROBE/$A28_RATE_PROBE_EXPECT params=$A28_PARAMS module_sha=$A28_MOD_SHA (expect deploy 727e1fe0...; gate_fail:$A54_GATE_TXT)"
  echo "   A54 PROBE     : dts(sent=$A54_PROBE_DTS_SENT posts=$A54_PROBE_DTS_POSTS rc=$A54_PROBE_DTS_RC uid=$A54_PROBE_DTS_UID) posted_logs=$A54_PROBE_POSTED summary=$A54_PROBE_SUMMARY frame_posts=$A54_PROBE_FRAMES late=$A54_PROBE_LATE rate_probe=$A54_RATE_PROBE/1 -> $A54_PROBE_OK"
  echo "   A54 W3B       : user_ca=$A54_W3B_USERCA uid=$A54_W3B_UID f1=0x$A54_W3B_F1 ff=0x$A54_W3B_FF 106=0x$A54_W3B_106 fc=0x$A54_W3B_FC 104=0x$A54_W3B_104 103=0x$A54_W3B_103 ctx18c=0x$A54_W3B_CTX req95/reqB4=unavailable(by-design) -> $A54_W3B_OK"
  echo "   A54 W3B RAW   : $A54_W3B_RAWDUMP"
  A54_MISSING="$A53_MISSING"
  [ "$A54_W3B_OK" = "1" ] || A54_MISSING="$A54_MISSING W3B"
  [ "$A54_PROBE_OK" = "1" ] || A54_MISSING="$A54_MISSING PROBE"
  A54_W6_POSTED=$(sed -n "s/^W6_POST_DELTA=//p" "$A28E/w6.txt" 2>/dev/null | tail -1)
  [ -n "$A54_W6_POSTED" ] || A54_W6_POSTED=0
  A54_C0_PATH_PROVEN=0; [ "$A54_W6_POSTED" -ge 1 ] 2>/dev/null && A54_C0_PATH_PROVEN=1
  A54_DATA_ONAIR=0; [ "$A53_MON_FROMDS" -ge 1 ] 2>/dev/null && A54_DATA_ONAIR=1
  A54_C0_ONAIR=0; [ "$A53_MON_BCAST" -ge 1 ] 2>/dev/null && A54_C0_ONAIR=1
  A54_MSG1_ONAIR=0; [ "$A53_MON_EAPOL" -ge 1 ] 2>/dev/null && A54_MSG1_ONAIR=1
  A54_PROBE_POSTED_OK=$A54_PROBE_OK
  A54_INFO_A=0; [ "$A54_C0_PATH_PROVEN" = "1" ] && [ "$A54_DATA_ONAIR" = "1" ] && [ "$A54_MSG1_ONAIR" = "0" ] && A54_INFO_A=1
  A54_INFO_C=0; [ "$A54_MSG1_ONAIR" = "1" ] && [ "$A33_EAPOL_RX" = "0" ] && A54_INFO_C=1
  if [ "$A52_GATE_OK" != "1" ] || [ "$A51_GATE_OK" != "1" ] || [ "$A28_WINDOWED" != "1" ] || [ "$A52_BEACON_STATE" != "PASS" ] || [ "$A54_GATE_OK" != "1" ]; then
    echo "   A54 RESULT      : INVALID (D1) - package/gate fail (A52=$A52_GATE_OK A51=$A51_GATE_OK window=$A28_WINDOWED beacon=$A52_BEACON_STATE A54=$A54_GATE_OK:$A54_GATE_TXT); fail-closed."
  elif [ -n "$A54_MISSING" ]; then
    echo "   A54 RESULT      : INVALID (D1) - required row missing/SKIPPED:$A54_MISSING; refire once after an instrument fix."
  elif [ "$A33_CONNECTED" = "1" ]; then
    echo "   A54 RESULT      : PASS-FULL - client CTRL-EVENT-CONNECTED (WPA2 complete)."
  elif [ "$A33_EAPOL_RX" = "1" ] && [ "$A33_MSG1" -ge 1 ] 2>/dev/null; then
    echo "   A54 RESULT      : PASS-STEP - client EAPOL-Key RX>=1 AND msg1 completion>=1 (msg1 on-air=$A54_MSG1_ONAIR)."
  elif [ "$A54_PROBE_POSTED_OK" != "1" ]; then
    echo "   A54 RESULT      : INVALID (D1) PROBE-NOT-POSTED - the rate_probe dmesg/g0 post evidence is absent; no functional claim."
  elif [ "$A54_W3B_F1" = "02" ] && [ "$A54_W3B_FF" = "02" ]; then
    if [ "$A54_INFO_A" = "1" ]; then
      echo "   A54 RESULT      : (a) NEVER RADIATED - probe consumed (f1=0x02/ff=0x02) AND the C0 data path is proven (posts=$A54_W6_POSTED) with a FromDS data frame on air but ZERO msg1 FromDS -> the msg1 data class is not radiated (fail-closed interpretation from the rows)."
    else
      echo "   A54 RESULT      : H-FMT CLOSED - probe consumed (f1=0x02/ff=0x02) and no on-air data/client RX; the per-TID rate install is NOT the wall. (a)/(b)/(c) info rows: C0_onair=$A54_C0_ONAIR data_onair=$A54_DATA_ONAIR msg1_onair=$A54_MSG1_ONAIR c_path=$A54_C0_PATH_PROVEN."
    fi
  else
    echo "   A54 RESULT      : PROBE-NOT-CONSUMED - probe posted but W3b f1=0x$A54_W3B_F1/ff=0x$A54_W3B_FF (expected 0x02/0x02); ctx18c=0x$A54_W3B_CTX. Fix bytes/order before any functional claim; firmware-patch decision remains."
  fi
  echo "   A54 INFO ROWS   : C0_path_proven=$A54_C0_PATH_PROVEN (posts=$A54_W6_POSTED) C0_onair=$A54_C0_ONAIR data_onair=$A54_DATA_ONAIR msg1_onair=$A54_MSG1_ONAIR client_rx=$A33_EAPOL_RX -> (a)-info=$A54_INFO_A (c)-info=$A54_INFO_C"

  echo "   A53/A54 EXPECT      : msg1 on-air = 131 B FromDS to 14:ac:60:46:83:9d (135 B with FCS); W3 f1 rows all 0x00 = H-FMT witness; monitor explicitly pinned to ch6 2437 HT20 with fcsfail/control/otherbss."
