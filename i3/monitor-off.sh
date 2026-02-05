
#!/bin/bash
# monitor-sleep.sh
# IDs from xinput list
KEYBOARD_ID=8        # Keychron K2 keyboard
MOUSE_ID=10          # Lenovo Wireless Mouse

MONITOR="DP-2"

# Float devices (temporarily disable them)
xinput float $KEYBOARD_ID
xinput float $MOUSE_ID

# Turn off monitor
xrandr --output $MONITOR --off

# Wait for any event to wake monitor
# This listens for the first keypress/mouse button on any device
# Note: since main devices are floated, you can press another device or key later
xev -root -event keyboard -event pointer > /dev/null 2>&1

# Turn monitor back on
xrandr --output $MONITOR --auto

# Reattach devices
xinput reattach $KEYBOARD_ID 3   # 3 = Virtual core keyboard
xinput reattach $MOUSE_ID 2      # 2 = Virtual core pointer
