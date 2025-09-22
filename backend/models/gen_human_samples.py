import json
import random

# Input: AI-generated questions
AI_SAMPLES_FILE = "ai_generated.jsonl"
HUMAN_OUT_FILE = "human_answers.jsonl"

# Some templates to make answers sound more "human"
templates = [
    "Well, honestly, {answer}.",
    "In my case, {answer}, that’s what I’d usually do.",
    "Hmm, I’d probably say {answer}.",
    "So, from my experience, {answer}.",
    "Not sure if this is perfect, but {answer}.",
    "Yeah, I’ve done this before — {answer}.",
]

# Some filler words to sprinkle in
fillers = ["uh", "like", "you know", "actually", "basically", "kind of"]

# Some base realistic answers (can be reused & shuffled)
base_answers = [
    "I would try to stay calm and think of the best solution",
    "I’d ask my teammates for input and then make a decision",
    "I usually break the problem into smaller steps and handle one at a time",
    "I prefer to prioritize what’s urgent and important first",
    "I would communicate openly with my manager about challenges",
    "I’d try to keep a positive mindset and not stress too much",
    "I think working together makes things easier to solve",
    "I once faced this at college, and I just kept trying until it worked out",
    "I’d look for patterns from similar situations before acting",
    "I’d be honest about mistakes and try to fix them quickly",
]

def make_human_answer():
    # Pick a base answer & maybe insert filler words
    ans = random.choice(base_answers)
    words = ans.split()
    if random.random() < 0.3:  # 30% chance to insert a filler word
        insert_pos = random.randint(0, len(words)-1)
        words.insert(insert_pos, random.choice(fillers))
    ans = " ".join(words)
    
    # Wrap with a human-like template
    wrapped = random.choice(templates).format(answer=ans)
    return wrapped

def main():
    with open(AI_SAMPLES_FILE, "r") as fin, open(HUMAN_OUT_FILE, "w") as fout:
        for line in fin:
            q = json.loads(line)
            # Generate 2–3 different "human-like" answers per question
            for _ in range(2):
                human_text = make_human_answer()
                sample = {"text": human_text, "label": 0}
                fout.write(json.dumps(sample) + "\n")
    print(f"✅ Generated human-like answers saved to {HUMAN_OUT_FILE}")

if __name__ == "__main__":
    main()
