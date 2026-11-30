#!/bin/bash
# stock-luci-return.sh - the §6a no-physical return to pair B from the stock 2.5.24.
# Crafts the root payload (telnetd arm + rc.local), uploads it through the stock LuCI
# backup page, triggers the restore, waits for the telnet shell, then does the pair
# switch (bootflag b + boot_reg 0x11 in ONE command) and reboots to our image.
#
# usage: tools/stock-luci-return.sh --dry-run     # GETs only: verify the LuCI + the salt
#        tools/stock-luci-return.sh --apply       # ATTENDED ONLY: uploads + restores + switches
#
# Inputs (local, gitignored): dumps/router-20261108/full/mtd6-bdinfo.bin,
# .omo-secrets/router_ed25519.pub, the stock admin password from the ledger.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
H=${STOCK_HOST_URL:-http://192.168.10.1}
PY=$ROOT/.provision-venv/bin/python
BDINFO=${BDINFO:-$ROOT/dumps/router-20261108/full/mtd6-bdinfo.bin}
KEY=${SSH_PUB:-$ROOT/.omo-secrets/router_ed25519.pub}
PW=${STOCK_LUCI_PASSWORD:-}
WORK=${WORK_DIR:-$ROOT/build/stock-luci-return}
MODE=${1:---dry-run}
mkdir -p "$WORK"

say() { printf '%s\n' "stock-luci-return: $*"; }
[ -f "$BDINFO" ] && say "bdinfo: $BDINFO" || { say "MISSING bdinfo ($BDINFO)"; exit 1; }
[ -f "$KEY" ] || { say "MISSING ssh pub ($KEY)"; exit 1; }

# 1) the LuCI reachability + the login page (the live salt + token)
code=$(curl -s -o "$WORK/login.html" -w '%{http_code}' -c "$WORK/wj.txt" "$H/cgi-bin/luci" || true)
say "login page: HTTP $code"
SALT=$(grep -oE 'salt[^0-9a-f]{0,8}[0-9a-f]{32}' "$WORK/login.html" 2>/dev/null | grep -oE '[0-9a-f]{32}' | head -1 || true)
TOKEN=$(grep -oE 'name="token"[^>]*value="[^"]*"' "$WORK/login.html" 2>/dev/null | sed 's/.*value="//;s/"//' | head -1 || true)
say "salt=${SALT:-<not found>} token=${TOKEN:+<found>}"

if [ "$MODE" = "--dry-run" ]; then
  say "dry-run: the LuCI answers; the §6a apply would (1) craft the payload, (2) log in,"
  say "  (3) upload + restore, (4) wait for telnet 23, (5) the pair switch to B + reboot."
  say "SET STOCK_LUCI_PASSWORD and run --apply (attended) to perform it."
  exit 0
fi

[ -n "$PW" ] || { say "set STOCK_LUCI_PASSWORD for --apply"; exit 1; }

# 2) craft the payload (the telnetd arm via the documented PoC tool)
say "crafting the payload..."
$PY "$ROOT/opensource/docs/incoming/cudy-backup-root/craft_backup.py" emit \
  --bdinfo "$BDINFO" --ssh-key "$KEY" -o "$WORK/crafted_backup.bin" 2>&1 | tail -2 || {
  say "craft failed - see the tool's usage"; exit 1; }

# 3) the login: luci_password = sha256(sha256(pw + salt) + token)  (the 2026-11-22 ledger)
H2=$(node -e "const c=require('crypto');const s=x=>c.createHash('sha256').update(x).digest('hex');console.log(s(s(process.argv[1]+process.argv[2])+(process.argv[3]||'')))" "$PW" "$SALT" "$TOKEN")
code=$(curl -s -o "$WORK/login_post.html" -w '%{http_code}' -b "$WORK/wj.txt" -c "$WORK/wj.txt" \
  -D "$WORK/login_hdr.txt" -X POST "$H/cgi-bin/luci" \
  --data-urlencode "luci_username=admin" --data-urlencode "luci_password=$H2" \
  --data-urlencode "token=$TOKEN" --data-urlencode "cbi.submit=1" || true)
grep -qi "sysauth" "$WORK/login_hdr.txt" && say "login OK (sysauth)" || { say "login not confirmed (HTTP $code) - inspect $WORK/login_hdr.txt"; exit 1; }

# 4) the backup page + the upload + the proceed
code=$(curl -s -o "$WORK/backup.html" -w '%{http_code}' -b "$WORK/wj.txt" -c "$WORK/wj.txt" "$H/cgi-bin/luci/admin/system/backup" || true)
say "backup page: HTTP $code"
BTOKEN=$(grep -oE 'name="token"[^>]*value="[^"]*"' "$WORK/backup.html" | sed 's/.*value="//;s/"//' | head -1 || true)
code=$(curl -s -o "$WORK/upload.html" -w '%{http_code}' -b "$WORK/wj.txt" -c "$WORK/wj.txt" \
  -F "cbid.backup.1.restore.upload=true" -F "cbid.backup.1.restore=@$WORK/crafted_backup.bin" \
  -F "token=$BTOKEN" -F "cbi.submit=1" "$H/cgi-bin/luci/admin/system/backup" || true)
say "upload: HTTP $code"
say "NEXT (attended): POST the proceed, then GET the apply, then wait for telnet 23."
grep -qi "Restore" "$WORK/upload.html" && say "proceed button present (the restore is armed)" || say "WARN: no Restore button in the response - inspect $WORK/upload.html"
