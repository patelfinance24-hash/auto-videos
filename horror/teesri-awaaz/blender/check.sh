# check.sh <part>: specs, black/frozen stretches, loudness, contact sheet, frames around each cut
cd $(dirname $0); p=$1; V=out/teesri-awaaz-part$p.mp4; rm -f chk/*
SEL=$(python3 -c "
import json;print('+'.join(f'between(n,{round(a*24)-1},{round(a*24)+1})' for k,a,b,r in json.load(open('shots.json')) if k[0]=='$p' and a>0))")
N=$(echo $SEL | tr -cd + | wc -c)
(ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $V > chk/a.txt; ls -la $V >> chk/a.txt) &
(ffmpeg -hide_banner -i $V -vf "scale=270:-1,blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.0005:d=0.7" -an -f null - 2>&1 | grep -E "black_start|freeze_" > chk/b.txt) &
(ffmpeg -hide_banner -i $V -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > chk/c.txt) &
(ffmpeg -v error -y -i $V -vf "select='not(mod(n-18,38))',scale=300:-1,tile=8x3" -frames:v 1 -q:v 2 chk/s.jpg) &
(ffmpeg -v error -y -i $V -vf "select='$SEL',scale=200:-1,tile=9x$(( (N*3+3+8)/9 ))" -frames:v 1 -q:v 2 chk/k.jpg) &
wait; cat chk/[abc].txt
