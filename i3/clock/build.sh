#!/bin/sh
set -eu
src="$HOME/.config/i3/clock/clock.c"
bin="$HOME/.local/bin/adaptive-clock"
if [ ! -x "$bin" ] || [ "$src" -nt "$bin" ]; then
    mkdir -p "$HOME/.local/bin"
    tmp=$(mktemp "$bin.XXXXXX")
    trap 'rm -f "$tmp"' EXIT
    cc -O2 -Wall "$src" -o "$tmp" $(pkg-config --cflags --libs xft xrender xfixes x11)
    chmod 755 "$tmp"
    mv "$tmp" "$bin"
fi
