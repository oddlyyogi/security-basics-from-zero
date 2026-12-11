import json
import sys
from corkboard.audit import digest

path = sys.argv[1] if len(sys.argv) > 1 else "logs/security.jsonl"
previous = "0" * 64
for number, line in enumerate(open(path), start=1):
    entry = json.loads(line)
    stored = entry.pop("hash")
    if entry["prev"] != previous or digest(entry) != stored:
        sys.exit(f"chain broken at line {number}: {entry['event']}")
    previous = stored
print(f"{number} entries, chain intact")
