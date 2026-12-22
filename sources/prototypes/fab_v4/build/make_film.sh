#!/bin/bash
# 產出 film/opening.mp4：畫面沒有文字，字幕在頁面上另外疊
cd "$(dirname "$0")" && python3 sound.py && node film.js && ffmpeg -y -loglevel error -framerate 24 -i frames/%04d.jpg -i sound.wav -c:v libx264 -crf 26 -preset medium -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 96k -t 30 ../film/opening.mp4 && cp frames/0060.jpg ../film/poster.jpg && rm -rf frames
