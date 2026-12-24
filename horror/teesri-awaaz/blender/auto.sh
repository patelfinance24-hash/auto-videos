# assemble a part as soon as all its frames exist: auto.sh <part>  (gives up if the queue is down for 10 min)
cd $(dirname $0); p=$1; down=0
need(){ python3 -c "
import json,os;print(sum(not os.path.exists(f'f/{k}/{i:04d}.png') for k,a,b,r in json.load(open('shots.json')) if k[0]=='$p' for i in range(round(a*r),round(b*r))))"; }
echo "missing $(need)"
while [ $(need) -gt 0 ]; do sleep 30
  if pgrep -f "bash q.sh" >/dev/null; then down=0; else down=$((down+1)); fi
  [ $down -lt 20 ] || { echo "queue stopped, missing $(need)"; exit 1; }
done
sleep 5; nice -n 5 ../v/bin/python post2.py $p
