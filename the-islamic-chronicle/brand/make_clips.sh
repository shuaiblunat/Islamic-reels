#!/bin/sh
# Silent intro and end clips from the clean frames. Run after render.js.
set -e
cd "$(dirname "$0")/../templates"
clip() { ffmpeg -v error -y -loop 1 -i "$1.png" -t "$2" -r 30 -vf "fade=t=in:st=0:d=0.6,format=yuv420p" -c:v libx264 -movflags +faststart "$1.mp4"; }
clip intro_9x16 2; clip intro_16x9 2; clip end-screen_9x16 5; clip end-screen_16x9 8
