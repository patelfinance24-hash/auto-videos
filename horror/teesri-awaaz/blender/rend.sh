# rend.sh shots... : final frames, resumable
for s in "$@"; do OPT=bs nice ../v/bin/python p1.py $s 540 960 6 fr all 2 12 2>&1 | grep -E "Error:|line [0-9]|^[a-i] [0-9]" >> fr/log_$s.txt; done
