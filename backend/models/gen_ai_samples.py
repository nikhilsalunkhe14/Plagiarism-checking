# gen_ai_samples.py
# Generate synthetic AI answers using a HF generator or OpenAI (optional).
# Produces ai_generated.jsonl

import json
from transformers import pipeline, set_seed
import argparse
from pathlib import Path
import sys

DEFAULT_PROMPTS = [
    "You are a job candidate. Answer the following situational interview question in 2-4 sentences: Describe a time when you handled a conflict among teammates.",
    "You are a job candidate. Answer: A project is behind schedule — explain how you managed stakeholders and the team.",
    "You are a job candidate. Describe a decision you made quickly under pressure and its outcome.",
    "You are a candidate answering: Describe a time you failed at work and what you learned.",
    "Answer the situational prompt: A teammate disagrees publicly with you; how did you handle it?"
]

def main(output_path="ai_generated.jsonl", model_name="distilgpt2", per_prompt=200, max_length=160):
    out = Path(output_path)
    print("Initializing generator model:", model_name)
    gen = pipeline("text-generation", model=model_name, device=-1)  # device=-1 uses CPU
    set_seed(42)

    idx = 0
    with out.open("w", encoding="utf8") as f:
        for prompt in DEFAULT_PROMPTS:
            for i in range(per_prompt):
                try:
                    r = gen(prompt, max_length=max_length, do_sample=True, temperature=0.8, top_p=0.95, num_return_sequences=1)[0]["generated_text"]
                    # Heuristic: strip back to the answer portion (after our prompt)
                    if prompt in r:
                        # take text after the prompt if generator echoes it
                        r = r.split(prompt, 1)[-1].strip()
                    text = r.strip()
                    if not text:
                        continue
                    obj = {"text": text, "label": 1}
                    f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    idx += 1
                    if idx % 100 == 0:
                        print(f"Generated {idx} samples...")
                except Exception as e:
                    print("Generation error:", e)
                    continue
    print("Done. Generated samples:", idx)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="ai_generated.jsonl")
    parser.add_argument("--model", default="distilgpt2")
    parser.add_argument("--per_prompt", type=int, default=200)
    parser.add_argument("--max_length", type=int, default=160)
    args = parser.parse_args()
    main(output_path=args.output, model_name=args.model, per_prompt=args.per_prompt, max_length=args.max_length)
