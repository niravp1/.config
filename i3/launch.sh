#!/bin/bash

LOGFILE=/tmp/startup.log
echo "===== i3 Startup Script =====" > "$LOGFILE"
echo "$(date) - Script started" >> "$LOGFILE"

# ---- Environment ----
export GTK_THEME=Adwaita:dark
echo "$(date) - GTK_THEME set" >> "$LOGFILE"

# ---- Wait for X ----
sleep 2

# ---- Display ----
xrandr --output DP-0 --mode 1920x1080 --rate 144
echo "$(date) - xrandr command executed" >> "$LOGFILE"

# ---- Compositor ----
picom --config "$HOME/.config/picom/picom.conf" &
echo "$(date) - picom started" >> "$LOGFILE"

# ---- Bar & Notifications ----
systemctl --user import-environment DISPLAY XAUTHORITY
(systemctl --user restart adaptive-clock.service || systemctl --user restart polybar-clock.service || polybar bottom) &
dunst &
echo "$(date) - dunst started" >> "$LOGFILE"

# ---- Disable screen blanking / DPMS ----
xset s off
xset -dpms
xset s noblank
echo "$(date) - xset DPMS/blanking disabled" >> "$LOGFILE"

# ---- Wait for PipeWire ----
sleep 2

# ---- Default sink volume ----
if wpctl set-volume --limit 1.0 @DEFAULT_AUDIO_SINK@ 0.60; then
    echo "$(date) - Default sink volume set to 60%" >> "$LOGFILE"
else
    echo "$(date) - Could not set default sink volume" >> "$LOGFILE"
fi
