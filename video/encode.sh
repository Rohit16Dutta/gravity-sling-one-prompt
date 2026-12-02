#!/usr/bin/env bash
# Encodes the assembled frames + sound with captions, then lays make.fun's brand badge (from frame 1) and the
# 16:9 referral end card (the press kit's own recipe, llms.txt) with the referral code typed into its field.
# usage: bash encode.sh <edit_dir> <referral_code> <out.mp4>
set -e
E="$1"; CODE="$2"; OUT="$3"; HERE="$(cd "$(dirname "$0")" && pwd)"
FONT="${CAPTION_FONT:-/c/Windows/Fonts/segoeuib.ttf}"; MONO="$HERE/assets/JetBrainsMono-Bold.ttf"
cp "$FONT" "$E/cap.ttf"; cp "$MONO" "$E/mono.ttf"; cp "$HERE/assets/makefun-card-16x9-transparent.webm" "$E/card.webm"; cp "$HERE/assets/makefun-badge-16x9.png" "$E/badge.png"
cd "$E"
# captions from timeline.json
CAPS=$(python -c "
import json; tl = json.load(open('timeline.json')); out = []
for a, b, s in tl['captions']:
    s = s.replace(':', r'\:').replace(\"'\", '')
    out.append(f\"drawtext=fontfile=cap.ttf:text='{s}':fontsize=54:fontcolor=white:box=1:boxcolor=0x0a1030@0.62:boxborderw=22:x=(w-text_w)/2:y=74:enable='between(t,{a:.2f},{b:.2f})':alpha='min(1,(t-{a:.2f})*5)'\")
print(','.join(out))")
ffmpeg -v error -y -framerate 30 -i frames/v%05d.png -i audio.wav -vf "$CAPS,format=yuv420p" -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 192k -shortest clip.mp4
# press-kit recipe (16:9 numbers from manifest.json referral_card.fields["16:9"])
W=1920 H=1080 CARD=card.webm LEN=2.5 REST=1.433 CX=432 CY=694 CW=5 CH=77 MID=733 SIZE=62 HOLD=0 BADGE=badge.png
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 clip.mp4)
T=$(awk "BEGIN{print $D+$HOLD-$LEN}")
ffmpeg -v error -y -i clip.mp4 -c:v libvpx-vp9 -i "$CARD" -i "$BADGE" -filter_complex "
[0:v]scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,setsar=1,fps=60,tpad=stop_mode=clone:stop_duration=$HOLD[base];
[base][2:v]overlay=enable='lt(t,$T)',format=yuva420p,split[clip][soft];
[soft]gblur=sigma=28,eq=saturation=0.35,fade=t=in:st=$T:d=0.8:alpha=1[soft];
[clip][soft]overlay[bg];
[1:v]format=yuva420p,setpts=PTS-STARTPTS+$T/TB[card];
[bg][card]overlay=eof_action=pass,
drawbox=x=$CX-2:y=$CY-2:w=$CW+4:h=$CH+4:color=white:t=fill:enable='gte(t,$T+$REST)',
drawtext=fontfile=mono.ttf:text=$CODE:fontsize=$SIZE:fontcolor=0x191419:x=$CX:y=$MID-(ascent-descent)/2:enable='gte(t,$T+$REST)'[v]" \
  -map '[v]' -map '0:a?' -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT"
