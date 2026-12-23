# render queue: one 4-thread job at a time; lines can be appended while it runs; finished frames are skipped
cd $(dirname $0); i=0; idle=0
while [ $idle -lt 60 ]; do
  L=$(sed -n "$((i+1))p" queue.txt); if [ -z "$L" ]; then idle=$((idle+1)); sleep 30; continue; fi
  idle=0; i=$((i+1)); set -- $L; echo "$(date +%T) start $L"
  OPT=bs nice ../v/bin/python $1 $2 1080 1920 4 $4 all 4 $3 2>&1 | grep -E "Error|line [0-9]|^$2 "; [ ${PIPESTATUS[0]} = 0 ] || echo "FAILED $L"
done; echo "$(date +%T) queue empty"
