import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta

WINDOW = timedelta(minutes=5)
LIMIT = 5
path = sys.argv[1] if len(sys.argv) > 1 else "logs/security.jsonl"
failures = defaultdict(list)
names_per_ip = defaultdict(set)

for line in open(path):
    entry = json.loads(line)
    if entry["event"] != "login_failure":
        continue
    when = datetime.fromisoformat(entry["time"].replace("Z", "+00:00"))
    failures[entry["name"]].append(when)
    names_per_ip[entry["ip"]].add(entry["name"])

for name, times in failures.items():
    for i, start in enumerate(times):
        burst = [t for t in times[i:] if t - start <= WINDOW]
        if len(burst) >= LIMIT:
            print(f"ALERT brute force (T1110.001): {len(burst)} failures "
                  f"for {name} within 5 minutes, from {start:%H:%M:%S}")
            break

for ip, names in names_per_ip.items():
    if len(names) >= 3:
        print(f"ALERT many accounts from one address (T1110.003): "
              f"{ip} tried {len(names)} names: {', '.join(sorted(names))}")
