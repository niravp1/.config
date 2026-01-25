#!/usr/bin/env zsh

# Set refresh rate
xrandr --output DP-2 --mode 1920x1080 --rate 144 &

# Start picom
picom --config /home/nirav/.config/picom/picom.conf &

polybar bottom &

# Rebuild font cache (only if needed)
fc-cache -f &

export GTK_THEME=Adwaita:dark
