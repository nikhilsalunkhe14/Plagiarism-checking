# convert_csv_to_jsonl.py
import csv, json, sys
from pathlib import Path

csv_path = Path(sys.argv[1])
out_path = Path(sys.argv[2]) if len(sys.argv)>2 else csv_path.with_suffix(".jsonl")

with open(csv_path, newline='', encoding='utf8') as csvfile, out_path.open("w", encoding="utf8") as fout:
    rdr = csv.DictReader(csvfile)
    for r in rdr:
        text = r.get("text") or r.get("answer") or r.get("response")
        if not text:
            continue
        line = {"text": text.strip(), "label": 0}
        fout.write(json.dumps(line, ensure_ascii=False) + "\n")
print("Saved", out_path)
