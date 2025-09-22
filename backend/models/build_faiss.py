# build_faiss.py
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import os

AI_FILE = "ai_generated.jsonl"
HUMAN_FILE = "human_answers.jsonl"
INDEX_FILE = "faiss.index"

def load_jsonl(path):
    arr = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                arr.append(json.loads(line))
    return arr

def main():
    # Load samples
    ai = load_jsonl(AI_FILE)
    human = load_jsonl(HUMAN_FILE)
    data = ai + human
    texts = [d["text"] for d in data]

    # Labels: AI = 1, Human = 0
    labels = [d.get("label", 0) for d in data]

    # Embed using SentenceTransformer
    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(texts, convert_to_numpy=True)

    # Create FAISS index
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # Save FAISS + labels + texts
    faiss.write_index(index, INDEX_FILE)
    np.save("labels.npy", np.array(labels))
    with open("texts.jsonl", "w", encoding="utf-8") as f:
        for t in texts:
            f.write(json.dumps({"text": t}) + "\n")

    print(f"✅ FAISS index saved as {INDEX_FILE}")
    print(f"✅ Labels saved as labels.npy")
    print(f"✅ Texts saved as texts.jsonl")

if __name__ == "__main__":
    main()
