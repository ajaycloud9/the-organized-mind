#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# screenshot-gallery.sh — Capture all 6 dashboard tabs from the kiosk tablet
# Saves PNGs to docs/screenshots/ for the gallery documentation.
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail

# Config
KIOSK_IP="${KIOSK_IP:-10.0.0.69}"
KIOSK_PORT="${KIOSK_PORT:-2323}"
KIOSK_PASS="${KIOSK_PASS:-1234}"
KIOSK_API="http://${KIOSK_IP}:${KIOSK_PORT}"
DASH_URL="${DASH_URL:-http://10.0.0.171:3000}"
OUT_DIR="${1:-docs/screenshots}"
WAIT="${WAIT:-4}"

TABS=("home" "words" "focus" "health" "together" "signal")

# Ensure output directory exists
mkdir -p "$OUT_DIR"

echo "📸 Capturing ${#TABS[@]} tabs → ${OUT_DIR}/"
echo "   Kiosk: ${KIOSK_API}  Dashboard: ${DASH_URL}"
echo ""

i=1
for tab in "${TABS[@]}"; do
  num=$(printf "%02d" "$i")
  filename="${num}-${tab}.png"
  ts=$(date +%s)

  # Load the tab via hash routing
  curl -sf "${KIOSK_API}/?cmd=loadUrl&url=${DASH_URL}/?v=${ts}%23${tab}&password=${KIOSK_PASS}&type=json" > /dev/null

  # Wait for render
  sleep "$WAIT"

  # Capture screenshot
  curl -sf "${KIOSK_API}/?cmd=getScreenshot&password=${KIOSK_PASS}" -o "${OUT_DIR}/${filename}"

  size=$(du -h "${OUT_DIR}/${filename}" | cut -f1)
  echo "  ✓ [${i}/${#TABS[@]}] ${filename} (${size})"

  i=$((i + 1))
done

# Restore tablet to normal (no hash)
curl -sf "${KIOSK_API}/?cmd=loadUrl&url=${DASH_URL}/&password=${KIOSK_PASS}&type=json" > /dev/null

echo ""
echo "✅ Gallery updated: ${OUT_DIR}/"
ls -lh "${OUT_DIR}"/*.png | awk '{print "   " $5 "  " $9}'
