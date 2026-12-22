cd $(dirname $0); rm -f fr/*.lock
for pass in 1 2; do for p in 1 2 3 4 5 6; do ../v/bin/python film.py fr 608 1080 5 4 $p:0-359 2>&1 | grep -E '^(OK|ERR|Trace|.*Error)'; done; rm -f fr/*.lock; done; echo ALLDONE
