# all.sh w h spp names... : renders two at a time, then a sheet
cd $(dirname $0); w=$1; h=$2; s=$3; shift 3; printf "%s\n" "$@" | xargs -P 2 -I{} sh -c "timeout 280 ../v/bin/python cast.py {} $w $h $s $X 2>&1 | grep -E 'Error|line|built|done|Trace' | tail -6"
i=""; for x in "$@"; do i="$i -i $x$T.png"; done; ffmpeg -v error -y $i -filter_complex "hstack=inputs=$#" sheet.png
