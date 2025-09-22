import json
import os

# Paths
data_dir = "backend/data"
input_path = os.path.join(data_dir, "all.jsonl")
ai_output_path = os.path.join(data_dir, "ai_generated.jsonl")
human_output_path = os.path.join(data_dir, "human_answers.jsonl")

# Make sure the folder exists
os.makedirs(data_dir, exist_ok=True)

# Make sure output files are empty before writing
open(ai_output_path, "w", encoding="utf-8").close()
open(human_output_path, "w", encoding="utf-8").close()

# Process JSONL file
with open(input_path, "r", encoding="utf-8") as infile, \
     open(ai_output_path, "a", encoding="utf-8") as ai_out, \
     open(human_output_path, "a", encoding="utf-8") as human_out:

    for line in infile:
        record = json.loads(line)

        # ⚡ If dataset has "source", keep old logic
        if "source" in record:
            if record["source"] == "chatgpt":
                ai_out.write(json.dumps(record, ensure_ascii=False) + "\n")
            else:
                human_out.write(json.dumps(record, ensure_ascii=False) + "\n")

        # ⚡ If dataset only has Q&A (your case), treat ALL as human answers
        elif "question" in record and "answer" in record:
            human_out.write(json.dumps(record, ensure_ascii=False) + "\n")

print("✅ Conversion complete! Files created:")
print(f" - {ai_output_path}")
print(f" - {human_output_path}")
