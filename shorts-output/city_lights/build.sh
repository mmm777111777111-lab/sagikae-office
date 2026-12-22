#!/usr/bin/env bash
# ./build.sh <노래 wav> <반주 wav> <작업폴더>  (둘 다 44.1kHz 스테레오)
set -euo pipefail; cd "$(dirname "$0")"; S=$3; rm -rf "$S/fr" "$S/bg"
node render.js "$S/fr"
node render.js "$S/bg" "$(python3 -c "print(','.join(f'{(722+i)/30:.4f}' for i in range(178)))")"
ffmpeg -v error -y -framerate 30 -i "$S/bg/%04d.jpg" -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p "$S/bg.mp4"
python3 ../templates/cta_ending/cta_ending.py --bg "$S/bg.mp4" --out "$S/cta.mp4" --comment "여러분이라면\n{r:버틴다} vs {y:퇴사한다}?" &
python3 mix.py "$1" "$2" "$S/mix.wav"; wait
G=$(ffmpeg -hide_banner -nostats -i "$S/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json;s=sys.stdin.read();j=json.loads(s[s.rindex('{'):]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -v error -y -framerate 30 -i "$S/fr/%04d.jpg" -i "$S/cta.mp4" -i "$S/mix.wav" -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[a];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=11:$G,aresample=48000[au]" -map "[v]" -map "[au]" -c:v libx264 -crf 20 -maxrate 14M -bufsize 28M -preset medium -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t 30 ../city_lights_final.mp4
