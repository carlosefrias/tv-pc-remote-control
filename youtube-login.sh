#!/usr/bin/env bash
# Sign in to YouTube in the TV's Firefox profile (needed once).
# On some connections (4G/mobile internet in particular) YouTube asks
# "Inicie sessão para confirmar que não é um bot" before playing a shared video.
# This opens the TV profile as a normal Firefox window on the Google sign-in
# page. Sign in, close the window, and from then on shared videos play.
set -euo pipefail

CONF="${TVREMOTE_CONFIG_DIR:-$HOME/.config/tv-remote}"
PROFILE="$CONF/firefox-profile"
if [ ! -d "$PROFILE" ]; then
  echo "The TV's Firefox profile doesn't exist yet: pick any channel on the phone first."
  exit 1
fi
FIREFOX="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('firefox_cmd', 'firefox'))" "$CONF/config.json" 2>/dev/null || echo firefox)"

# The profile can only be open in one Firefox at a time: close the TV's Firefox.
pkill -TERM -f -- "--profile $PROFILE" 2>/dev/null || true
for _ in $(seq 30); do
  pgrep -f -- "--profile $PROFILE" >/dev/null || break
  sleep 0.2
done

echo "Opening the TV's Firefox. Sign in to your Google/YouTube account, then close the window."
"$FIREFOX" --profile "$PROFILE" --no-remote \
  "https://accounts.google.com/ServiceLogin?service=youtube&continue=https%3A%2F%2Fwww.youtube.com%2F" >/dev/null 2>&1
echo "Done. Send the video again from the phone (Partilhar -> TV)."
