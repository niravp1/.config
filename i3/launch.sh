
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
xrandr --output DP-2 --mode 1920x1080 --rate 144 &
echo "$(date) - xrandr command executed" >> "$LOGFILE"

# ---- Compositor ----
picom --config "$HOME/.config/picom/picom.conf" &
echo "$(date) - picom started" >> "$LOGFILE"

# ---- Bar & Notifications ----
polybar bottom &
echo "$(date) - polybar started" >> "$LOGFILE"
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
wpctl set-volume --limit 1.0 @DEFAULT_AUDIO_SINK@ 0.60
echo "$(date) - Default sink volume set to 80%" >> "$LOGFILE"

# ---- Headphones sink ----
HEADPHONES_SINK=$(wpctl list-sinks | grep -i 'headphones' | awk '{print $1}')
if [[ -n "$HEADPHONES_SINK" ]]; then
    wpctl set-volume --limit 1.0 "$HEADPHONES_SINK" 0.80
    echo "$(date) - Headphones sink ($HEADPHONES_SINK) volume set to 80%" >> "$LOGFILE"
else
    echo "$(date) - No headphones sink detected" >> "$LOGFILE"
fi

# ---- HDMI sink ----
HDMI_SINK=$(wpctl list-sinks | grep -i 'hdmi' | awk '{print $1}')
if [[ -n "$HDMI_SINK" ]]; then
    wpctl set-v
